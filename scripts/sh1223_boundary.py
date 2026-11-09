"""Event-driven pause of our own controller after a complete sealed pilot batch.

No numerical child is signalled and no frozen call is shortened. This helper
waits on the owned receipt directory rather than polling a process inventory.
"""
from sh1223_common import *
import ctypes as C,select,signal
class Info(C.Structure):
 _fields_=[(x,C.c_uint32)for x in ['flags','status','xstatus','pid','ppid','uid','gid','ruid','rgid','svuid','svgid','rfu']]+[('comm',C.c_char*16),('name',C.c_char*32)]+[(x,C.c_uint32)for x in ['nfiles','pgid','jobc','tdev','tpgid']]+[('nice',C.c_int32),('start_sec',C.c_uint64),('start_usec',C.c_uint64)]
def main():
 own=read(R/'OWN_CONTROLLER1223.json');pid=own['owned_controller_pid'];lib=C.CDLL('/usr/lib/libproc.dylib');lib.proc_pidinfo.argtypes=[C.c_int,C.c_int,C.c_uint64,C.c_void_p,C.c_int];fd=os.open(R,os.O_RDONLY);kq=select.kqueue();change=select.kevent(fd,filter=select.KQ_FILTER_VNODE,flags=select.KQ_EV_ADD|select.KQ_EV_CLEAR,fflags=select.KQ_NOTE_WRITE|select.KQ_NOTE_RENAME);target=R/'PILOT1223_1.json'
 try:
  while not target.exists():
   assert dt.datetime.now(dt.timezone.utc)<DEADLINE-dt.timedelta(minutes=25),'BOUNDARY_TIME_LIMIT';kq.control([change],1,30)
  # Every wave child must have been reaped before pilot grading/receipt.
  rows=[json.loads(s)for s in(G/'logs/runtime_CHILDREN1223.jsonl').read_text().splitlines()];live=collections.Counter()
  for e in rows:live[e['pid']]+=1 if e['action']=='launch'else-1
  assert all(v==0 for v in live.values()),'NUMERICAL_CHILD_STILL_ACTIVE'
  info=Info();assert lib.proc_pidinfo(pid,3,0,C.byref(info),C.sizeof(info))==C.sizeof(info);assert info.start_sec==own['controller_start_sec']and info.start_usec==own['controller_start_usec'],'OWN_PID_REUSED'
  os.kill(pid,signal.SIGSTOP);dump('CONTROLLER_BOUNDARY1223',dict(utc=utc(),controller_pid=pid,status='OWN_CONTROLLER_PAUSED_AFTER_COMPLETE_PILOTS',all_numerical_children_reaped=True,method='kqueue notification on owned PILOT1223_1 receipt; own parent identity from logged owned solver child. No ps/top/global inventory or other-process access.',reason='Repair overstrict gate scheduling before any fresh gate input; no model, solver cap, pilot result or success-rule change.'))
  print('OWN_CONTROLLER_AT_SAFE_BOUNDARY',pid,flush=True)
 finally:kq.close();os.close(fd)
if __name__=='__main__':main()
