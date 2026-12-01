#!/usr/bin/env bash
set -eu
umask 077
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ $# -gt 1 ]]; then echo 'Usage: install.sh [vault-directory]' >&2; exit 2; fi
vault="${1:-}"
if [[ -z "$vault" ]]; then read -rp "Enter your Obsidian vault path: " vault; fi
vault="${vault/#\~/$HOME}"
python3 "$script_dir/scripts/install.py" "$vault"
