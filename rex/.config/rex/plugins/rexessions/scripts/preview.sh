#!/usr/bin/env bash
set -uo pipefail

session=${1:-}
[[ $session == session:* ]] || exit 0
rex=("${REXESSIONS_REX:-${REX_BIN_DIR:+$REX_BIN_DIR/}rex}" --autostart=false --timeout=2s)
[[ -z ${REXESSIONS_SERVER:-} ]] || rex+=(-S "$REXESSIONS_SERVER")

view=$("${rex[@]}" session inspect "$session" --json 2>&1) || {
    printf 'Session unavailable.\n%s\n' "$view"
    exit 0
}
jq -r '(.label // .session_id) | gsub("[\u0000-\u001f\u007f]"; " ")' <<< "$view"
printf '\n'

block=$(jq -er \
    --arg origin "${REXESSIONS_ORIGIN_SESSION:-}" \
    --arg source "${REXESSIONS_ORIGIN_BLOCK:-}" \
    --arg popup "${REXESSIONS_POPUP_BLOCK:-}" '
    . as $session |
    .windows[] | select(.window_id == $session.active_window_id) |
    . as $window |
    [.layers[]?.blocks[]? |
        select(.creator_name == "com.superlogical.terminal" and .block_id != $popup)] as $terminals |
    (if $session.session_id == $origin then $source else $window.focused_block_id end) as $preferred |
    (($terminals | map(select(.block_id == $preferred)) | .[0]) // $terminals[0]) |
    .block_id // empty
' <<< "$view") || {
    printf 'No terminal in the active window.\n'
    exit 0
}

# shortcut: capture reads all scrollback; use format/blob_read if large histories are slow.
if ! "${rex[@]}" capture -s "$session" -b "$block" --trim | tail -n 200; then
    printf '\nPreview unavailable; the terminal may have closed.\n'
fi
