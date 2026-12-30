ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
cd "$ROOT"
export PATH="$ROOT/venv/bin:$ROOT/deps/cmake/data/bin:$PATH"
export GALE_CHROME=/usr/bin/chromium OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export L="$ROOT/release" S="$ROOT/release/station" W="$ROOT/release/station/apps/gale-web" B="$ROOT/build"
export TMPDIR="$ROOT/scratch" XDG_CACHE_HOME="$ROOT/inputs/cache" npm_config_cache="$ROOT/inputs/npm"
export XDG_RUNTIME_DIR="$ROOT/scratch/runtime"
mkdir -pm 700 "$XDG_RUNTIME_DIR" "$ROOT/takes"
