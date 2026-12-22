"""scriptos: a small command-line companion for terminal-first workflows.

Everything here reuses the same environments and discovery logic as the GUI —
for people who'd rather activate an environment and work from a shell once
things are set up, without giving up ScriptOS's dependency/environment tracking.
"""
import argparse
import os
import shlex
import subprocess
import sys
from pathlib import Path

from scriptos.core.tool import ParameterType
from scriptos.discovery.help_parser import parse_help_text
from scriptos.discovery.python_parser import parse_python_script
from scriptos.discovery.r_parser import parse_r_script
from scriptos.environments import assignments, dir_wallet, venv_manager
from scriptos.discovery.tool_definition import load_tool_definition, resolve_definition, shipped_definitions
from scriptos.execution.command_builder import build_command, interpreter_bin
from scriptos.validation.validators import is_runnable, validate_all


def cmd_list(args):
    envs = venv_manager.list_envs()
    if not envs:
        print("No environments yet. Create one with: scriptos new <name>")
        return
    for name in envs:
        print(f"{name}  ({venv_manager.env_dir(name)})")
        for script in assignments.scripts_using_env(name):
            print(f"  - {script}")


def cmd_new(args):
    ok, error = venv_manager.create_env(args.name)
    print("Created." if ok else f"Failed: {error}", file=None if ok else sys.stderr)
    sys.exit(0 if ok else 1)


def cmd_dir_new(args):
    dir_wallet.add_dir(args.name, args.path)
    print(f"Saved '{args.name}' -> {dir_wallet.get_path(args.name)}")


def cmd_dir_list(args):
    dirs = dir_wallet.list_dirs()
    if not dirs:
        print("No saved directories yet. Add one with: scriptos dir new <name> <path>")
        return
    for name in dirs:
        print(f"{name}  ({dir_wallet.get_path(name)})")


def cmd_activate(args):
    if args.name not in venv_manager.list_envs():
        print(f"No such environment: {args.name}", file=sys.stderr)
        print("Run 'scriptos list' to see what's available.", file=sys.stderr)
        sys.exit(1)

    target_dir = None
    if args.dir:
        target_dir = dir_wallet.get_path(args.dir) or args.dir
        if not Path(target_dir).is_dir():
            print(f"No such directory (saved or literal path): {args.dir}", file=sys.stderr)
            sys.exit(1)

    bin_dir = venv_manager.env_python(args.name).parent
    os.environ["VIRTUAL_ENV"] = str(venv_manager.env_dir(args.name))
    os.environ["PATH"] = f"{bin_dir}{os.pathsep}{os.environ.get('PATH', '')}"
    os.environ.pop("PYTHONHOME", None)
    if target_dir:
        os.chdir(target_dir)

    shell = os.environ.get("SHELL", "/bin/bash")
    where = f" in {target_dir}" if target_dir else ""
    print(f"Activating '{args.name}'{where} — type 'exit' to leave this shell.")
    os.execvp(shell, [shell])  # replaces this process, same as `conda activate`/`poetry shell`


def cmd_run(args):
    script_path = Path(args.script)
    if not script_path.exists():
        print(f"Script not found: {script_path}", file=sys.stderr)
        sys.exit(1)

    is_r = script_path.suffix.lower() == ".r"
    tool = (parse_r_script if is_r else parse_python_script)(str(script_path))
    interpreter = interpreter_bin(tool, args.env)
    command = [interpreter, str(script_path), *args.script_args]
    if args.record:
        _run_recorded(tool.name, command, _arg_files(tool, args.script_args))
    sys.exit(subprocess.run(command).returncode)


def _arg_files(tool, argv: list[str]) -> list[str]:
    """Existing files named on the command line, except values of flags detected as outputs."""
    outputs = {p.flag for p in tool.parameters if p.param_type == ParameterType.FILE_OUT}
    found, prev = [], ""
    for arg in argv:
        flag, eq, value = arg.partition("=") if arg.startswith("-") else (prev, "", arg)
        if flag not in outputs and Path(value).is_file():
            found.append(value)
        prev = "" if eq else arg
    return found


def _run_recorded(name: str, command: list[str], inputs: list[str]):
    """Run into ./runs with logs and a run record, then exit with the program's exit code."""
    from scriptos.execution.executor import run_tool
    result = run_tool(name, command, Path("runs"), record_inputs=inputs,
                      on_line=lambda s, t: print(t, file=sys.stderr if s == "stderr" else sys.stdout, flush=True))
    rec = next(result.run_dir.glob("*.runrecord.json"), None)  # none if the program could not start
    print(f"Run record: {rec}" if rec else "No run record: the program did not start.")
    sys.exit(result.exit_code)


def cmd_tool_list(args):
    for name, path in shipped_definitions().items():
        print(f"{name}  ({path})")


def _ask(prompt: str) -> str:
    """Answer to a yes/no prompt; no input (EOF) counts as "no". Windows reports NUL as a terminal."""
    try:
        return input(prompt).strip().lower()
    except EOFError:
        return ""


