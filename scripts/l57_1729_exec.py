"""Install the task-local memory allocation guard before exec."""
import os
from pathlib import Path
import resource
import sys

LIMIT = 5 * (1 << 30)
entry, *args = sys.argv[1:]
env = os.environ.copy()
try:
    resource.setrlimit(resource.RLIMIT_AS, (LIMIT, LIMIT))
except (OSError, ValueError):
    library = Path(__file__).resolve().parents[1] / "generated/ladder57_840_1729/tmp/lp1722_memory.dylib"
    if not library.is_file():
        raise
    env["DYLD_INSERT_LIBRARIES"] = str(library)
    env["LP1722_MEMORY_DYLIB"] = str(library)
os.execve(sys.executable, [sys.executable, "-B", str(Path(__file__).with_name("l57_1729_worker.py")),
                          entry, *args], env)
