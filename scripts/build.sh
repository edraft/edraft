#!/bin/sh
# Alles neu erzeugen: sh scripts/build.sh [gitea-profile-repo]
set -e
dir=$(dirname "$0")
python3 "$dir/generate.py" "$@"
python3 "$dir/readme.py" "$@"
