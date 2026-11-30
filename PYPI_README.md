# ScriptOS (command line)

[ScriptOS](https://github.com/LUKASinScience/ScriptOS) turns a Python or R command-line script into a validated, reproducible desktop app, with no terminal needed. This package is its **command-line companion**: the same environments, saved directories and script discovery as the app, for people who prefer a shell.

```bash
pipx install scriptos            # the command line only
pipx install "scriptos[gui]"     # plus the desktop app (adds PySide6), start it with: scriptos-gui
```

No Python at hand? The desktop app is also a ready-to-run download (macOS `.dmg`, Windows `.zip`) on the [releases page](https://github.com/LUKASinScience/ScriptOS/releases/latest).

## Commands

| Command | What it does |
|---|---|
| `scriptos list` | list saved environments and which scripts use them |
| `scriptos new <name>` | create an isolated environment (`~/.scriptos/envs/<name>`) |
| `scriptos activate <name> [--dir <saved dir or path>]` | open a subshell with the environment active, optionally in a saved directory |
| `scriptos dir new <name> <path>` / `scriptos dir list` | the directory wallet: save and list named directories |
| `scriptos run [--env <name>] <script> [args...]` | run a script, optionally inside a saved environment |

| `scriptos tool list` | list the tool definitions shipped for programs without argparse (RELION) |
| `scriptos tool run <name or .toml> --set flag=value ... [--dry-run] [--yes]` | check the flags and run such a program; a definition that is not shipped asks for confirmation (`--yes` skips it) |
| `scriptos tool from-help <program> --yes` | draft the flags of any program from its `--help` text (heuristic, review the result) |

Environments and saved directories are shared with the desktop app.

## Links

- Guide: https://lukasinscience.github.io/ScriptOS/
- Source and issues: https://github.com/LUKASinScience/ScriptOS

MIT licensed.
