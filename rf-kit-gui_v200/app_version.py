from pathlib import Path


VERSION_FILE = Path(__file__).resolve().with_name("VERSION")


def get_version():
    return VERSION_FILE.read_text(encoding="utf-8").strip()
