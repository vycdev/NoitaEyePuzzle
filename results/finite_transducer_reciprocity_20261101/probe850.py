print('ENTRY850_INTERRUPT_PROBE', flush=True)
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import signal
import time
from schema850 import entry
entry()
signal.signal(signal.SIGTERM, lambda signum, frame: sys.exit(23))
print('READY_OWNED850', flush=True)
time.sleep(60)
raise RuntimeError('probe was not interrupted')
