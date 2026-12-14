---
name: Hardware probe report
about: Share how Kiffa's engine runs on your machine (NVIDIA, AMD, Intel, laptop)
title: "[probe] <GPU or laptop model>"
labels: hardware-probe
---

**How to make a report** (Linux; needs python3, and Docker if Kiffa is installed):

```bash
bash probe/runtime-probe.sh --model /path/to/a-small-model.gguf
```

It installs nothing, downloads nothing, and needs no root. It writes
`runtime-probe-<id>-<date>/summary.md` and a `.tar.gz` beside it; paths under
your home are written as `~`.

1. Paste the contents of `summary.md` below.
2. Attach the `.tar.gz` (drag it into this box).

### summary.md

<!-- paste here -->

### Anything else
<!-- e.g. "laptop on battery", "second GPU is an eGPU", "driver just updated" -->
