#!/bin/sh
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
cd "$(dirname "$0")" || exit 1
if ! command -v python3 >/dev/null 2>&1; then
    echo 'Įdiekite / Install Python 3.10+ and QEMU x86_64.' >&2
    echo 'Homebrew: brew install python qemu' >&2
    exit 1
fi
exec python3 -I -B ./start.py "$@"
