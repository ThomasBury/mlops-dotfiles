#!/usr/bin/env bash
# Claude Code status line: [host:]cwd, worktree, branch, model, effort, then
# 5h limit % | context % and bar | 7-day limit % and bar.
input=$(cat)
j() { jq -r "$1 // empty" <<<"$input"; }
# Color for a usage percentage: green, then yellow from 60%, red from 85%.
level() {
  local p
  p=$(printf '%.0f' "$1")
  if ((p >= 85)); then printf '\033[31m'
  elif ((p >= 60)); then printf '\033[33m'
  else printf '\033[32m'
  fi
}
bar() {
  local p f b='' i=0
  p=$(printf '%.0f' "$1")
  ((p > 100)) && p=100
  ((p < 0)) && p=0
  f=$((p / 10))
  while ((i < 10)); do
    if ((i < f)); then b="$b█"; else b="$b░"; fi
    i=$((i + 1))
  done
  printf '%s%% %s' "$p" "$b"
}
# Countdown to a reset time given as epoch seconds or an ISO 8601 string.
countdown() {
  local t s d h m
  if [[ $1 =~ ^[0-9]+$ ]]; then t=$1; else t=$(date -d "$1" +%s 2>/dev/null) || return; fi
  s=$((t - $(date +%s)))
  ((s < 0)) && s=0
  d=$((s / 86400)); h=$((s % 86400 / 3600)); m=$((s % 3600 / 60))
  if ((d > 0)); then printf '%dd %dh' "$d" "$h"
  elif ((h > 0)); then printf '%dh %dm' "$h" "$m"
  else printf '%dm' "$m"
  fi
}
# A rate-limit segment: label, colored percentage (with a bar if asked), reset countdown.
limit() {
  local name=$1 label=$2 withbar=$3 pct reset left seg
  pct=$(j ".rate_limits.$name.used_percentage")
  [ -n "$pct" ] || return
  if [ -n "$withbar" ]; then
    seg=$(printf '%s%s %s\033[00m' "$(level "$pct")" "$label" "$(bar "$pct")")
  else
    seg=$(printf '%s%s %.0f%%\033[00m' "$(level "$pct")" "$label" "$pct")
  fi
  reset=$(j ".rate_limits.$name.resets_at")
  left=$([ -n "$reset" ] && countdown "$reset")
  [ -n "$left" ] && seg="$seg $(printf '\033[90m↻%s\033[00m' "$left")"
  printf '%s' "$seg"
}

cwd=$(j '.workspace.current_dir // .cwd')
# Show the host only over SSH; locally it adds nothing.
[ -n "$SSH_CONNECTION" ] && printf '\033[01;32m%s\033[00m:' "$(hostname -s)"
case $cwd in
  "$HOME") short='~' ;;
  "$HOME"/*) short="~${cwd#"$HOME"}" ;;
  *) short=$cwd ;;
esac
printf '\033[01;34m%s\033[00m' "$short"
# Git branch (short commit when detached), and the worktree name when in one.
branch=$(j '.worktree.branch')
[ -z "$branch" ] && [ -n "$cwd" ] && branch=$(git -C "$cwd" --no-optional-locks branch --show-current 2>/dev/null)
[ -z "$branch" ] && [ -n "$cwd" ] && branch=$(git -C "$cwd" --no-optional-locks rev-parse --short HEAD 2>/dev/null)
wt=$(j '.worktree.name // .workspace.git_worktree')
[ -n "$wt" ] && printf ' \033[35mwt:%s\033[00m' "$wt"
[ -n "$branch" ] && printf ' \033[01;33m(%s)\033[00m' "$branch"
model=$(j '.model.display_name')
[ -n "$model" ] && printf ' \033[36m%s\033[00m' "$model"
eff=$(j '.effort.level')
[ -n "$eff" ] && printf ' \033[35meffort:%s\033[00m' "$eff"
# Fields are absent before the first API response, and rate limits only exist
# for subscribers; show what is available, as: 5h % | ctx % bar | 7d % bar.
parts=()
seg=$(limit five_hour 5h) && [ -n "$seg" ] && parts+=("$seg")
ctx=$(j '.context_window.used_percentage')
[ -n "$ctx" ] && parts+=("$(printf '%sctx %s\033[00m' "$(level "$ctx")" "$(bar "$ctx")")")
seg=$(limit seven_day 7d bar) && [ -n "$seg" ] && parts+=("$seg")
out=''
for p in "${parts[@]}"; do
  out="${out:+$out | }$p"
done
[ -n "$out" ] && printf ' %s' "$out"
echo
