#!/bin/bash
# Claude Code status line, three lines: dir and git branch/status (mirrors the starship prompt), model and session stats, then plan limit bars
input=$(cat)
# dur <secs>: 3d21h, 2h10m or 4m
dur() { s=$1; [ "$s" -lt 0 ] && s=0
  if [ "$s" -ge 86400 ]; then echo "$((s / 86400))d$((s % 86400 / 3600))h"
  elif [ "$s" -ge 3600 ]; then echo "$((s / 3600))h$((s % 3600 / 60))m"
  else echo "$(((s + 59) / 60))m"; fi; }
# clock <epoch> <format>: 12-hour time as 1:30p
clock() { (date -r "$1" "+$2" 2>/dev/null || date -d "@$1" "+$2") | sed 's/AM$/a/; s/PM$/p/'; }
cwd=$(echo "$input" | jq -r '.workspace.current_dir // .cwd')
model=$(echo "$input" | jq -r '.model.display_name')
used=$(echo "$input" | jq -r '.context_window.current_usage | if . then .input_tokens + .cache_creation_input_tokens + .cache_read_input_tokens else empty end')
five=$(echo "$input" | jq -r '.rate_limits.five_hour.used_percentage // empty')
week=$(echo "$input" | jq -r '.rate_limits.seven_day.used_percentage // empty')
five_reset=$(echo "$input" | jq -r '.rate_limits.five_hour.resets_at // empty')
week_reset=$(echo "$input" | jq -r '.rate_limits.seven_day.resets_at // empty')
cache_exp=$(echo "$input" | jq -r 'if .prompt_cache.warm then .prompt_cache.expires_at else empty end')

dir="$cwd"
root=$(git -C "$cwd" --no-optional-locks rev-parse --show-toplevel 2>/dev/null)
if [ -n "$root" ]; then
  dir="$(basename "$root")${cwd#"$root"}"
else
  dir="${cwd/#$HOME/~}"
fi

# starship truncation_length = 4: keep last 4 path components
dir=$(echo "$dir" | awk -F/ '{ if (NF>4) { s=$(NF-3); for(i=NF-2;i<=NF;i++) s=s"/"$i; print s } else print }')
out=$(printf '\033[1;36m%s\033[0m' "$dir")

if [ -n "$root" ]; then
  branch=$(git -C "$cwd" --no-optional-locks branch --show-current 2>/dev/null)
  [ -z "$branch" ] && branch=$(git -C "$cwd" --no-optional-locks rev-parse --short HEAD 2>/dev/null)
  st=$(git -C "$cwd" --no-optional-locks status --porcelain 2>/dev/null)
  conflicted=$(echo "$st" | grep -cE '^(DD|AU|UD|UA|DU|AA|UU)')
  staged=$(echo "$st" | grep -cE '^[MARC]')
  modified=$(echo "$st" | grep -cE '^.[MT]')
  deleted=$(echo "$st" | grep -cE '^(D.|.D)')
  untracked=$(echo "$st" | grep -c '^??')
  stashed=$(git -C "$cwd" --no-optional-locks stash list 2>/dev/null | wc -l | tr -d ' ')
  read -r ahead behind < <(git -C "$cwd" --no-optional-locks rev-list --left-right --count '@{upstream}...HEAD' 2>/dev/null | awk '{print $2, $1}')
  ahead=${ahead:-0}; behind=${behind:-0}
  # Nerd Font glyphs as UTF-8 byte escapes (macOS bash 3.2 printf has no \u); same as starship.toml
  out="$out $(printf '\033[1;35m\xee\x82\xa0 %s\033[0m' "$branch")"
  if [ "$ahead" -gt 0 ] && [ "$behind" -gt 0 ]; then
    out="$out $(printf '\033[1;36m\xef\x81\xa2 %s \xef\x81\xa3 %s\033[0m' "$ahead" "$behind")"
  elif [ "$ahead" -gt 0 ]; then
    out="$out $(printf '\033[1;36m\xef\x81\xa2 %s\033[0m' "$ahead")"
  elif [ "$behind" -gt 0 ]; then
    out="$out $(printf '\033[1;36m\xef\x81\xa3 %s\033[0m' "$behind")"
  fi
  [ "$staged" -gt 0 ] && out="$out $(printf '\033[1;32m\xef\x81\xa7 %s\033[0m' "$staged")"
  [ "$modified" -gt 0 ] && out="$out $(printf '\033[1;33m\xef\x81\xa9 %s\033[0m' "$modified")"
  [ "$untracked" -gt 0 ] && out="$out $(printf '\033[1;37m\xf3\xb1\xa5\xb8 %s\033[0m' "$untracked")"
  [ "$deleted" -gt 0 ] && out="$out $(printf '\033[1;31m\xef\x87\xb8 %s\033[0m' "$deleted")"
  [ "$conflicted" -gt 0 ] && out="$out $(printf '\033[1;31m\xef\x81\xb1 %s\033[0m' "$conflicted")"
  [ "$stashed" -gt 0 ] && out="$out $(printf '\033[1;33m\xef\x86\x87 %s\033[0m' "$stashed")"
fi

stats="$model"
[ -n "$used" ] && stats="$stats · ctx $(awk -v n="$used" 'BEGIN { if (n >= 1e6) printf "%.1fM", n/1e6; else if (n >= 1e3) printf "%.0fk", n/1e3; else print n }')"
now=$(date +%s)
# countdowns only move when the bar redraws on activity, so they go stale while idle
if [ -n "$cache_exp" ] && [ "$cache_exp" -gt "$now" ]; then
  stats="$stats · cache cold in $(dur $((cache_exp - now)))"
elif echo "$input" | jq -e '.prompt_cache' >/dev/null; then
  stats="$stats · cache cold"
fi

# limit <label> <used %> <resets_at> <window secs> <clock format>: 10-cell usage bar, │ marks how much of the window has passed
limit() {
  pct=$(printf '%.0f' "$2")
  if [ "$pct" -ge 80 ]; then c=31; elif [ "$pct" -ge 50 ]; then c=33; else c=32; fi
  pos=-1
  [ -n "$3" ] && pos=$(( (($4 - ($3 - now)) * 10 + $4 / 2) / $4 ))
  bar=''
  for i in 0 1 2 3 4 5 6 7 8 9; do
    [ "$i" -eq "$pos" ] && bar="$bar\033[34m│"
    if [ $((i * 10 + 5)) -lt "$pct" ]; then bar="$bar\033[${c}m▰"; else bar="$bar\033[90m▱"; fi
  done
  [ "$pos" -ge 10 ] && bar="$bar\033[34m│"
  printf '\033[90m%s\033[0m %b\033[0m %s%%' "$1" "$bar" "$pct"
  [ -n "$3" ] && printf ' \033[90m%s ↻%s\033[0m' "$(dur $(($3 - now)))" "$(clock "$3" "$5")"
}
limits=''
[ -n "$five" ] && limits=$(limit 5h "$five" "$five_reset" 18000 '%-I:%M%p')
[ -n "$week" ] && limits="${limits:+$limits   }$(limit 7d "$week" "$week_reset" 604800 '%a %-I:%M%p')"
printf '%s\n%s\n' "$out" "$stats"
if [ -n "$limits" ]; then printf '%s\n' "$limits"; fi