def cmd_tool_run(args):
    path = resolve_definition(args.definition)
    if not path:
        print(f"No such tool definition (file or shipped name): {args.definition}", file=sys.stderr)
        sys.exit(1)
    tool = load_tool_definition(path)
    values = dict(item.split("=", 1) for item in args.set if "=" in item)
    by_name = {p.name for p in tool.parameters}
    unknown = [k for k in values if k not in by_name]
    if unknown:
        print(f"Unknown flag name(s): {', '.join(unknown)}. Known: {', '.join(sorted(by_name))}", file=sys.stderr)
        sys.exit(1)
    results = validate_all(tool.parameters, values)
    for level, msg in results:
        if level == "error":
            print(f"✗ {msg}", file=sys.stderr)
    if not is_runnable(results):
        sys.exit(1)
    command = build_command(tool, values)
    print(shlex.join(command), flush=True)
    if args.dry_run:
        return
    if tool.needs_confirmation and not args.yes:
        # a definition from outside ScriptOS can name any program: ask before running it
        if not sys.stdin.isatty() or _ask(f"Run '{tool.executable}' as shown above? [y/N] ") != "y":
            print("Not run (needs confirmation: use --yes for a definition you trust).", file=sys.stderr)
            sys.exit(1)
    if args.record:
        from scriptos.execution.record import input_files
        _run_recorded(tool.name, command, input_files(tool, values))
    sys.exit(subprocess.run(command).returncode)


def cmd_tool_from_help(args):
    """Draft a definition from `<program> --help`. Running the program is itself the risky step."""
    if not args.yes:
        print(f"This runs '{args.program} --help' to read its options; add --yes to confirm.", file=sys.stderr)
        sys.exit(1)
    result = subprocess.run([args.program, "--help"], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=30)
    tool = parse_help_text(result.stdout + result.stderr, Path(args.program).name, args.program)
    for p in tool.parameters:
        print(f"{p.flag}\t{p.param_type.value}\t{p.description}")
    print(f"{len(tool.parameters)} flags found (a draft: review before relying on it).", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(prog="scriptos", description="Command-line companion to the ScriptOS app.")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="List saved environments and which scripts use them.").set_defaults(func=cmd_list)

    p_new = sub.add_parser("new", help="Create a new environment.")
    p_new.add_argument("name")
    p_new.set_defaults(func=cmd_new)

    p_activate = sub.add_parser("activate", help="Open a subshell with an environment active on PATH.")
    p_activate.add_argument("name")
    p_activate.add_argument("--dir", default=None, help="Saved directory name (or a literal path) to cd into first")
    p_activate.set_defaults(func=cmd_activate)

    p_dir = sub.add_parser("dir", help="Manage saved directories (the directory wallet).")
    dir_sub = p_dir.add_subparsers(dest="dir_command", required=True)
    p_dir_new = dir_sub.add_parser("new", help="Save a directory under a name.")
    p_dir_new.add_argument("name")
    p_dir_new.add_argument("path")
    p_dir_new.set_defaults(func=cmd_dir_new)
    dir_sub.add_parser("list", help="List saved directories.").set_defaults(func=cmd_dir_list)

    p_run = sub.add_parser("run", help="Run a script directly, optionally inside a saved environment.")
    p_run.add_argument("script")
    p_run.add_argument("--env", default=None, help="Environment name (default: system interpreter)")
    p_run.add_argument("--record", action="store_true",
                       help="Before the script name: run into ./runs and write a .runrecord.json (no keyboard input for the script)")
    p_run.add_argument("script_args", nargs=argparse.REMAINDER)
    p_run.set_defaults(func=cmd_run)

    p_tool = sub.add_parser("tool", help="Programs without argparse (relion_*, samtools, ...) described by a tool definition.")
    tool_sub = p_tool.add_subparsers(dest="tool_command", required=True)
    tool_sub.add_parser("list", help="List the tool definitions shipped with ScriptOS.").set_defaults(func=cmd_tool_list)
    p_tool_run = tool_sub.add_parser("run", help="Validate flags and run a program from its definition.")
    p_tool_run.add_argument("definition", help="Shipped name (e.g. relion_postprocess) or path to a .toml file")
    p_tool_run.add_argument("--set", action="append", default=[], metavar="FLAG=VALUE",
                            help="Flag name without dashes, e.g. --set i=half1.mrc --set auto_mask=true (repeatable)")
    p_tool_run.add_argument("--record", action="store_true", help="Run into ./runs and write a .runrecord.json (command, file hashes) next to the logs")
    p_tool_run.add_argument("--dry-run", action="store_true", help="Only print the command")
    p_tool_run.add_argument("--yes", action="store_true", help="Skip the confirmation for definitions not shipped with ScriptOS")
    p_tool_run.set_defaults(func=cmd_tool_run)
    p_tool_help = tool_sub.add_parser("from-help", help="Draft the flags of a program from its --help text (heuristic).")
    p_tool_help.add_argument("program")
    p_tool_help.add_argument("--yes", action="store_true", help="Confirm that the program may be run with --help")
    p_tool_help.set_defaults(func=cmd_tool_from_help)

    args = parser.parse_args()
    try:
        args.func(args)
    except OSError as exc:  # program or environment not installed, unreadable file, ...
        print(f"scriptos: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
