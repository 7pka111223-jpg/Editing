#!/usr/bin/env bash
# Copy the agent skills out of vendor/ (at their pinned commits) into .claude/skills/, which is
# committed so Claude Code loads them in every session of this repo without any install step.
# Run after scripts/bootstrap.sh; scripts/update-tools.sh calls it for you.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
V="$ROOT/vendor"
S="$ROOT/.claude/skills"

copy() { # copy <src-dir> <skill-name>
  [ -f "$1/SKILL.md" ] || { echo "missing $1/SKILL.md (run scripts/bootstrap.sh)" >&2; exit 1; }
  rm -rf "$S/$2"; mkdir -p "$S/$2"
  # Symlinks are skipped: upstream ones point outside the repo (see the references fix below).
  (cd "$1" && find . \( -name .git -o -name tests -o -name __pycache__ \) -prune -o ! -type d ! -type l -print0 \
     | tar --null -T - -cf -) | (cd "$S/$2" && tar -xf -)
  echo "synced $2"
}

copy "$V/rough-cut"                     rough-cut
copy "$V/free-b-roll"                   b-roll        # its SKILL.md is named "b-roll"
copy "$V/storyboard"                    storyboard
copy "$V/motion-graphics"               motion-graphics
copy "$V/rea-video/skills/rea-video"    rea-video
copy "$V/raea-skills/skills/raea"       raea
for d in "$V"/openscreen/plugin/skills/*/; do copy "${d%/}" "$(basename "$d")"; done

# Keep each upstream licence next to the skill copied from it (Apache-2.0 requires LICENSE + NOTICE).
lic() { for f in "$@"; do [ -f "$f" ] && cp "$f" "$S/$n/UPSTREAM-$(basename "$f")"; done; return 0; }
n=rea-video; lic "$V/rea-video/LICENSE" "$V/rea-video/NOTICE"
n=raea;      lic "$V/raea-skills/LICENSE"
for d in "$V"/openscreen/plugin/skills/*/; do n="$(basename "$d")"; lic "$V/openscreen/LICENSE"; done
# rough-cut, b-roll, storyboard, motion-graphics: upstream repos publish no licence file.

# rough-cut, b-roll and storyboard ship references/*.md as symlinks into the author's private
# monorepo, so they dangle; motion-graphics ships the real files. Give the other three the same shared reference files.
for n in rough-cut b-roll storyboard; do
  mkdir -p "$S/$n/references"
  cp "$V/motion-graphics/references/"{before-you-start,standalone,content-os}.md "$S/$n/references/"
done
