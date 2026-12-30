#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
source "${ROOT:-$(dirname "$here")}/pilot/env.sh"
test -x "$B/core/appliance-core" || bash "$ROOT/pilot/build.sh"
cmake --build "$B/link" -j4 --target ale3g-gen ale3g-decode
for f in ale3g-gen ale3g-decode;do ln -sfn "../link/$f" "$B/bin/$f";done
if ! command -v c2enc >/dev/null || ! command -v c2dec >/dev/null; then
  mkdir -p build/voice
  curl -fsSL 'https://deb.debian.org/debian/pool/main/c/codec2/codec2_1.2.0-3_amd64.deb' -o build/voice/codec.deb
  echo 'ad7f398232a61ec2db364cbd8986385b45ba43956e559ec7886a0e8f672d816b  build/voice/codec.deb' | sha256sum -c -
  dpkg-deb -x build/voice/codec.deb build/voice
  build/voice/usr/bin/c2dec --help >/dev/null 2>&1 || test -x build/voice/usr/bin/c2dec
fi
mkdir -p production/{takes,edits,fixtures} logs
if [ ! -d "$here/node_modules" ];then ln -s "$ROOT/pilot/node_modules" "$here/node_modules";fi
