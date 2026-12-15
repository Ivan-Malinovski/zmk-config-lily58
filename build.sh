#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
image=docker.io/zmkfirmware/zmk-dev-arm@sha256:96c17bcfcce8481c0872b12e5ce7ae890ede09ac280c23c1e72970e72e21a522
exec "${ENGINE:-podman}" run --rm -v "$PWD:/work" -w /work "$image" bash /work/firmware.sh
