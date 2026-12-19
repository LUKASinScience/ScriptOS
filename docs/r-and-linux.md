# R scripts and Linux status

## R scripts

Everything here is derived from `scriptos/discovery/r_parser.py` and `scriptos/validation/dependency_checker.py`.

**Versions.** ScriptOS runs `Rscript` from your `PATH`. It does not check or require an R version, and the CI does not install R, so no R version is tested. Any R that can run your script and `optparse` should work, but none is guaranteed.

**Parameters.** Read by text matching (regular expressions with balanced parentheses, no real R parser) from `optparse::make_option()` calls:

- Flags: the long flag (`--name`), else the last one
- `type`: `character` (becomes text, or a file/folder field if name and help suggest it), `double`/`numeric` (float), `integer`; unknown types become text
- `action = "store_true"/"store_false"`: checkbox
- `help` (description) and `default`; `default = NULL` means required
- The first leading `#` comment line becomes the description

Limits: scripts without `optparse` (for example `commandArgs()` only or `argparse`) give no form. `make_option` calls with unusual nesting, a `help` built from `paste()`, or non-string defaults may be misread.

**Packages.** `library(x)` and `require(x)` calls are collected as dependencies, except base R packages and `optparse`. Each one is checked with `requireNamespace()` in `Rscript`. ScriptOS **does not install R packages** and has no R environments (the Environment selector applies to Python only; there is no `renv`/conda handling). A missing package is listed with a suggested `conda install -c conda-forge r-<name>` line; install it yourself, for example `install.packages("name")` in R. Packages loaded other ways (`pkg::fun()` without `library`, `loadNamespace`) are not detected. Package names are lower-cased for the conda hint, which does not fit every CRAN name.

**Example.** `tests/fixtures/runnable_r_tool.R` needs only `optparse` and base R:

```r
suppressMessages(library(optparse))
option_list <- list(
  make_option(c("-i", "--input"), type="character", default=NULL, help="Input CSV file"),
  make_option(c("-t", "--threshold"), type="double", default=0.05, help="Significance threshold")
)
opt <- parse_args(OptionParser(option_list=option_list))
```

Load it with `tests/fixtures/samples.csv` as input. The parser has unit tests (`tests/test_discovery_r.py`).

## Linux status

| Part | Status | Basis |
|---|---|---|
| Test suite (pytest) | Supported | Runs on `ubuntu-latest` with Python 3.11 in `.github/workflows/tests.yml`, with Qt in offscreen mode |
| Command line (`pipx install scriptos`) | Supported, same code as the tests | Python 3.11 or newer |
| Desktop app, source install (`scriptos[gui]`) | Untested on real desktops | Only started offscreen in CI |
| Prebuilt `ScriptOS-linux.tar.gz` | Experimental | Built by `release.yml` with PyInstaller on Ubuntu; smoke test = starts and still runs after 8 s under `xvfb`. No click-through test, no other distributions or Wayland tested |
| Distro packages (apt, Flatpak, AppImage) | Not available | |
| R scripts on Linux | Untested | CI has no R |

Please report problems on [GitHub issues](https://github.com/LUKASinScience/ScriptOS/issues).
