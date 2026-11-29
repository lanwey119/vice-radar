#!/usr/bin/env bash
set -euo pipefail
: "${GH_TOKEN:?GitHub token required}"
: "${GITHUB_REPOSITORY:?Repository required}"
: "${RIGHTS_QA:?Quality and rights clearance required}"
[[ "$RIGHTS_QA" == true ]] || exit 1
file="${1:?Final MP4 required}"
episode="${2:?Episode ID required}"
[[ "$episode" =~ ^[a-zA-Z0-9_-]+$ ]] || exit 1
[[ "$file" == *.mp4 && -f "$file" ]] || exit 1
[[ "${file,,}" != *review* ]] || exit 1
[[ "$(stat -c%s "$file")" -lt 100000000 ]] || exit 1
tag="media-$episode"
name="$(basename "$file")"
if ! gh release view "$tag" --repo "$GITHUB_REPOSITORY" >/dev/null 2>&1; then
  gh release create "$tag" --repo "$GITHUB_REPOSITORY" --title "VICE RADAR $episode" --notes "Final editorial video asset" --prerelease --latest=false
fi
if ! gh release view "$tag" --repo "$GITHUB_REPOSITORY" --json assets --jq '.assets[].name' | grep -Fxq "$name"; then
  gh release upload "$tag" "$file" --repo "$GITHUB_REPOSITORY"
fi
url="https://github.com/$GITHUB_REPOSITORY/releases/download/$tag/$name"
curl -fsSL --range 0-1023 --max-time 60 "$url" -o /dev/null
printf '%s\n' "$url"
