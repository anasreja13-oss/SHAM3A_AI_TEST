"""Project paths (TEST edition: everything stays in output/)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "output"
LOGS = ROOT / "logs"
STATE_DB = OUTPUT / "test_state.sqlite3"
