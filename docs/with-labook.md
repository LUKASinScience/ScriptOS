# Working with LaBook

Optional. ScriptOS runs fine alone.

[LaBook](https://github.com/LUKASinScience/LaBook) is a lab notebook. ScriptOS can write a **run record** for a tool run, and LaBook's Provenance tab can display it.

- **Switch on (default off):** tick *Write a run record* on the run page, or use `scriptos tool run <definition> --set FLAG=VALUE --record`.
- **Result:** `<run folder>.runrecord.json` in the run folder (CLI: runs go to `./runs`). It holds command, input and output files with SHA-256, and run times.
- **In LaBook:** Provenance tab, **Open record file**.
- **What flows:** only that file, only when you open it. Files over 1 GB get no checksum. A secret passed as a command-line argument appears in clear text in the record (and already in `command.json`): pass secrets through the wallet's environment variables instead.
- **Not covered:** `scriptos run` and workflows have no `--record`.
