# Java in Neovim (removed)

Java support (LazyVim's `lang.java` extra, nvim-jdtls) was added in `1e369f6` and reverted because jdtls needed too much manual upkeep. To bring it back, `git revert` the revert commit, then apply the fixes below to `JAVA.md` and the machine setup.

## Why it needs a manual install
Mason's jdtls registry entry points at a deleted Eclipse snapshot (404), so jdtls is downloaded from `https://download.eclipse.org/jdtls/snapshots/latest.txt` into `~/.local/share/jdtls`, and a wrapper at `~/.local/share/nvim/mason/bin/jdtls` runs it on an sdkman JDK. Check `:MasonInstall jdtls` first: if Mason works again, none of this is needed.

## What broke the old setup (Dec 2026)
- **lombok.jar**: LazyVim's `extras/lang/java.lua` always adds `--jvm-arg=-javaagent:$MASON/share/jdtls/lombok.jar`. Without Mason's jdtls package that file is missing and Java exits at once (`lsp.log`: `Error opening zip file or JAR manifest missing`). Fix: `curl -fL -o ~/.local/share/nvim/mason/share/jdtls/lombok.jar https://projectlombok.org/downloads/lombok.jar`.
- **JDK 25+**: recent jdtls snapshots need Java 25 (exit code 13; the workspace log in `~/.cache/nvim/jdtls/<project>/config/*.log` says `osgi.ee ... version=25`). `jdtls.py` only checks for 21, so it fails late. Install with `sdk install java 25.0.5.1.2-amzn` and make the wrapper glob `java/2[5-9]*`.

## Verify
Open a `.java` file in a project with `pom.xml`, `build.gradle` or `.git` and press `gd` on a class name. Headless: `nvim --headless File.java` and check `vim.lsp.get_clients({bufnr=0})` after ~30 s; errors go to `~/.local/state/nvim/lsp.log`.
