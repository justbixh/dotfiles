# ~/.zlogin
[[ -o interactive ]] || return   # login shells that only load the environment (Rex scratch pane) stay quiet
[[ -n $TMUX ]] && return          # tmux panes are login shells; keep the logo out of them
# Logo once per terminal launch: mark the first ancestor that isn't login/zsh (Rex server, wezterm-gui)
_zl_pid=$PPID
while _zl_cmd=$(ps -o comm= -p $_zl_pid 2>/dev/null) && [[ $_zl_cmd == (*login|*zsh) ]]; do
  _zl_pid=$(ps -o ppid= -p $_zl_pid | tr -d ' ')
done
_zl_mark=${TMPDIR:-/tmp}/zlogin-logo.$_zl_pid
unset _zl_pid _zl_cmd
[[ -e $_zl_mark ]] && { unset _zl_mark; return; }
: >| $_zl_mark; unset _zl_mark
#command -v nerdfetch &> /dev/null && nerdfetch
echo -e "\e[0m\e[90m      ___     \e[0m
\e[0m\e[90m     (\e[0m\e[37m.. \e[0m\e[90m\\    \e[0m
\e[0m\e[90m     (\e[0m\e[33m<> \e[0m\e[90m|    \e[0m
\e[0m\e[90m    /\e[0m\e[37m/  \\ \e[0m\e[90m\\   \e[0m
\e[0m\e[90m   ( \e[0m\e[37m|  | \e[0m\e[90m/|  \e[0m
\e[0m\e[33m  _\e[0m\e[90m/\\ \e[0m\e[37m__)\e[0m\e[90m/\e[0m\e[33m_\e[0m\e[90m)  \e[0m
\e[0m\e[33m  \\/\e[0m\e[90m-____\e[0m\e[33m\\/\e[0m"

