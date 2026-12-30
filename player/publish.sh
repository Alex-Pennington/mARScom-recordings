#!/usr/bin/env bash
# Publish only the player and its media from the checked-in revision.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
revision=$(git rev-parse HEAD)
prefix=output/phase-D
files=(.nojekyll index.html embed.html player/{example.css,cues.js,player.js,site.css,radio.webp,mark.svg}
       "$prefix"/{T6-software.mp4,T6-storyboard.pdf,chapters})
for file in "${files[@]}"; do git cat-file -e "$revision:$file"; done
if [[ $(git ls-tree -r --name-only "$revision" "$prefix/chapters/" | grep -cE '[.]mp4$') != 22 ]]; then
  echo "Missing chapter videos" >&2
  exit 1
fi
# A temporary index reuses the original media blobs, leaving the working copy untouched.
temp=$(mktemp -d)
trap 'rm -f "$temp/index"; rmdir "$temp"' EXIT
export GIT_INDEX_FILE="$temp/index"
git ls-tree -rz "$revision" -- "${files[@]}" | git update-index -z --index-info
tree=$(git write-tree)
parents=()
if [[ -n $(git ls-remote --heads origin refs/heads/gh-pages) ]]; then
  git fetch origin gh-pages
  previous=$(git rev-parse FETCH_HEAD)
  if [[ $(git rev-parse "$previous^{tree}") == "$tree" ]]; then
    echo "The published branch is current."
    exit 0
  fi
  parents=(-p "$previous")
fi
publish=$(git commit-tree "$tree" "${parents[@]}" -m "Publish the T6 player from ${revision:0:10}")
git push origin "$publish:refs/heads/gh-pages"
