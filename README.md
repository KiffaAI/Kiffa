# Kiffa

A private AI assistant that runs entirely on your own computer.

Kiffa reads each message, picks the local model best suited to it (general,
code, writing, data, organisation, research or vision) and answers with that
model, on your hardware. Your conversations, documents and settings stay on
your machine. There is no account, no cloud service and no telemetry.

## What it does

- **Chat with specialised local models.** A small router model chooses the
  right specialist for each message, so you don't have to.
- **Work with your files.** Grant a folder and Kiffa can read, search and edit
  it. It asks before changing anything outside the folders you allow.
- **Documents, images and voice.** Attach PDFs, spreadsheets, images and
  audio; talk to it and have answers read back.
- **Research.** Optional web search and offline knowledge bases (Kiwix), with
  sources cited in the answer.
- **Longer tasks.** Break a goal into steps, run them, and check the results,
  with your approval where it matters.
- **Plugins.** Add tools and small apps; every plugin runs isolated from the
  rest of the system.
- **Remote access.** Off by default. When enabled, other devices on your
  network can use Kiffa over HTTPS, with sign-in and flood protection, and
  without any access to your files or system.

## System requirements

| | Linux | Windows |
|---|---|---|
| OS | 64-bit distribution (Ubuntu, Debian, Fedora, Arch and derivatives) | Windows 10 or 11, 64-bit |
| GPU | NVIDIA, AMD or Intel; CPU-only works, more slowly | Any GPU with a Vulkan driver; CPU-only works |
| Memory | 16 GB RAM or more recommended | 16 GB RAM or more recommended |
| Disk | about 25 GB for the app and its GPU runtime, plus models (a typical model is 2–20 GB) | about 2 GB, plus models |
| Other | Docker (the installer sets it up if it is missing) | nothing extra; no administrator rights needed |

Larger models need more memory. Models bigger than your GPU's memory still
run, using system RAM, at lower speed. On Windows, Kiffa can work with files
in folders you grant but cannot run commands yet; that arrives in a later
release.

## Install

Download the installer for your system from the
[Releases page](../../releases), and check its SHA-256 against `RELEASE.json`.

**Linux**

```bash
bash Kiffa-<version>-linux.sh
```

The installer detects your distribution and GPU, installs what is missing,
and starts Kiffa. Open it from your applications menu, or at
<http://localhost:5758>. Useful options:

| Option | Effect |
|---|---|
| `--dir PATH` | install somewhere other than `~/homeai` |
| `--gpu intel\|nvidia\|amd\|vulkan\|cpu` | choose the GPU backend instead of detecting it |
| `--no-models` | skip the starter model download |
| `--service` | start Kiffa automatically at boot |
| `--extract DIR` | only unpack the files; install nothing |

**Windows**

Run `Kiffa-<version>.exe` and follow the installer. Kiffa appears in the
Start menu and opens in its own window.

### First start

Kiffa shows its licence agreement on first start. Read it to the end and
accept it to continue. Then choose models in **Settings → Models**, or bring
your own `.gguf` files.

## Updating

Run the new installer over the existing installation. Your conversations,
settings, models and licence are kept.

## Moving to another computer

On Linux, `scripts/move-install.sh pack` in your installation folder writes
one archive with your conversations, settings and licence state;
`scripts/move-install.sh restore` unpacks it on the new machine before you
run the installer there. A licence key moves with a transfer key; see below.

## Licensing

Kiffa is proprietary software, licensed under the agreement in
[`EULA.md`](EULA.md).

| Licence | Price | For |
|---|---|---|
| Personal | free | individuals, non-commercial use. A reminder appears after 30 days; it never blocks anything |
| Personal key | $10, one-time | removes the reminder |
| Commercial | $299/year for 5 seats, then $59 per extra seat (up to 30) | businesses and their employees |
| Enterprise | from $2,999/year | larger organisations, custom support terms and integration |

Public beta (from 2026-12): free; prices apply from the paid release.

Keys are checked on your computer; nothing is sent anywhere. Enter a key in
**Settings → Licence**. A key belongs to the computer it was first activated
on; to move it, send us the device code shown in Settings → Licence and you
will receive a transfer key.

AI models are not part of Kiffa. Each model has its own licence, which
decides whether it may be used commercially.

## Privacy

- Kiffa collects nothing and reports nothing. There is no account.
- Model downloads and web searches go only where you direct them.
- **Report a problem** (in the sidebar) builds a report file on your computer,
  with secrets removed, for you to review. It is sent only if you send it.

## Help and feedback

- Email: **kiffaAI@pm.me** — usually answered within 48–72 hours.
- Bugs and hardware reports: open an issue in this repository.

### Help us support more hardware

If you have an NVIDIA, AMD or Intel GPU, or a laptop with integrated
graphics, a hardware report helps us tune Kiffa for it:

```bash
bash probe/runtime-probe.sh --model /path/to/any-small-model.gguf
```

It tries every way your machine can run a model and writes a summary. It
installs nothing, downloads nothing and needs no administrator rights. Open a
**Hardware probe report** issue, paste the summary, and attach the archive it
creates.

## Roadmap

What is being worked on and what comes next: [ROADMAP.md](https://github.com/KiffaAI/Kiffa/blob/main/ROADMAP.md) in the Kiffa repository.

## Third-party software

Kiffa includes open-source components under their own licences; see
[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

© Jarel Antoine. All rights reserved.
