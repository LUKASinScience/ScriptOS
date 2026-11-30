#!/bin/bash
# Builds a standalone ScriptOS.app (or .exe on Windows) — no Python/venv needed to run it.
# The macOS bundle is described in packaging/ScriptOS.spec (identifier, version from pyproject.toml, minimum macOS).
set -e
cd "$(dirname "$0")"
.venv/bin/pyinstaller --noconfirm packaging/ScriptOS.spec
echo "Built: dist/ScriptOS.app"
