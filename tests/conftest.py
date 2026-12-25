import os
import tempfile
from pathlib import Path

# Isolate SQLite before db_schema is imported by tests.
_TEST_DB = Path(tempfile.mkdtemp(prefix="99cases-test-")) / "legal.sqlite"
os.environ["LEGAL_SQLITE_PATH"] = str(_TEST_DB)
