"""Interrupt a running native SAT batch at the process CPU limit."""

import hashlib
import runpy
import signal
import sys
from time import process_time


def arm(ceiling):
    signal.signal(signal.SIGPROF, signal.SIG_DFL)
    signal.setitimer(signal.ITIMER_PROF, max(.01, ceiling - process_time()))


if __name__ == "__main__":
    if sys.argv[1] == "probe":
        arm(float(sys.argv[2]))
        # Deliberate native work ensures there is no Python guard in this control.
        hashlib.pbkdf2_hmac("sha256", b"timer probe", b"step 1906", 100_000_000)
        raise RuntimeError("The CPU timer did not interrupt the native call")
    _, entry, packet, menu, output, deadline, ceiling = sys.argv
    arm(float(ceiling) - 2)
    sys.argv = [entry, packet, menu, output, deadline, str(float(ceiling) - 1)]
    runpy.run_path(entry, run_name="__main__")
