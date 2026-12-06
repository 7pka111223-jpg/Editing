#!/usr/bin/env bash
# Move every pin in tools/repos.tsv (or only the names given) to the upstream default branch's
# latest commit, re-run bootstrap, and re-copy the skills. Review `git diff` before committing:
# upstream skills change behaviour, and you are pulling code you have not read.
#   scripts/update-tools.sh                 update all
#   scripts/update-tools.sh rea-video raea  update only these (raea-cli = the raea binary release)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TSV="$ROOT/tools/repos.tsv"
tmp="$(mktemp)"
while IFS= read -r line; do
  IFS=$'\t' read -r name url commit role <<<"$line"
  case "$name" in ''|\#*) printf '%s\n' "$line" >>"$tmp"; continue ;; esac
  if [ "$#" -eq 0 ] || printf '%s\n' "$@" | grep -qx "$name"; then
    new="$(git ls-remote "$url" HEAD | cut -f1)"
    [ -n "$new" ] || { echo "cannot reach $url" >&2; rm -f "$tmp"; exit 1; }
    [ "$new" != "$commit" ] && echo "$name: ${commit:0:7} -> ${new:0:7}"
    commit="$new"
  fi
  printf '%s\t%s\t%s\t%s\n' "$name" "$url" "$commit" "$role" >>"$tmp"
done <"$TSV"
mv "$tmp" "$TSV"

# raea CLI release (tools/raea-version): newest tag that has a Linux build.
if [ "$#" -eq 0 ] || printf '%s\n' "$@" | grep -qx raea-cli; then
  for tag in $(git ls-remote --tags --sort=-v:refname https://github.com/shinyobjectz/raea.git 'v*' | grep -v '\^{}' | sed 's#.*refs/tags/v##' | head -10); do
    code=$(curl -s -o /dev/null -w '%{http_code}' -L -r 0-0 "https://github.com/shinyobjectz/raea/releases/download/v$tag/raea-$tag-linux-x86_64.tar.gz")
    if [ "$code" = 206 ] || [ "$code" = 200 ]; then
      old="$(cat "$ROOT/tools/raea-version")"; [ "$old" != "$tag" ] && echo "raea-cli: $old -> $tag"
      echo "$tag" > "$ROOT/tools/raea-version"; break
    fi
  done
fi
"$ROOT/scripts/bootstrap.sh" $( [ "${CLAUDE_CODE_REMOTE:-}" = true ] && echo --with-raea )
"$ROOT/scripts/sync-skills.sh"
