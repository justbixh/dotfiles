# 🧭 Neovim Navigation Cheatsheet

Built-in Vim motions plus the LazyVim LSP keys for jumping around code. See [README.md](README.md) for the custom setup.

---

### ↪️ Jump In / Out
| Keybinding | Action |
| :--- | :--- |
| `gd` | Go to definition (LSP) |
| `gD` | Go to declaration |
| `gr` | References |
| `gI` | Go to implementation |
| `Ctrl + o` | Jump back |
| `Ctrl + i` / `Tab` | Jump forward |
| `Ctrl + ]` | Jump to tag under cursor (uses LSP definition when a server is attached) |
| `Ctrl + t` | Pop tag stack (back from `Ctrl + ]`) |

### 🔁 Position Toggles
| Keybinding | Action |
| :--- | :--- |
| ``` `` ``` / `''` | Toggle between current and previous position |
| `` `. `` | Jump to last change position |
| `` `" `` | Jump to last position when the file was closed |
| `g;` / `g,` | Previous / next change-list entry |
| `gi` | Go to last insert position and enter insert mode |

### 📌 Marks
| Keybinding | Action |
| :--- | :--- |
| `ma` | Set local mark `a` |
| `` `a `` | Jump to mark `a` exactly |
| `'a` | Jump to line of mark `a` |
| `mA` | Set global mark `A` (works across files) |
| `` `A `` | Jump to global mark `A` from anywhere |

### 📋 Inspect Lists
| Command | Shows |
| :--- | :--- |
| `:jumps` | Jump list |
| `:changes` | Change list |
| `:marks` | All marks |
| `:tags` | Tag stack |

### 🪟 Buffers & Windows
| Keybinding | Action |
| :--- | :--- |
| `Ctrl + ^` | Toggle between current and alternate buffer |
| `:b#` | Same, as a command |
| `Ctrl + w c` | Close split |
| `:q` | Close current window |
