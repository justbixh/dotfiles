# Java in Neovim (jdtls) — `<leader>cH` opens this

## Imports
| Keys | Action |
|---|---|
| accept completion | auto-adds the import |
| `<leader>ca` | code actions → "Import 'X'" / "Add all missing imports" |
| `<leader>co` | organize imports (remove unused, sort) |

## Refactor
| Keys | Action |
|---|---|
| `<leader>cxv` / `cxc` | extract variable / constant |
| `<leader>cxm` (visual) | extract method |
| `<leader>cr` | rename symbol |
| `<leader>ca` | generate getters/setters, constructors, toString, equals... |

## Navigate
| Keys | Action |
|---|---|
| `gd` / `gr` / `gI` | definition / references / implementation |
| `K` | hover docs |
| `<leader>cgs` | go to super implementation |
| `<leader>cgS` | go to test subjects |
| `<leader>cs` | symbols outline |

## Diagnostics / commands
| Keys | Action |
|---|---|
| `]d` / `[d` | next / prev diagnostic |
| `<leader>cd` | line diagnostics |
| `:LspRestart` | restart jdtls |
| `:JdtUpdateConfig` | reload after editing pom.xml / build.gradle |
| `:JdtWipeDataAndRestart` | fix a stuck / corrupt index |

## Setup notes
- Project needs `pom.xml`, `build.gradle` or `.git` at the root.
- jdtls 1.61 runs on JDK 21 (`~/.local/share/jdk-21`) via `mason/bin/jdtls`.
- Cache / workspace: `~/.cache/nvim/jdtls`.
