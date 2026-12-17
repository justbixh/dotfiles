# Java in Neovim (jdtls)

LazyVim's `lang.java` extra (in `lazyvim.json`) is synced with the dotfiles; the jdtls language server is installed per machine. See [README.md](README.md) for the custom setup.

### Keys & commands (in Java files)
| Key / command | Action |
| :--- | :--- |
| `gd` / `gr` / `gI` / `K` | Definition / references / implementation / hover docs |
| `<leader> ca` / `cr` / `co` | Code actions / rename / organize imports |
| `<leader> cxv` / `cxc` / `cxm` | Extract variable / constant / method (visual) |
| `<leader> cgs` / `cgS` | Go to super implementation / test subjects |
| `:JdtUpdateConfig` | Reload after editing `pom.xml` / `build.gradle` |
| `:JdtWipeDataAndRestart` | Fix a stuck index (data in `~/.cache/nvim/jdtls`) |

### Why jdtls isn't automatic
The JDK compiles and runs Java; jdtls is a separate program that indexes the project for navigation. It runs on a JDK 21+, but no JDK ships it. Mason normally downloads it, but its registry points at a deleted Eclipse snapshot (`jdt-language-server-1.64.0-202610191322`, 404). Once Mason is fixed, delete the wrapper and `~/.local/share/jdtls` and run `:MasonInstall jdtls`.

## Setup
With nvim already stowed, run once per machine (needs sdkman):
```bash
# JDK 21+ for jdtls (needn't be the default)
ls -d ~/.sdkman/candidates/java/2[1-9]* 2>/dev/null || sdk install java 21.0.12-amzn

# jdtls: latest build into ~/.local/share/jdtls
command rm -rf ~/.local/share/jdtls && mkdir -p ~/.local/share/jdtls
f=$(curl -s https://download.eclipse.org/jdtls/snapshots/latest.txt)
curl -fL "https://download.eclipse.org/jdtls/snapshots/$f" | tar -xz -C ~/.local/share/jdtls

# wrapper Neovim runs: jdtls on the newest sdkman JDK 21+
mkdir -p ~/.local/share/nvim/mason/bin
command cat >| ~/.local/share/nvim/mason/bin/jdtls <<'EOF'
#!/bin/sh
for d in "$HOME"/.sdkman/candidates/java/2[1-9]*; do [ -x "$d/bin/java" ] && JAVA_HOME=$d; done
export JAVA_HOME
exec "$HOME/.local/share/jdtls/bin/jdtls" "$@"
EOF
chmod +x ~/.local/share/nvim/mason/bin/jdtls
```
Then open Neovim, run `:Lazy restore`, open a `.java` file in a project with `pom.xml`, `build.gradle` or `.git`, and press `gd` on a class name.
