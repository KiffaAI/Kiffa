#!/usr/bin/env python3
"""Hardware probe: try every way this machine can run a model, log all of it.

Run it on any machine (NVIDIA, AMD, Intel, laptop or desktop); it produces ONE
archive plus a summary to paste into a GitHub issue. Nothing is uploaded; nothing is installed; nothing is downloaded
unless --pull is given. Standard library only.

    bash runtime-probe.sh --model ~/models/small.gguf [--model big-moe.gguf]
    bash runtime-probe.sh --model m.gguf --image homeai-homeai-cuda:latest \\
                          --image ghcr.io/ggml-org/llama.cpp:full-vulkan-b12063
    bash runtime-probe.sh --model m.gguf --bin /path/to/llama.cpp/build/bin

Where llama.cpp comes from (every source given is tried; each is an avenue):
  --bin DIR      native binaries (llama-bench, llama-server)
  --image IMG    a Docker image with /app/llama-bench (the Kiffa image the
                 installer built, or an official llama.cpp vendor image); GPU
                 access flags are added per vendor (--gpus all for NVIDIA,
                 /dev/dri for Intel/AMD, /dev/kfd for ROCm)
  (none)         installed Kiffa images are found automatically

Each avenue = one source x one device x one placement, measured with
llama-bench (pp512, pp2048, tg128, 3 repetitions). Every avenue is recorded as
ok | failed | skipped WITH the reason and with the backend and device that ran
it — read from llama-bench's own output, never assumed. A hung avenue is
killed at --timeout and recorded; the run moves on.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

VERSION = "1"
HOME = str(Path.home())


_RUN = 0


def sh(cmd: list[str], timeout: float = 30) -> tuple[int, str, str]:
    # A `docker run` client killed at the timeout leaves its CONTAINER running
    # (measured 2026-11-30: three llama-bench containers outlived their
    # avenues and would have skewed every later one). Every container the
    # probe starts is named, and removed when its avenue times out.
    global _RUN
    name = ""
    if cmd[:2] == ["docker", "run"]:
        _RUN += 1
        name = f"homie-probe-{os.getpid()}-{_RUN}"
        cmd = cmd[:2] + ["--name", name] + cmd[2:]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout, r.stderr
    except FileNotFoundError:
        return 127, "", f"{cmd[0]}: not found"
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        err = e.stderr.decode() if isinstance(e.stderr, bytes) else (e.stderr or "")
        if name:
            subprocess.run(["docker", "rm", "-f", name], capture_output=True)
        return 124, out, err + f"\n[probe] timed out after {timeout:.0f}s"


def scrub(text: str) -> str:
    """No personal paths in anything that leaves the machine."""
    return (text or "").replace(HOME, "~")


def read(path: str) -> str:
    try:
        return Path(path).read_text(errors="replace")
    except OSError:
        return ""


# ------------------------------------------------------------------ 1. facts
def machine_facts() -> dict:
    cpu = read("/proc/cpuinfo")
    flags = set((re.search(r"^flags\s*:\s*(.*)$", cpu, re.M) or [None, ""])[1].split())
    model = (re.search(r"^model name\s*:\s*(.*)$", cpu, re.M) or [None, "unknown"])[1]
    mem = {k: int(v) // 1024 for k, v in re.findall(r"^(\w+):\s+(\d+) kB", read("/proc/meminfo"), re.M)}
    hybrid = {}
    for kind in ("cpu_core", "cpu_atom"):
        cpus = read(f"/sys/devices/{kind}/cpus").strip()
        if cpus:
            hybrid[kind] = cpus
    gpus = []
    for card in sorted(Path("/sys/class/drm").glob("card[0-9]")):
        dev = card / "device"
        vid, did = read(str(dev / "vendor")).strip(), read(str(dev / "device")).strip()
        if vid:
            gpus.append({"card": card.name, "vendor_id": vid, "device_id": did,
                         "vendor": {"0x10de": "nvidia", "0x1002": "amd", "0x8086": "intel"}.get(vid, vid),
                         "driver": Path(os.path.realpath(dev / "driver")).name if (dev / "driver").exists() else "",
                         "vram_mb": int(read(str(dev / "mem_info_vram_total")).strip() or 0) // 2**20 or None})
    facts = {
        "probe_version": VERSION,
        "kernel": platform.release(), "os": platform.platform(),
        "cpu": {"model": model.strip(), "logical": os.cpu_count(),
                "avx2": "avx2" in flags, "avx_vnni": "avx_vnni" in flags,
                "avx512f": "avx512f" in flags, "hybrid": hybrid or None},
        "ram_mb": {"total": mem.get("MemTotal"), "available": mem.get("MemAvailable"),
                   "cached": mem.get("Cached")},
        "gpus": gpus,
    }
    rc, out, _ = sh(["nvidia-smi", "--query-gpu=name,memory.total,driver_version,pcie.link.gen.current,pcie.link.width.current",
                     "--format=csv,noheader"])
    facts["nvidia_smi"] = out.strip().splitlines() if rc == 0 else f"unavailable ({rc})"
    rc, out, err = sh(["vulkaninfo", "--summary"])
    facts["vulkan"] = ([l.strip() for l in out.splitlines()
                        if re.search(r"deviceName|driverName|driverInfo|apiVersion", l)][:16]
                       if rc == 0 else f"unavailable: {(err or out).strip()[-120:]}")
    facts["level_zero"] = bool(list(Path("/usr/lib/x86_64-linux-gnu").glob("libze_loader.so*")))
    facts["rocm"] = Path("/opt/rocm").is_dir() or Path("/dev/kfd").exists()
    facts["docker"] = bool(shutil.which("docker"))
    return facts


# --------------------------------------------------------------- 2. sources
def gpu_flags(facts: dict) -> list[str]:
    vendors = {g["vendor"] for g in facts["gpus"]}
    flags = []
    if "nvidia" in vendors:
        flags += ["--gpus", "all"]
    if vendors & {"intel", "amd"} and Path("/dev/dri").exists():
        flags += ["--device", "/dev/dri"]
        try:
            flags += ["--group-add", str(os.stat("/dev/dri/renderD128").st_gid)]
        except OSError:
            pass
    if "amd" in vendors and Path("/dev/kfd").exists():
        flags += ["--device", "/dev/kfd"]
    return flags


def discover_images() -> list[str]:
    rc, out, _ = sh(["docker", "images", "--format", "{{.Repository}}:{{.Tag}}"])
    return [l for l in out.splitlines() if rc == 0 and re.match(r"homeai-homeai-\w+:latest$", l)]


class Source:
    """One way to run llama-bench: native binaries or a Docker image."""

    def __init__(self, kind: str, ref: str, facts: dict, models: list[Path]):
        self.kind, self.ref = kind, ref
        self.label = f"image {ref}" if kind == "image" else f"bin {scrub(ref)}"
        self.models = models
        self.flags = gpu_flags(facts)

    def cmd(self, tool: str, args: list[str]) -> list[str]:
        if self.kind == "bin":
            return [str(Path(self.ref) / tool), *args]
        mounts = []
        for d in sorted({str(m.parent) for m in self.models}):
            mounts += ["-v", f"{d}:{d}:ro"]
        return ["docker", "run", "--rm", *self.flags, *mounts, "--entrypoint",
                f"/app/{tool}", self.ref, *args]

    def devices(self, timeout: float) -> tuple[list[dict], str]:
        rc, out, err = sh(self.cmd("llama-bench", ["--list-devices"]), timeout)
        text = out + err
        devs = []
        for m in re.finditer(r"^\s*(\S+):\s+(.+?)\s+\((\d+) MiB,\s*(\d+) MiB free\)", text, re.M):
            devs.append({"id": m.group(1), "name": m.group(2), "total_mb": int(m.group(3)),
                         "free_mb": int(m.group(4))})
        loaded = re.findall(r"load_backend: loaded (\S+) backend", text)
        failed = re.findall(r"(?:failed to load|unable to load|error loading).*", text, re.I)
        return devs, scrub(json.dumps({"rc": rc, "backends_loaded": loaded,
                                       "load_failures": failed[:8], "tail": text.strip()[-600:]}))


# ---------------------------------------------------------------- 3. avenues
def plan(facts: dict, devs: list[dict]) -> list[dict]:
    phys = max(1, (os.cpu_count() or 2) // 2)
    p_cores = None
    if facts["cpu"]["hybrid"] and "cpu_core" in facts["cpu"]["hybrid"]:
        a, _, b = facts["cpu"]["hybrid"]["cpu_core"].partition("-")
        p_cores = (int(b) - int(a) + 1) // 2 if b else None
    avenues = []
    for t in sorted({x for x in (p_cores, phys, os.cpu_count()) if x}):
        avenues.append({"name": f"cpu t={t}", "ngl": 0, "dev": "none", "threads": t})
    for d in devs:
        avenues.append({"name": f"{d['id']} full offload", "ngl": 99, "dev": d["id"]})
        avenues.append({"name": f"{d['id']} half offload", "ngl": "half", "dev": d["id"]})
    if len(devs) > 1:
        avenues.append({"name": "all GPUs, layer split", "ngl": 99, "dev": ",".join(d["id"] for d in devs)})
    return avenues


def n_layers(model: Path) -> int | None:
    """Block count from the GGUF header, without a GGUF library (8 MiB read)."""
    try:
        head = model.open("rb").read(8 << 20)
    except OSError:
        return None
    m = re.search(rb"\.block_count(.{4})(.{4})", head, re.S)
    return int.from_bytes(m.group(2), "little") if m else None


def run_avenue(src: Source, model: Path, av: dict, timeout: float) -> dict:
    row = {"source": src.label, "model": model.name, "avenue": av["name"],
           "outcome": "failed", "reason": "", "backend": "", "device": av["dev"]}
    ngl = av["ngl"]
    if ngl == "half":
        nl = n_layers(model)
        if not nl:
            row.update(outcome="skipped", reason="could not read the layer count")
            return row
        ngl = nl // 2
    args = ["-m", str(model), "-p", "512,2048", "-n", "128", "-r", "3", "-o", "json",
            "-ngl", str(ngl), "-dev", av["dev"]]
    if "threads" in av:
        args += ["-t", str(av["threads"])]
    t0 = time.time()
    rc, out, err = sh(src.cmd("llama-bench", args), timeout)
    row["wall_s"] = round(time.time() - t0, 1)
    if rc != 0:
        tail = [l for l in (err or out).strip().splitlines() if l.strip()][-4:]
        reason = "timed out (hung or too slow)" if rc == 124 else f"exit {rc}"
        if re.search(r"out of memory|ErrorOutOfDeviceMemory|failed to allocate", err, re.I):
            reason = "out of memory"
        row["reason"] = scrub(f"{reason}: {' | '.join(tail)}")[-400:]
        return row
    try:
        results = json.loads(out[out.index("["):])
    except ValueError:
        row["reason"] = "llama-bench printed no JSON: " + scrub(out[-200:])
        return row
    for r in results:
        key = f"pp{r['n_prompt']}" if r.get("n_prompt") else f"tg{r.get('n_gen')}"
        row[key] = round(r.get("avg_ts", 0), 2)
        row[key + "_sd"] = round(r.get("stddev_ts", 0), 2)
        # llama-bench's `backends` names what the binary was BUILT with
        # ("SYCL" for a CPU-only run of the SYCL build — measured 2026-11-30),
        # so it cannot say where the work ran. -ngl 0 with -dev none is CPU;
        # otherwise the device we pinned with -dev is where it ran.
        built = r.get("backends") or r.get("backend") or ""
        if av["dev"] == "none" or int(r.get("n_gpu_layers", ngl) or 0) == 0:
            row["backend"], row["device"] = "CPU", "cpu"
        else:
            row["backend"], row["device"] = built, av["dev"]
        row["built_with"] = built
        row["gpu_info"] = r.get("gpu_info", "")
        row["build"] = f"{r.get('build_number', '')} {r.get('build_commit', '')}".strip()
    if not row["backend"]:
        row["reason"] = "llama-bench did not name its backend; not counted"
        return row
    row["outcome"] = "ok"
    return row


# ---------------------------------------------------------------- 4. report
def summary_md(facts: dict, rows: list[dict], sources: list[dict]) -> str:
    g = ", ".join(f"{x['vendor']} {x['device_id']}" + (f" ({x['vram_mb']} MB)" if x.get("vram_mb") else "")
                  for x in facts["gpus"]) or "none found"
    lines = [f"### Kiffa hardware probe v{VERSION}", "",
             f"- **CPU:** {facts['cpu']['model']} ({facts['cpu']['logical']} threads, "
             f"AVX2 {facts['cpu']['avx2']}, AVX-512 {facts['cpu']['avx512f']})",
             f"- **RAM:** {facts['ram_mb']['total']} MB total, {facts['ram_mb']['available']} MB available",
             f"- **GPUs:** {g}",
             f"- **NVIDIA:** {facts['nvidia_smi']}" if isinstance(facts['nvidia_smi'], list) else "",
             f"- **Kernel:** {facts['kernel']}", ""]
    lines += ["**Sources**", ""]
    for s in sources:
        lines.append(f"- `{s['label']}`: devices {', '.join(d['id'] + ' ' + d['name'] for d in s['devices']) or 'none'}")
    lines += ["", "| model | source | avenue | outcome | backend | pp512 | pp2048 | tg128 | reason |",
              "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['model']} | {r['source']} | {r['avenue']} | {r['outcome']} | {r.get('backend', '')} "
                     f"| {r.get('pp512', '')} | {r.get('pp2048', '')} | {r.get('tg128', '')} | {r.get('reason', '')[:120]} |")
    ok = [r for r in rows if r["outcome"] == "ok"]
    if ok:
        lines += ["", "**Best per phase**", ""]
        for key, label in (("pp512", "prompt"), ("tg128", "generation")):
            best = max((r for r in ok if key in r), key=lambda r: r[key], default=None)
            if best:
                lines.append(f"- {label}: {best[key]} tok/s — {best['source']}, {best['avenue']} ({best['backend']}) on {best['model']}")
    lines += ["", f"_{len(rows)} avenues: {len(ok)} ok, "
              f"{sum(r['outcome'] == 'failed' for r in rows)} failed, "
              f"{sum(r['outcome'] == 'skipped' for r in rows)} skipped._"]
    return "\n".join(l for l in lines if l is not None) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--model", action="append", default=[], help="GGUF to test (repeatable)")
    ap.add_argument("--bin", action="append", default=[], help="dir with native llama-bench")
    ap.add_argument("--image", action="append", default=[], help="Docker image with /app/llama-bench")
    ap.add_argument("--pull", action="store_true", help="allow docker to pull a missing image")
    ap.add_argument("--timeout", type=float, default=900, help="seconds per avenue")
    ap.add_argument("--out", default=".", help="where the archive is written")
    ap.add_argument("--facts-only", action="store_true")
    a = ap.parse_args(argv)

    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    host = hashlib.sha256(platform.node().encode()).hexdigest()[:8]
    out = Path(a.out).expanduser().resolve() / f"runtime-probe-{host}-{stamp}"
    (out / "logs").mkdir(parents=True)
    print(f"probe: writing {scrub(str(out))}")
    facts = machine_facts()
    models = [Path(m).expanduser().resolve() for m in a.model]
    rows: list[dict] = []
    for m in models:
        if not m.is_file():
            rows.append({"source": "-", "model": m.name, "avenue": "-", "outcome": "failed",
                         "reason": "model file not found", "backend": "", "device": ""})
    models = [m for m in models if m.is_file()]
    if not models and not a.facts_only:
        print("probe: no usable --model given; recording machine facts only")

    srcs: list[Source] = [Source("bin", b, facts, models) for b in a.bin]
    imgs = a.image or (discover_images() if facts["docker"] else [])
    for img in imgs:
        present = sh(["docker", "image", "inspect", img])[0] == 0
        if not present and not a.pull:
            rows.append({"source": f"image {img}", "model": "-", "avenue": "-", "outcome": "skipped",
                         "reason": "image not present and --pull not given (no downloads by default)",
                         "backend": "", "device": ""})
            continue
        srcs.append(Source("image", img, facts, models))
    source_info = []
    for s in srcs:
        devs, raw = s.devices(min(a.timeout, 300))
        (out / "logs" / f"devices-{len(source_info)}.json").write_text(raw)
        source_info.append({"label": s.label, "devices": devs})
        if a.facts_only or not models:
            continue
        for m in models:
            for av in plan(facts, devs):
                print(f"probe: {s.label} | {m.name} | {av['name']} …", flush=True)
                row = run_avenue(s, m, av, a.timeout)
                rows.append(row)
                print(f"probe:   {row['outcome']} {row.get('pp512', '')}/{row.get('tg128', '')} {row.get('reason', '')[:100]}")
    if not srcs:
        rows.append({"source": "-", "model": "-", "avenue": "-", "outcome": "skipped",
                     "reason": "no llama.cpp found: give --bin DIR or --image IMG (install Kiffa, or pull an official image)",
                     "backend": "", "device": ""})

    report = {"facts": facts, "sources": source_info, "rows": rows,
              "args": {"models": [m.name for m in models], "timeout": a.timeout}}
    (out / "probe.json").write_text(scrub(json.dumps(report, indent=2)))
    (out / "summary.md").write_text(scrub(summary_md(facts, rows, source_info)))
    archive = out.with_suffix(".tar.gz")
    with tarfile.open(archive, "w:gz") as t:
        t.add(out, arcname=out.name)
    print(f"\nprobe: done. Attach {scrub(str(archive))} to a GitHub issue,"
          f"\n       and paste {scrub(str(out / 'summary.md'))} into its text.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
