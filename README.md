<div align="center">

<img src="docs/assets/logo.png" alt="ScriptOS logo" width="96">

# ScriptOS

Turn a Python or R command-line script into a validated, reproducible desktop app — **no terminal required.**

[![Latest release](https://img.shields.io/github/v/release/LUKASinScience/ScriptOS)](https://github.com/LUKASinScience/ScriptOS/releases/latest)
[![Tests](https://github.com/LUKASinScience/ScriptOS/actions/workflows/tests.yml/badge.svg)](https://github.com/LUKASinScience/ScriptOS/actions/workflows/tests.yml)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)

[![Open the guide](https://img.shields.io/badge/%F0%9F%93%96_Open_the_guide-2563eb?style=for-the-badge)](https://lukasinscience.github.io/ScriptOS/)

[![Download for macOS](https://img.shields.io/badge/Download-macOS-111111?style=for-the-badge&logo=apple)](https://github.com/LUKASinScience/ScriptOS/releases/latest)
[![Download for Windows](https://img.shields.io/badge/Download-Windows-0078D4?style=for-the-badge)](https://github.com/LUKASinScience/ScriptOS/releases/latest)
[![Download for Linux](https://img.shields.io/badge/Download-Linux_%28experimental%29-555555?style=for-the-badge&logo=linux&logoColor=white)](https://github.com/LUKASinScience/ScriptOS/releases/latest)

<sub>macOS: Apple Silicon, macOS 15 or newer. The app is not signed with an Apple developer certificate yet: see [Installing](#installing) for the first start.</sub>

</div>

![ScriptOS running on macOS](docs/assets/macbook-mockup.png)

## What it does

Drag a `.py` or `.R` script onto ScriptOS and it:

- **Builds the form** from the script's `argparse`/`optparse` flags and shows the exact command, live
- **Checks before you run:** dependencies, scripts that would hang on `input()`, and risky code (`eval`, `os.system`, ...)
- **Keeps a record:** live output, run history and a reproducibility report (command, parameters, environment, duration) for every run; `scriptos run --record` and Workflows also write a run record that [LaBook can open](docs/with-labook.md)
- **Limits resources:** cap memory/CPU so a runaway script gets killed automatically
- **Scales past one script:** isolated environments, an encrypted Secrets Wallet, linear Workflows, a CLI and a Power Terminal

<table>
<tr>
<td width="50%"><img src="docs/assets/shots/workflows.png" alt="Workflows page"></td>
<td width="50%"><img src="docs/assets/shots/secrets-wallet.png" alt="Secrets Wallet tab"></td>
</tr>
</table>

## Quick start

1. Download ScriptOS for your system (buttons above, details under [Installing](#installing)).
2. Drag a `.py` or `.R` script onto the window.
3. Fill in the form, check the command preview, click **Run**.

<details>
<summary><b>All features in detail</b></summary>

- Environments: isolated per-script Python installs (`~/.scriptos/envs/`), created and installed into with one click
- Secrets Wallet: encrypted local storage for API keys/passwords a script needs, injected as environment variables at run time, never shown in the command preview
- Workflows: chain scripts sequentially, each step's output auto-wired into the next step's input
- CLI + Power Terminal: a `scriptos` command line companion, plus a directory + environment picker that opens a terminal already `cd`'d and `source activate`'d

</details>

<details>
<summary><b>Tool definitions (programs without argparse)</b></summary>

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

</details>

## Installing

Grab the latest build from **[Releases](../../releases/latest)** — no Python, no terminal:

- **macOS:** download `ScriptOS.dmg`, open it, drag ScriptOS into Applications. The app is not signed with an Apple developer certificate yet, so on the first start right-click ScriptOS in Applications, choose **Open**, then **Open** again.
- **Windows:** download `ScriptOS-windows.zip`, unzip it, run `ScriptOS.exe`
- **Linux:** command line via `pipx` (below). Experimental desktop build: download `ScriptOS-linux.tar.gz`, extract, run `./ScriptOS/ScriptOS`; needs Qt system libraries (see the guide). Untested on a real distribution
- **Command line only (any system with Python 3.11+):** ScriptOS is not on PyPI yet, so install from GitHub with `pipx install git+https://github.com/LUKASinScience/ScriptOS`; for the desktop app too use `pipx install "scriptos[gui] @ git+https://github.com/LUKASinScience/ScriptOS"` and start it with `scriptos-gui`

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
