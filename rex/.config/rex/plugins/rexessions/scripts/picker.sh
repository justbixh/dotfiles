#!/usr/bin/env bash
# Runs in its own Rex terminal; never sends commands to the source pane.
set -uo pipefail

client=${1:?client ID required}
origin_session=${2:?session ID required}
origin_block=${3:?source block ID required}
preview_size=${4:-55}
script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)

export REXESSIONS_REX="${REX_BIN_DIR:+$REX_BIN_DIR/}rex"
export REXESSIONS_ORIGIN_SESSION="$origin_session"
export REXESSIONS_ORIGIN_BLOCK="$origin_block"
export REXESSIONS_POPUP_BLOCK="${REX_BLOCK:-}"
# This MVP always uses the local server, not a shell's inherited remote default.
unset REX_SERVER REX_CLIENT
rex=("$REXESSIONS_REX" --autostart=false --timeout=3s)

cleanup() {
    # Server-side focus only: do not switch the app back after accepting.
    "${rex[@]}" focus -s "$origin_session" "$origin_block" >/dev/null 2>&1 || :
}
trap cleanup EXIT
trap 'exit 0' HUP INT TERM

fail() {
    printf 'rexessions: %s\n' "$*" >&2
    if [[ -t 0 ]]; then
        printf '\nPress any key to close.\n' >&2
        IFS= read -r -s -n 1 || :
    fi
    exit 1
}

command -v "$REXESSIONS_REX" >/dev/null 2>&1 || fail "rex not found"
command -v fzf >/dev/null 2>&1 || fail "fzf not found in the login shell PATH"
command -v jq >/dev/null 2>&1 || fail "jq not found in the login shell PATH"
[[ $preview_size =~ ^[0-9]+$ ]] && ((preview_size > 0 && preview_size < 100)) ||
    fail "preview size must be between 1 and 99"

identity=$("${rex[@]}" whoami --json 2>&1) || fail "$identity"
REXESSIONS_SERVER=$(jq -er '.endpoint | select(startswith("unix://"))' <<< "$identity") ||
    fail "could not resolve the local Rex socket"
export REXESSIONS_SERVER
rex+=(-S "$REXESSIONS_SERVER")

sessions=$("${rex[@]}" ls --json 2>&1) || fail "$sessions"
jq -e --arg id "$origin_session" 'any(.sessions[]; .session_id == $id)' <<< "$sessions" >/dev/null ||
    fail "the original session is no longer on this server"
rows=$(jq -r --arg current "$origin_session" '
    .sessions | sort_by((.label // .session_id) | ascii_downcase) | .[] |
    .session_id + "\t" +
    ((.label // .session_id) | gsub("[\u0000-\u001f\u007f]"; " ")) +
    (if .session_id == $current then " (current)" else "" end)
' <<< "$sessions") || fail "invalid session list"

# %q quotes the installed path, including spaces and apostrophes, for Bash.
printf -v preview_command '%q ' /bin/bash "$script_dir/preview.sh"
selection=$(printf '%s\n' "$rows" |
    FZF_DEFAULT_OPTS= FZF_DEFAULT_OPTS_FILE= SHELL=/bin/bash fzf \
        --delimiter=$'\t' --with-nth=2.. --no-multi \
        --layout=reverse --border=rounded --prompt='Sessions > ' \
        --header='Enter switch | Esc cancel | Ctrl-/ preview | Ctrl-u/d scroll' \
        --preview="$preview_command {1}" \
        --preview-window="right,$preview_size%,wrap,follow" \
        --bind='ctrl-/:toggle-preview,ctrl-u:preview-half-page-up,ctrl-d:preview-half-page-down')
status=$?
case $status in
    0) ;;
    1|130) exit 0 ;;
    *) fail "fzf exited with status $status" ;;
esac
[[ -n $selection ]] || exit 0

target=${selection%%$'\t'*}
jq -e --arg id "$target" 'any(.sessions[]; .session_id == $id)' <<< "$sessions" >/dev/null ||
    fail "the selection is not a session ID from this list"
# Recheck after the user has spent time in the picker.
result=$("${rex[@]}" session inspect "$target" --json 2>&1) || fail "$result"
result=$("${rex[@]}" -C "$client" do session.select "session_id=$target" 2>&1) ||
    fail "$result"
