#!/Users/vycdev/eyeloop/venv/bin/python
import os,sys,fcntl
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'generated/st1081'
fd=os.open(root/'tmp/worker0.lock',os.O_CREAT|os.O_RDWR,0o600)
try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
except BlockingIOError:
 os.close(fd);fd=os.open(root/'tmp/worker1.lock',os.O_CREAT|os.O_RDWR,0o600);fcntl.flock(fd,fcntl.LOCK_EX)
os.set_inheritable(fd,True)
os.execv(str(root/'fixed_native'),[str(root/'fixed_native'),*sys.argv[1:]])
