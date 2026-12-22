# Working with LaBook

Optional. ScriptOS runs fine alone.

[LaBook](https://github.com/LUKASinScience/LaBook) is a lab notebook. ScriptOS can write a **run record** for a tool run, and LaBook's Provenance tab will be able to display it from LaBook's next release on.

- **Switch on (default off):** tick *Write a run record* on the run page or the workflows page (one record per step), or use `scriptos run --record script.py ...` or `scriptos tool run <definition> --set FLAG=VALUE --record`. With `scriptos run`, `--record` goes before the script name; after it, it is passed to the script.
- **Result:** `<run folder>.runrecord.json` in the run folder (CLI: runs go to `./runs`; workflows: `runs` next to each script). It holds command, input and output files with SHA-256, and run times.
- **In LaBook** (from its next release): Provenance tab, **Open record file**.
- **What flows:** only that file, only when you open it. Files over 1 GB get no checksum. Wallet values of the credential set used for the run are written as `***` if they appear in the command (values under 4 characters only when they are a whole argument or follow `=`). Other secrets typed as arguments appear in clear text in the record and `command.json`: pass secrets through the wallet's environment variables instead. `stdout.log`/`stderr.log` are not redacted.
- **CLI with `--record`:** the script gets no keyboard input, and its output passes through a pipe (it may arrive later). `scriptos run` lists as inputs the existing files named on the command line, except values of flags detected as outputs.
- **Not covered:** outputs written outside the run folder are not listed; directory inputs are not hashed.
