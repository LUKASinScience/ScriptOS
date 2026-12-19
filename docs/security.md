# Security notes

What ScriptOS protects, and what it does not. Everything below is taken from the code (`scriptos/environments/credentials.py`, `scriptos/discovery/risk_scan.py`).

## Secrets wallet

| | |
|---|---|
| Algorithm | [Fernet](https://cryptography.io/en/latest/fernet/) from the `cryptography` package (AES-128-CBC with HMAC-SHA256 authentication) |
| Key | One random Fernet key, generated on first use, stored in `~/.scriptos/secret.key` (file mode 0600) |
| Data | `~/.scriptos/credentials.enc.json` (mode 0600): JSON of set name, key name, encrypted value. **Set and key names are plaintext; only values are encrypted.** |
| OS keychain | Not used. No macOS Keychain, Windows Credential Locker or Secret Service |
| Use in a run | Values are decrypted and passed to the script as environment variables, never added to the command line by ScriptOS. If the same value is typed as an argument, `command.json` and the run record show `***` (values under 4 characters only as a whole argument or after `=`); the command preview and the logs are not redacted |

Honest limits:

- The key file lies in the same folder as the encrypted data and is not protected by a password. Anyone who can read your home folder (or a backup of it, or a copy of the folder) can decrypt the wallet. The encryption protects against casual looking and accidental sharing of the JSON file, not against an attacker with your account.
- The script you run receives the plain values and can print or send them anywhere.
- **If `secret.key` is lost or replaced** (deleted, new key generated), the old values cannot be decrypted. A run with that credential set is then refused with a warning naming the keys; nothing is changed or deleted, and restoring the original key file makes them readable again. Without it there is no recovery: enter the values again (saving a value creates a new key if none exists).
- The 0600 permissions come from `os.chmod`. On Windows this only changes the read-only flag and does not give real access control; the code does not set a Windows ACL. Treat the Windows wallet as protected only by your user profile.
- The key file is created first and `chmod`ed right after; the encrypted store is `chmod`ed after writing. This leaves a tiny window on shared machines.
- `directories.json` (saved directories, `dir_wallet.py`) is plain JSON and holds no secrets.

## Risk scan

Shown on the analysis card for **Python scripts**. It parses the script with Python's `ast` module and lists what it finds. It never blocks a run.

What it flags:

- Calls by name (any `name()` or `.name()`): `eval`, `exec`, `compile`, `system`, `popen`, `remove`, `rmtree`, `loads`
- `run(..., shell=True)`
- Imports of `socket`, `ctypes`, `pickle`, `marshal`

Known gaps:

- Not a sandbox and not a security verdict. A script can always hide what it does (`getattr`, `__import__`, `importlib`, encoded strings, aliases such as `from os import system as s` are not resolved).
- Matches by name only, so there are false positives (`list.remove()`, `json.loads()` are flagged) and the message may not match the real call.
- Not flagged: `subprocess.Popen/call/check_output(..., shell=True)` (only `run`), network libraries other than `socket` (`requests`, `urllib`, `http.client`), file writes (`open(..., "w")`, `unlink`, `shutil.move`), `os.exec*`/`os.spawn*`.
- Scans only the main script, not modules it imports or downloads at run time.
- If the script has a syntax error or cannot be read, the scan returns nothing, which looks the same as "clean".
- **R scripts are not scanned** (the check runs only for Python tools). Tool definitions for other programs are not scanned either.

Resource limits (memory, time) stop runaway scripts but do not restrict what a script may do: it can read and delete anything your user can.
