# ScriptOS

**Run Python and R scripts like a real app — no terminal, no setup headaches.**

<div class="os-downloads" markdown>

[:material-apple: Download for macOS](https://github.com/LUKASinScience/ScriptOS/releases/latest/download/ScriptOS.dmg){ .md-button .os-btn data-os="mac" }
[:material-microsoft-windows: Download for Windows](https://github.com/LUKASinScience/ScriptOS/releases/latest/download/ScriptOS-windows.zip){ .md-button .os-btn data-os="windows" }
[:material-linux: Download for Linux](https://github.com/LUKASinScience/ScriptOS/releases/latest/download/ScriptOS-linux.tar.gz){ .md-button .os-btn data-os="linux" }

</div>

<p class="os-req">macOS: Apple Silicon (M1 or newer), macOS 15 or newer · Windows: 10 or 11, 64-bit · Linux: experimental</p>

[Quick start](#your-first-run-in-2-minutes) · [All versions](https://github.com/LUKASinScience/ScriptOS/releases){ target="_blank" rel="noopener" }

![ScriptOS running on macOS](assets/macbook-mockup.png)

## Why ScriptOS

- **Point, click, run.** Load a script and ScriptOS builds the form for its parameters — no flags to remember.
- **Dependencies handled.** It shows what a script needs and installs it into an isolated environment, only when you click.
- **Safe by default.** A risk scan warns about suspicious code, and memory/time limits stop runaway scripts.
- **Secrets stay secret.** API keys live in an encrypted local wallet and never appear in the command line.
- **Reproducible.** Same script, same environment, same result — every time.

## Installing and starting ScriptOS

Pick your system. You don't need a terminal for any of this.

=== "macOS"

    **You need:** a Mac with Apple Silicon (M1, M2, M3 or newer) and macOS 15 or newer.
    Not sure? Click the Apple menu  → **About This Mac**: it shows "Chip: Apple M…" and the macOS version.

    1. Click **Download for macOS** at the top of this page. The file **`ScriptOS.dmg`** lands in your *Downloads* folder.
    2. Double-click **`ScriptOS.dmg`**. A window appears with the ScriptOS icon and an *Applications* folder.
    3. **Drag the ScriptOS icon onto the Applications folder.** Wait until copying is done,
       then close the window and eject the disk (right-click it on the desktop → *Eject*).
    4. Open **Applications** and double-click **ScriptOS** — or press **Cmd + Space**, type
       "ScriptOS" and press Return.

    !!! note "First start: \"ScriptOS can't be opened\""
        macOS is careful with apps that don't come from the App Store. If you see this message,
        **right-click ScriptOS → Open → Open**. You only need to do this once.
        [Apple's help page](https://support.apple.com/guide/mac-help/open-a-mac-app-from-an-unidentified-developer-mh40616/mac){ target="_blank" rel="noopener" }

        <!-- TODO screenshot: assets/shots/first-start-mac.png (Gatekeeper dialog) -->

    ??? tip "Alternative for Homebrew users"
        If you already use [Homebrew](https://brew.sh){ target="_blank" rel="noopener" }:

        ```bash
        brew install --cask LUKASinScience/tap/scriptos
        ```

        Same app as the `.dmg`; update with `brew upgrade --cask scriptos`.

=== "Windows"

    **You need:** Windows 10 or 11 (64-bit).

    1. Click **Download for Windows** at the top of this page. The file **`ScriptOS-windows.zip`** lands in your *Downloads* folder.
    2. **Right-click** the file → **Extract All…** → **Extract**. A new folder opens.
       (Don't start ScriptOS from inside the zip — it won't work properly.)
    3. Move the folder somewhere permanent, for example *Documents*.
    4. Open the folder and double-click **`ScriptOS.exe`**.
       Tip: right-click it → **Send to → Desktop (create shortcut)** for a desktop icon.

    !!! note "First start: \"Windows protected your PC\""
        Click **More info → Run anyway**. You only need to do this once.

        <!-- TODO screenshot: assets/shots/first-start-windows.png (SmartScreen dialog) -->

=== "Linux"

    !!! warning "Experimental"
        The Linux app has only been tested automatically (it starts without crashing), not yet
        on a real Linux desktop. Please report problems on
        [GitHub](https://github.com/LUKASinScience/ScriptOS/issues){ target="_blank" rel="noopener" }.

    1. Click **Download for Linux** at the top of this page (`ScriptOS-linux.tar.gz`).
    2. Extract it: right-click → *Extract Here* in your file manager, or `tar -xzf ScriptOS-linux.tar.gz`.
    3. Open the new **ScriptOS** folder and start **`ScriptOS`** (or `./ScriptOS/ScriptOS` in a terminal).
    4. If it doesn't start, install the Qt system libraries. On Debian/Ubuntu:

        ```bash
        sudo apt-get install libxcb-cursor0 libxkbcommon-x11-0 libxcb-icccm4 libxcb-image0 \
          libxcb-keysyms1 libxcb-render-util0 libxcb-shape0 libegl1
        ```

Use the **house icon** (top left) any time to get back to your loaded script — it works from
anywhere, including the Environments page.

Want the command line, the source code or a development setup? See [For developers](#for-developers).

## Your first run in 2 minutes

![Analysis card for a loaded script](assets/shots/analyze-run.png)

1. Start ScriptOS and **drag a `.py` or `.R` file** onto the window (or use **File → Load Script…**).
2. Read the **analysis card**: it lists the script's parameters and any missing packages.
3. Fill in the fields, then click **Run**.
4. Watch the **Logs** tab live; results appear in the **Files** tab.

No script at hand? **File → Load Example** opens a small demo script that ships with ScriptOS.

## Walkthrough: the basics

Every path below is a real file already in the ScriptOS project — clone/open the
project folder and follow along exactly. Nothing here needs the internet except
the one-time environment/package installs.

These four steps cover everyday use. Want more? Continue with [Advanced](#walkthrough-advanced).

### 1. Run a plain script (no dependencies, no environment needed)
![analyze.py after a successful run: logs and a reproducibility summary](assets/shots/analyze-run.png)

1. Launch ScriptOS, drag `tests/fixtures/analyze.py` onto the window.
2. The analysis card shows: 5 parameters detected, no dependencies (stdlib only).
3. In the **Input** field, drag in `tests/fixtures/samples.csv` (or click its folder icon to browse).
4. Watch the **command preview** update live as you type.
5. Click **Run**. The Logs tab streams output; when it finishes, open the **Report**
   tab — that's your reproducibility record (exact command, parameters, duration).

### 2. Create an environment and install real dependencies
![Analysis card showing a missing dependency](assets/shots/env-missing-dep.png)

1. Click **Environments** (top right) → **Environments** tab → **+ New environment**,
   name it `demo`.
2. Go back (arrow-left) to your script, load `tests/fixtures/plot_histogram.py` instead
   (drag it on, or use **File → Recent Scripts** if you loaded it before).
3. Its analysis card shows `pandas` and `matplotlib` as **✗ not installed** — that's
   checked against whatever's currently selected in the **Environment** dropdown.
4. Set the **Environment** dropdown to `demo`. The dependency list re-checks against
   that environment — still missing there too.

   ![Naming a new environment](assets/shots/env-create-dialog.png)

5. Click **Install missing dependencies into this environment**. Watch pip run live;
   when it's done, both packages show ✓.

   ![Dependency resolved after install, environment attached to the script](assets/shots/env-installed.png)
6. Fill **Input** with `tests/fixtures/samples.csv`, leave **Output Dir** as `.`, click **Run**.
7. Open the **Files** tab — `histogram.png` is listed; double-click to open it.
8. Reload the same script later (or reopen ScriptOS) — the `demo` environment is
   still selected automatically. Check **Environments → Environments tab → demo** and
   you'll see "Activated for: plot_histogram.py" and its on-disk location.

### 3. Store a secret in the wallet and use it in a run
![Secrets Wallet tab](assets/shots/secrets-wallet.png)

1. **Environments → Secrets Wallet tab → + New set**, name it `Demo Credentials`,
   enter a key like `API_TOKEN` and any test value.
2. Back on a loaded script, set the **Secrets** dropdown to `Demo Credentials`.
3. Look at the **command preview** — the secret is *not* there. It's injected only
   into the script's environment variables at run time, never as a visible argument.
   (To prove it to yourself: temporarily add `import os; print(os.environ.get("API_TOKEN"))`
   to a test script and run it — you'll see the value in the Logs tab, and only there.)
4. The wallet's key file and encrypted store live in `~/.scriptos/` — check
   `cat ~/.scriptos/credentials.enc.json` yourself; it's ciphertext, not your value.

### 4. Run an R script
![runnable_r_tool.R after a successful run](assets/shots/r-script-run.png)

1. Install R once if you haven't: `brew install r`
2. Install the one R package ScriptOS's discovery relies on:
   `Rscript -e 'install.packages("optparse", repos="https://cloud.r-project.org")'`
3. Load `tests/fixtures/runnable_r_tool.R` — no extra dependencies, safe to run immediately.
4. Set **Input** to `tests/fixtures/samples.csv`, click **Run** — same workflow as Python,
   just a different interpreter under the hood.

## Walkthrough: advanced

Optional extras: workflows, the command line, safety checks and limits. Same example files as above.

### 5. Chain two scripts as a workflow
![Workflows page](assets/shots/workflows.png)

Workflows are a simple linear chain — not a full pipeline engine. Each step's
declared output feeds the next step's first file/directory input, automatically.

1. Click **Workflows** (top right) → **+ New workflow**, name it `demo chain`.
2. **+ Add step** twice: pick `tests/fixtures/workflow_step_a.py`, then
   `tests/fixtures/workflow_step_b.py`.
3. Click **Run workflow**. Step 1 writes a result file; step 2 automatically
   receives step 1's output location and reads it back — no path typed by hand.

### 6. Use the command line (for people who already live in a terminal)

ScriptOS ships a small `scriptos` CLI that shares the same environments and
manifests as the GUI:

```bash
scriptos list                       # environments + which scripts use them
scriptos new my-env                 # create one
scriptos activate my-env            # opens a subshell with it on PATH
scriptos run tests/fixtures/analyze.py --env my-env -- --input tests/fixtures/samples.csv
```

Or skip the CLI entirely: on the Environments page, each environment shows a
copyable `source .../bin/activate` line — that's a plain Python venv, so any
tool that understands venvs (including your own shell) works with it directly.

### 7. Power Terminal: jump straight into a directory + environment
![Power Terminal tab](assets/shots/power-terminal.png)

For working from a plain terminal without keeping a tab open just to stay
oriented. Two independent wallets you mix and match:

```bash
scriptos dir new my-project ~/Desktop/my-project     # save a directory once
scriptos activate my-env --dir my-project            # cd + activate in one step
```

Or in the app: **Environments → Power Terminal tab** — pick an environment and
a saved directory from the two dropdowns, get a copyable `cd ... && source
.../bin/activate` line, or click **Open Terminal here** to launch a new
Terminal.app window already sitting in that directory with that environment active.

### 8. See what a script without CLI flags looks like
![interactive_script.py failing fast with EOFError instead of hanging](assets/shots/interactive-error.png)

Load `tests/fixtures/interactive_script.py` — it calls `input()` and has zero
argparse flags. The analysis card warns about both: no configurable parameters, and
a script that would otherwise hang forever waiting for typed input (ScriptOS makes
it fail fast with a clear error instead).

### 9. Check a script for risky code before running it
![Risky-code warning on the analysis card](assets/shots/risky-script.png)

Load `tests/fixtures/risky_script.py` — it uses `eval()`, `os.system()`, and
`pickle.loads()`. The analysis card flags each one with a plain-language reason.
This is a static heads-up, not a security verdict — a script that hides what it's
doing can still slip past it, so only run scripts from sources you trust.

### 10. Stop a runaway script automatically

Load `tests/fixtures/memory_hog.py`, set **Memory limit (MB)** to `50`, and run it —
it allocates far more than that and gets killed automatically, with the reason
shown in the log. Leave both limit fields blank (the default) to run unrestricted.
This is a safety net for scripts that spiral out of control, not an isolation
boundary — a script can still do anything your user account can until a limit is hit.

### 11. A real-world example: a RELION job tree

`tests/fixtures/reliontree_tree.py` wraps the `tree` command of
[reliontree](https://github.com/LUKASinScience/reliontree), a viewer for RELION job lineages. It is a good example of
turning someone else's command-line tool into a form: the wrapper has four flags, so ScriptOS shows a folder picker for
the RELION project, a format drop-down (text, SVG, HTML, JSON) and an output file field. Create an environment, install
reliontree into it from its GitHub page, pick a RELION project directory and run. With `text` and no output file, the
job list appears in the log.

## Programs without argparse: tool definitions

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

## Installing R

Only needed for `.R` scripts. ScriptOS checks whether R (`Rscript`) is installed and tells you if it is missing.

=== "macOS"

    Download the installer for Apple Silicon from [CRAN](https://cloud.r-project.org/bin/macosx/){ target="_blank" rel="noopener" }
    and double-click it. Homebrew users: `brew install r`.

=== "Windows"

    Download **base R** from [CRAN](https://cloud.r-project.org/bin/windows/base/){ target="_blank" rel="noopener" },
    run the installer and keep the default settings. Restart ScriptOS afterwards.

=== "Linux"

    ```bash
    sudo apt-get install r-base     # Debian/Ubuntu
    ```

ScriptOS reads an R script's parameters from `optparse` (`make_option()` calls). If a script needs it,
install it once from R: `install.packages("optparse")`.

## Appearance

**Light mode is the default.** Switch via **View → Appearance → Dark / Light** in
the menu bar. ScriptOS offers to restart so the change applies cleanly.

## Uninstalling

=== "macOS"

    Drag **ScriptOS** from *Applications* to the Trash. Your environments, presets and the secrets
    wallet stay in the hidden folder `~/.scriptos`; delete it too if you want everything gone.
    Homebrew: `brew uninstall --cask --zap scriptos`.

=== "Windows"

    Delete the ScriptOS folder (and the desktop shortcut, if you made one). Your data stays in
    `%USERPROFILE%\.scriptos`; delete that folder too if you want everything gone.

=== "Linux"

    Delete the extracted ScriptOS folder. Your data stays in `~/.scriptos`.

## What ScriptOS is not

- Not a full pipeline engine — workflows are simple linear chains
- Not a replacement for the command line for people who already use it
- Never installs anything without you clicking a button first
- Never touches your OS keychain — the secrets wallet is entirely local to `~/.scriptos`
- Not a security sandbox — the risk scan and resource limits are heads-ups and
  safety nets, not isolation; only run scripts from sources you trust

## Example scripts and presets

**File → Load Example** opens a script shipped with ScriptOS (`hello_stats`, a dependency-free demo, and the `reliontree_tree` wrapper, which needs reliontree installed).

With a script loaded, **File → Presets → Save current form as…** stores the filled-in form under a name you enter. The same menu lists the saved presets for that script; picking one fills the form. Presets are kept per script (bound to its file path, so a moved script starts with none) in `~/.scriptos/presets.json`. Deleting or renaming a preset is not possible yet.

## For developers

Nothing in this section is needed to use ScriptOS.

=== "Command line (pip)"

    The `scriptos` command-line tool (`scriptos list`, `scriptos run`, saved environments) is a
    Python package and needs Python 3.11 or newer:

    ```bash
    pipx install scriptos
    pipx install "scriptos[gui]"    # optional: also the desktop app, start it with: scriptos-gui
    ```

=== "Build it yourself"

    [Download or clone the repository](https://github.com/LUKASinScience/ScriptOS){ target="_blank" rel="noopener" },
    then open a terminal in its folder:

    ```bash
    ./build.sh          # macOS: produces dist/ScriptOS.app
    ./make_dmg.sh       # macOS: produces ScriptOS.dmg
    ```

    On Windows, run `build_windows.bat` — see
    [BUILD_WINDOWS.md](https://github.com/LUKASinScience/ScriptOS/blob/main/BUILD_WINDOWS.md){ target="_blank" rel="noopener" }.

=== "Developer mode"

    For changing ScriptOS's own code. Requires [Python 3](https://www.python.org/downloads/){ target="_blank" rel="noopener" }.

    ```bash
    python3 -m venv .venv
    .venv/bin/pip install PySide6 cryptography pytest
    .venv/bin/python -m scriptos.main
    ```

=== "Tests and releases"

    Tests (`pytest`) run in CI on macOS, Windows and Ubuntu (`.github/workflows/tests.yml`). Pushing a
    `v*` tag builds the macOS, Windows and Linux packages and creates the GitHub Release as a
    **draft**; publish it by hand after checking the files.
