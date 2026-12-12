#!/usr/bin/env bash
set -euo pipefail

REPOSITORY_URL="https://github.com/n6mud/rf2ks.git"
CHECKOUT="/home/pi/rf2ks"
APP_SOURCE="$CHECKOUT/rf-kit-gui_v200"
STATIC_DIR="/home/pi/rf-kit-statics"
PATH_CONFIG="$STATIC_DIR/gui_path.json"
LOCK_FILE="/home/pi/.rf2ks-install.lock"

exec 9>"$LOCK_FILE"
flock 9

if [[ ! -d "$CHECKOUT/.git" ]]; then
    git clone "$REPOSITORY_URL" "$CHECKOUT"
else
    git -C "$CHECKOUT" pull --ff-only
fi

if [[ ! -f "$APP_SOURCE/main.py" || ! -f "$APP_SOURCE/VERSION" ]]; then
    echo "The checkout does not contain the RF2KS GUI application." >&2
    exit 1
fi

python3 - "$APP_SOURCE" <<'PY'
import pathlib
import py_compile
import sys

root = pathlib.Path(sys.argv[1])
for path in root.rglob("*.py"):
    if "__pycache__" not in path.parts:
        py_compile.compile(str(path), doraise=True)
print("Python files compiled successfully.")
PY

mkdir -p "$STATIC_DIR"
python3 - "$PATH_CONFIG" "$APP_SOURCE" <<'PY'
import json
import os
import pathlib
import sys
import tempfile

config_path = pathlib.Path(sys.argv[1])
new_start = str(pathlib.Path(sys.argv[2]).resolve())
if config_path.exists():
    config = json.loads(config_path.read_text())
else:
    config = {}

previous_start = config.get("start")
config["start"] = new_start
if previous_start and pathlib.Path(previous_start).resolve() != pathlib.Path(new_start):
    config["fallback"] = previous_start

fd, temporary = tempfile.mkstemp(prefix="gui_path.", suffix=".tmp",
                                 dir=str(config_path.parent))
try:
    with os.fdopen(fd, "w") as stream:
        json.dump(config, stream)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, str(config_path))
except Exception:
    try:
        os.unlink(temporary)
    except OSError:
        pass
    raise

print("Launcher path set to {}".format(new_start))
print("GUI version {}".format((pathlib.Path(new_start) / "VERSION").read_text().strip()))
PY

echo "Installation complete. Restart the GUI or reboot the Pi to load it."
