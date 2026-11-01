print('785_OWN_HELPER_CLEANUP_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,ctypes,os,signal,time,struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common785 import *
# Exact owned-command lookup only, needed because the interrupted initial watch
# has no final wait4 receipt. No CPU/state audit or signal on unrelated processes.
lib=ctypes.CDLL('/usr/lib/libproc.dylib',use_errno=True);c=ctypes.CDLL(None,use_errno=True);pids=(ctypes.c_int*65536)();count=lib.proc_listallpids(pids,ctypes.sizeof(pids));found=[];errors=0
target=b'results/delayed_open_rung_20261031/generate785.py'
for pid in pids[:max(0,count)]:
 if pid<=0 or pid==os.getpid():continue
 path=ctypes.create_string_buffer(4096)
 if lib.proc_pidpath(pid,path,len(path))<=0 or b'python' not in path.value.lower():continue
 mib=(ctypes.c_int*3)(1,49,pid);size=ctypes.c_size_t(262144);buf=ctypes.create_string_buffer(size.value)
 if c.sysctl(mib,3,buf,ctypes.byref(size),None,0)!=0:errors+=1;continue
 raw=buf.raw[:size.value];argc=struct.unpack('i',raw[:4])[0];at=raw.find(b'\0',4)+1
 while at<len(raw) and raw[at]==0:at+=1
 args=[]
 for _ in range(argc):
  end=raw.find(b'\0',at)
  if end<0:break
  args.append(raw[at:end]);at=end+1
 joined=b'\0'.join(args)
 if target not in joined or b'boot754.py' not in joined:continue
 found.append(dict(pid=pid,exact_owned_argv=True,argv_sha=hashlib.sha256(joined).hexdigest(),CPU='UNMEASURED; no external CPU read'))
save('OWN_HELPER_CLEANUP.json',dict(matches=found,list_count_available=count>=0,lookup_errors=errors,signal_attempt='Earlier attempt returned EPERM; no signal delivered. This follow-up is read-only and does not retry or bypass the denial.',CPU_of_other_processes_read=False,unrelated_processes_signalled=False,pgrep_probe='exact-owned signature only; system sysmond lookup was unavailable; no process list returned',checkpoint=clock('own_interrupted_helper_cleanup')))
print('785_OWN_HELPER_CLEANUP_DONE',len(found),flush=True)
