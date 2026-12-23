# Java in Neovim

Java support is LazyVim's `lang.java` extra (nvim-jdtls), enabled in `lazyvim.json`. `nvim/.config/nvim/lua/plugins/java.lua` adapts it to the workaround below.

## Why jdtls is not installed by Mason
Mason's jdtls registry entry points at a deleted Eclipse snapshot (`jdt-language-server-1.64.0-202610191322.tar.gz`, 404). Mason reports it as `Could not find executable "wget"`, but that is only its first downloader; `curl` gets the 404. So:

- jdtls comes from Homebrew (`brew "jdtls"` in `macos/Brewfile`).
- `java.lua` sets `servers.jdtls.mason = false`, so LazyVim stops asking Mason to install it (that was the "failed to install jdtls" error on every start).

## Machine setup (once per machine)
1. `brew bundle --file macos/Brewfile` (or `brew install jdtls`). This also installs Homebrew's openjdk.
2. Lombok: LazyVim's `extras/lang/java.lua` always adds `--jvm-arg=-javaagent:$MASON/share/jdtls/lombok.jar`. Without Mason's jdtls package that file is missing and Java exits at once (`lsp.log`: `Error opening zip file or JAR manifest missing`). Stow does not manage that folder, so download it:
   ```sh
   curl -fL --create-dirs -o ~/.local/share/nvim/mason/share/jdtls/lombok.jar https://projectlombok.org/downloads/lombok.jar
   ```

## Java version
jdtls 1.64+ needs Java 25+ to run. With an older `JAVA_HOME` (sdkman Java 21 here) it crashes at start; the workspace log in `~/.cache/nvim/jdtls/<project>/config/*.log` shows `osgi.ee ... version=25` and `Application "org.eclipse.jdt.ls.core.id1" could not be found`. `java.lua` runs jdtls with `JAVA_HOME` set to Homebrew's openjdk. Projects still build with the JDK their `pom.xml` or Gradle file asks for.

Linux: the Homebrew path does not exist, so `java.lua` skips it and jdtls runs on `JAVA_HOME`, which must then be Java 25+. jdtls itself has to be installed by hand there (download from `https://download.eclipse.org/jdtls/snapshots/latest.txt` and put its `bin/jdtls` on `PATH`).

## When Mason is fixed
If `:MasonUpdate` then `:MasonInstall jdtls` works again: delete the `mason = false` block in `java.lua`, delete the hand-downloaded `lombok.jar` before installing (Mason puts its own there), `brew uninstall jdtls`, and remove the line from the Brewfile. Keep the `JAVA_HOME` part.

## Verify
Open a `.java` file in a project with `pom.xml`, `build.gradle` or `.git` and press `gd` on a class name. `:LspInfo` should list `jdtls`. Errors go to `~/.local/state/nvim/lsp.log`.
