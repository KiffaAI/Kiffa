# Kiffa roadmap

What we are working on, roughly in order. There are no dates: a thing ships
when it works and is tested, and plans change when testing shows something
better. Each release's changes are listed on the Releases page.

Kiffa's direction does not change: it runs on your computer, your data stays
there, and it tells you when it did not do something. Anything below that
would weaken one of those is not on this list.

## Now

- **Kiffa's own inference engine.** A runtime written for Kiffa, starting
  with Intel Arc GPUs, so that models answer faster on the same hardware. It
  is built to match or beat the engine Kiffa uses today (llama.cpp), which
  stays in place as the fallback whenever our engine cannot run a model or a
  GPU it has not been tested on.
- **Large models on modest GPUs.** Mixture-of-experts models keep their most
  used parts on the GPU and the rest in system memory, so models bigger than
  your graphics memory still run at a usable speed.

## Next

- **macOS.** A native build for Apple Silicon Macs, being prepared for testing.
- **Running commands on Windows.** Today Kiffa on Windows works with files in
  folders you grant but cannot run commands. Commands will arrive inside an
  isolated virtual machine with no network access, and stay off until that
  isolation is proven.
- **Backup and restore** of your chats, settings and app data to a place you
  choose, tested by restoring onto a second machine.
- **A health page:** which models are loaded, free disk space, the last
  backup, and how often Kiffa's safety checks stopped an answer.

## Later

- **Voice input**, as another way to type a message: the same models, the
  same checks and the same approvals as typed text.
- **More built-in apps** in the style of the budget and shop apps, where
  every number comes from code and the model only explains it.

## Not planned

- **An assistant that acts on its own.** Kiffa acts when you ask, with your
  approval where it matters. No background agents and no standing permissions.
- **Anything that needs the cloud to work.** Optional web search stays
  optional and limited to sites you allow.
- **Telemetry.** Kiffa does not report usage anywhere, and will not start.
