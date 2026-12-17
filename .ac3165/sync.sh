set -euo pipefail
base=614015227682f9b90a0ee3b11103c675eba999b7
lan=28d18d60c6a01ef29a43d5016a4f57593b40aeb2
git fetch --no-tags origin "$lan" "$base"
git fetch --no-tags https://github.com/zheznanohana/nekodrop.git refs/heads/main
up=$(git rev-parse FETCH_HEAD)
old=$(git ls-remote origin refs/heads/ac3165 | cut -f1)
if [[ -n "$old" ]]; then
  git fetch --no-tags origin refs/heads/ac3165
  if [[ $(git show "$old":AC3165-BUILD) == "$up $GITHUB_SHA" ]]; then
    ver=$(git show "$old":AC3165-VERSION)
    if gh release view "v$ver" --json isDraft -q '.isDraft' | grep -qx false; then exit 0; fi
  fi
fi
git worktree add --detach ../candidate "$up"
git diff --binary "$base" "$lan" -- installer rust | git -C ../candidate apply --3way
cd ../candidate
git restore --source="$GITHUB_SHA" --staged --worktree -- .github/workflows
ver=$(python3 -I "$GITHUB_WORKSPACE/.ac3165/prepare.py" "$GITHUB_RUN_NUMBER")
echo "$up $GITHUB_SHA" > AC3165-BUILD
echo "$ver" > AC3165-VERSION
git add installer rust AC3165-BUILD AC3165-VERSION
git diff --cached --check
git config user.email '41898282+github-actions[bot]@users.noreply.github.com'
git config user.name 'github-actions[bot]'
sha=$(git commit-tree "$(git write-tree)" -p "${old:-$GITHUB_SHA}" -p "$up" -m "AC 3165 v$ver from $up")
git push origin "$sha:refs/heads/ac3165"
printf 'sha=%s\nver=%s\nup=%s\n' "$sha" "$ver" "$up" >> "$GITHUB_OUTPUT"
