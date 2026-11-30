"""Draw the job lineage of a RELION project (via reliontree) as text, SVG, HTML or JSON.

A single-purpose wrapper around reliontree's `tree` subcommand, so ScriptOS can build one clean form from the
flags below (reliontree's own CLI has many subcommands, which a flag scanner would mix into one long form).
Needs: pip install "git+https://github.com/LUKASinScience/reliontree"
"""
import argparse

from reliontree.cli import main as reliontree_main


def main():
    parser = argparse.ArgumentParser(description="RELION job tree via reliontree")
    parser.add_argument("--project_dir", required=True, help="RELION project directory (contains default_pipeline.star)")
    parser.add_argument("--job", default="", help="Only this job's upstream lineage, e.g. Class3D/job012 (empty = whole project)")
    parser.add_argument("--format", choices=["text", "svg", "html", "json"], default="html", help="Output format")
    parser.add_argument("--output_file", default="", help="Where to write the result (empty = print to the log)")
    args = parser.parse_args()

    argv = ["tree", args.project_dir, "--format", args.format]
    if args.job:
        argv += ["--job", args.job]
    if args.output_file:
        argv += ["-o", args.output_file]
    reliontree_main(argv)


if __name__ == "__main__":
    main()
