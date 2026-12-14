#!/usr/bin/env bash
# Kiffa hardware probe — see scripts/runtime_probe.py for what it does.
#   bash runtime-probe.sh --model ~/models/small.gguf
# Needs python3 (any distro has it). No root, no install, no downloads.
[ -n "${BASH_VERSION:-}" ] || exec bash "$0" "$@"
exec python3 "$(dirname "$0")/runtime_probe.py" "$@"
