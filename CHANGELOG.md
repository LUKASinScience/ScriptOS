# Changelog

## 0.4.0

- Run records: `scriptos run --record` and workflows write a record that LaBook can open
- Secrets wallet: clearer errors, secrets redacted from output, a damaged wallet file is kept
- Fixes: run folders no longer collide, several hangs, inverted `store_false` flags, app builds missing data
- New guide pages (security, R and Linux, working with LaBook)

## 0.3.0

- File > Load Example (`hello_stats`, `reliontree_tree`) and File > Presets (save/apply form values per script, stored in `~/.scriptos/presets.json`; no delete/rename yet)
- Experimental Linux desktop build (`ScriptOS-linux.tar.gz`), untested on a real distribution
- CI: tests on macOS, Windows and Ubuntu; releases are created as drafts
- Guide: download buttons per operating system and step-by-step install for macOS, Windows and Linux

- Python package renamed from `app` to `scriptos` (`import scriptos`); the `scriptos` command and, with `scriptos[gui]`, `scriptos-gui` come from the same package
- pip CLI companion: `pipx install scriptos` gives the command line without the desktop app; PySide6 is only needed for the GUI
- macOS app: bundle identifier `io.github.lukasinscience.scriptos` and the version are now set in `Info.plist` (from `pyproject.toml`)
- Fixed: Windows build script used the old `app\main.py` path
- Tool definitions are hidden from the "Environment" dropdown: it had no effect for them
- Tool definitions: a small TOML file (flags, types, help, required, choices) turns a program without argparse into the same form, preview and validation as a script. Seven RELION command-line programs are shipped (`relion_postprocess`, `relion_mask_create`, `relion_image_handler`, `relion_reconstruct`, `relion_star_handler`, `relion_particle_subtract`, `relion_particle_symmetry_expand`)
- Definitions not shipped with ScriptOS only run after an explicit confirmation (dialog / `--yes`); programs are started as an argument list, never through a shell
- `scriptos tool list`, `scriptos tool run <name|file.toml> --set flag=value`, and `scriptos tool from-help <program>` (heuristic `--help` draft parser for the flags; a starting point, not a replacement for a definition)
- Choice parameters are now validated against their allowed values
- Fixed: a boolean parameter set to false/0/no is no longer passed as a flag

## 0.2.0

- Static risk scan for Python scripts (flags `eval`, `os.system`, `pickle.loads`, etc.) shown on the analysis card
- Optional memory/CPU limits that auto-kill a runaway run
- Light mode is now the default theme (dark still selectable, takes effect after restart)
- Power Terminal now brings the opened Terminal.app window to the foreground
- GitHub Actions release pipeline: pushing a `v*` tag builds `ScriptOS.dmg` (macOS) and `ScriptOS-windows.zip` (Windows) and attaches them to a GitHub Release
- MIT license
- Fixed: interpreter detection (R, Python) missing Homebrew installs in GUI-launched builds
- Fixed: Windows CI build running under the wrong shell
- Real screenshots and a complete walkthrough guide

## 0.1.0

- Initial release: script discovery (Python/R), auto-generated forms, environments, secrets wallet, workflows, CLI + Power Terminal
