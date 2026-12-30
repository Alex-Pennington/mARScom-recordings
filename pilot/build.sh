#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
mkdir -p inputs build logs
index=d51d166178b2969479f7b0eb7e64824db623d527
base=https://github.com/Alex-Pennington
if [ ! -d index ]; then
    git clone "$base/mARScom.git" index
    git -C index checkout --detach "$index"
fi
test "$(git -C index rev-parse HEAD)" = "$index"
if [ ! -e release ]; then
    git init -q inputs/greybeard
    git init -q inputs/phoenix
    git -C inputs/greybeard fetch --depth=1 "$base/greybeard-ale-public.git" 76d5c2b940365713f88582571730d332f2f2e8e6
    git -C inputs/phoenix fetch --depth=1 "$base/phoenix_nest_mars.git" f1e2d4024907cf46389875acc77d6846b5e70cc2
    for d in inputs/greybeard inputs/phoenix; do git -C "$d" update-ref HEAD "$(git -C "$d" rev-parse FETCH_HEAD)"; done
    bash index/prepare-suite.sh release inputs/greybeard inputs/phoenix
else
    python3 -IB index/check-candidate.py release
fi
test -d venv || python3 -m venv --system-site-packages venv
python3 -m pip install -r pilot/requirements.txt
if ! command -v cmake >/dev/null; then python3 -m pip install --target "$ROOT/deps" cmake==3.31.10; fi
opts=()
if [ ! -e /usr/include/sqlite3.h ]; then
    test -f inputs/sqlite.zip || curl -fsSL https://www.sqlite.org/2024/sqlite-amalgamation-3460100.zip -o inputs/sqlite.zip
    echo '77823cb110929c2bcb0f5d48e4833b5c59a8a6e40cdea3936b99e199dbbe5784  inputs/sqlite.zip' | sha256sum -c -
    unzip -qn inputs/sqlite.zip -d inputs
    opts+=("-DSQLite3_INCLUDE_DIR=$ROOT/inputs/sqlite-amalgamation-3460100" "-DSQLite3_LIBRARY=/usr/lib/x86_64-linux-gnu/libsqlite3.so.0")
fi
cmake -S "$L/station-core/P/src/appliance-core" -B build/core -DCMAKE_BUILD_TYPE=Release "${opts[@]}"
cmake --build build/core --target appliance-core -j4
cmake -S "$S" -B build/link -DCMAKE_BUILD_TYPE=Release
cmake --build build/link -j4 --target s5066-node s5066-channel ale-link
M110A_JOBS=4 bash "$S/tools/m110a_tx/build.sh" "$S/third_party/m110-modem" "$B/bin"
cmake --build "$B/bin/m110a-build" -j4 --target m110_lan
ln -sf m110a-build/bin/m110_lan "$B/bin/m110_lan"
for f in s5066-node s5066-channel ale-link; do ln -sf "../link/$f" "$B/bin/$f"; done
(cd "$W" && npm ci --no-audit --no-fund && npm run build)
(cd pilot && npm ci --no-audit --no-fund)
