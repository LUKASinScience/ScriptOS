# ScriptOS

Turn a Python or R command-line script into a validated, reproducible desktop app — **no terminal required.**

![ScriptOS running on macOS](docs/assets/macbook-mockup.png)

**[📖 Full guide](https://lukasinscience.github.io/ScriptOS/)** — a complete walkthrough using the example scripts in `tests/fixtures/`.

## What it does

Drag a `.py` or `.R` script onto ScriptOS and it:

- Auto-generates a form from the script's `argparse`/`optparse` flags
- Detects dependencies and checks them against the interpreter/environment you pick
- Flags scripts that would hang (waiting on `input()`) or run risky code (`eval`, `os.system`, ...) before you click Run
- Shows the exact command it's about to run, live, as you fill in the form
- Streams live output, keeps a run history, and writes a reproducibility report (command, parameters, environment, duration) for every run
- Lets you cap memory/CPU so a runaway script gets killed automatically instead of eating your machine

Plus, for people who manage more than one script:

- **Environments** — isolated per-script Python installs (`~/.scriptos/envs/`), created and installed into with one click
- **Secrets Wallet** — encrypted local storage for API keys/passwords a script needs, injected as environment variables at run time, never shown in the command preview
- **Workflows** — chain scripts sequentially, each step's output auto-wired into the next step's input
- **CLI + Power Terminal** — a `scriptos` command line companion, plus a directory + environment picker that opens a terminal already `cd`'d and `source activate`'d

## Tool definitions (programs without argparse)

Many command-line programs (`samtools`, `gmx`, the RELION tools, ...) are not Python scripts, so ScriptOS cannot read their flags from code. A **tool definition** is a small text file in TOML format that lists the flags by hand. ScriptOS then gives you the same form, live command preview and validation as for a script.

```toml
[tool]
name = "relion_mask_create"
executable = "relion_mask_create"   # found on PATH, or a full path

[[flags]]
flag = "--i"
type = "file_in"                    # file_in, file_out, directory, int, float, bool, choice, str
help = "Input map"
required = true

[[flags]]
flag = "--ini_threshold"
type = "float"
```

- **Load it:** `File > Load Script` (or drop the `.toml` on the window), or on the command line `scriptos tool run my.toml --set i=map.mrc` (add `--dry-run` to only print the command).
- **Where definitions live:** seven RELION definitions ship inside the package (`File > Tool Definitions`, or `scriptos tool list`). Your own files can be anywhere; ScriptOS never writes next to them, run logs go to `~/ScriptOS_runs`.
- **Safety:** a definition can name any program, so one that does not ship with ScriptOS needs your confirmation before it runs (dialog in the app, `--yes` on the command line). Programs are started as an argument list, never through a shell.
- **No definition yet?** `scriptos tool from-help <program> --yes` drafts one from the `--help` text. It is a heuristic starting point; check the result.

## Installing

Grab the latest build from **[Releases](../../releases/latest)** — no Python, no terminal:

- **macOS:** download `ScriptOS.dmg`, open it, drag ScriptOS into Applications. The app is not signed with an Apple developer certificate yet, so on the first start right-click ScriptOS in Applications, choose **Open**, then **Open** again.
- **macOS with Homebrew** (Apple Silicon): `brew install --cask LUKASinScience/tap/scriptos`
- **Windows:** download `ScriptOS-windows.zip`, unzip it, run `ScriptOS.exe`
- **Linux:** command line via `pipx` (below). Experimental desktop build: download `ScriptOS-linux.tar.gz`, extract, run `./ScriptOS/ScriptOS`; needs Qt system libraries (see the guide). Untested on a real distribution
- **Command line only (any system with Python 3.11+):** `pipx install scriptos`; add the desktop app with `pipx install "scriptos[gui]"` and start it with `scriptos-gui`

Releases are built automatically by [`.github/workflows/release.yml`](.github/workflows/release.yml)
whenever a `v*` tag is pushed; the release is created as a draft and published by hand. Tests run on macOS, Windows and Ubuntu via [`tests.yml`](.github/workflows/tests.yml). To build a copy yourself instead, see
[`BUILD_WINDOWS.md`](BUILD_WINDOWS.md) (Windows) or run `./build.sh && ./make_dmg.sh` (macOS).

## Developing

```bash
python3 -m venv .venv
.venv/bin/pip install -e . PySide6 cryptography psutil pytest
.venv/bin/python -m scriptos.main
.venv/bin/python -m pytest tests/ -q
```

## What ScriptOS is not

- Not a workflow engine — one script, one run (Workflows are a simple linear chain, not a DAG)
- Not a replacement for the command line for people who already use it
- Never installs anything without you clicking a button first
- Never touches your OS keychain — the secrets wallet is entirely local to `~/.scriptos`
- Not a security sandbox — the risk scan and resource limits are heads-ups and safety nets, not isolation

## More

- [Security notes](docs/security.md): secrets wallet encryption, risk scan limits
- [R scripts and Linux status](docs/r-and-linux.md)
- [SECURITY.md](SECURITY.md), [CONTRIBUTING.md](CONTRIBUTING.md)

## License

[MIT](LICENSE)
