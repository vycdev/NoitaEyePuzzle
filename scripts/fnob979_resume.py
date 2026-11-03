"""Resume only saved missing calls, one locked numerical process, no retuning."""
from fnob979_common import *
import fcntl
lock=(G/'worker.lock').open('w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
write(G/'worker_identity.json',dict(pid=os.getpid(),command='fnob979_resume.py 131072',started=datetime.datetime.now(datetime.timezone.utc).isoformat(),priority="Inherited orchestrator background priority; own-process nice syscall unavailable",numerical_workers=1))
from fnob979_pilot import run
run(int(sys.argv[1]))
