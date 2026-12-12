# ~/.zlogin
[[ -o interactive ]] || return   # login shells that only load the environment (Rex scratch pane) stay quiet
[[ -n $TMUX ]] && return          # tmux panes are login shells; keep the logo out of them
#command -v nerdfetch &> /dev/null && nerdfetch
echo -e "\e[0m\e[90m      ___     \e[0m
\e[0m\e[90m     (\e[0m\e[37m.. \e[0m\e[90m\\    \e[0m
\e[0m\e[90m     (\e[0m\e[33m<> \e[0m\e[90m|    \e[0m
\e[0m\e[90m    /\e[0m\e[37m/  \\ \e[0m\e[90m\\   \e[0m
\e[0m\e[90m   ( \e[0m\e[37m|  | \e[0m\e[90m/|  \e[0m
\e[0m\e[33m  _\e[0m\e[90m/\\ \e[0m\e[37m__)\e[0m\e[90m/\e[0m\e[33m_\e[0m\e[90m)  \e[0m
\e[0m\e[33m  \\/\e[0m\e[90m-____\e[0m\e[33m\\/\e[0m"

