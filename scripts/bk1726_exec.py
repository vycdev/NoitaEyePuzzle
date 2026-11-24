"""Install the unchanged 1722 five-GiB guard before executing puzzle workers."""

import os
from pathlib import Path
import sys

guard = Path(__file__).resolve().parents[1] / "generated/bracket43_1726/tmp/lp1722_memory.dylib"
assert guard.is_file()
env = os.environ | {"DYLD_INSERT_LIBRARIES": str(guard), "LP1722_MEMORY_DYLIB": str(guard)}
worker = Path(__file__).with_name("bk1726_worker.py")
os.execve(sys.executable, [sys.executable, "-B", str(worker), *sys.argv[1:]], env)
