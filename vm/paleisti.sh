#!/bin/sh
set -eu
cd "$(dirname "$0")"
if ! command -v python3 >/dev/null 2>&1; then
    echo 'Įdiekite / Install Python 3.10+ and QEMU x86_64.' >&2
    exit 1
fi
exec python3 -I -B ./start.py "$@"
