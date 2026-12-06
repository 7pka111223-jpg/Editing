#!/usr/bin/env bash
# Move every pin in tools/repos.tsv (or only the names given) to the upstream default branch's
# latest commit, re-run bootstrap, and re-copy the skills. Review `git diff` before committing:
# upstream skills change behaviour, and you are pulling code you have not read.
#   scripts/update-tools.sh                 update all
#   scripts/update-tools.sh rea-video raea  update only these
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
"$ROOT/scripts/bootstrap.sh"
"$ROOT/scripts/sync-skills.sh"
