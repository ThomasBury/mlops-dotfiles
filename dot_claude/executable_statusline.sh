#!/usr/bin/env bash
# Claude Code status line: user@host:cwd, model, effort, context, rate limits.
input=$(cat)
j() { jq -r "$1 // empty" <<<"$input"; }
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
  printf '%s %s%%' "$b" "$p"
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

cwd=$(j '.workspace.current_dir // .cwd')
printf '\033[01;32m%s@%s\033[00m:\033[01;34m%s\033[00m' "$(whoami)" "$(hostname -s)" "$cwd"
model=$(j '.model.display_name')
[ -n "$model" ] && printf ' \033[36m%s\033[00m' "$model"
eff=$(j '.effort.level')
[ -n "$eff" ] && printf ' \033[35meffort:%s\033[00m' "$eff"
ctx=$(j '.context_window.used_percentage')
[ -n "$ctx" ] && printf ' \033[33mctx %s\033[00m' "$(bar "$ctx")"
five=$(j '.rate_limits.five_hour.used_percentage')
week=$(j '.rate_limits.seven_day.used_percentage')
if [ -n "$five" ] || [ -n "$week" ]; then
  printf ' '
  [ -n "$five" ] && printf '\033[32m5h %.0f%%\033[00m' "$five"
  [ -n "$five" ] && [ -n "$week" ] && printf ' | '
  if [ -n "$week" ]; then
    printf '\033[32m7d %s\033[00m' "$(bar "$week")"
    reset=$(j '.rate_limits.seven_day.resets_at')
    left=$([ -n "$reset" ] && countdown "$reset")
    [ -n "$left" ] && printf ' \033[90mreset in %s\033[00m' "$left"
  fi
fi
echo
