print('760_WATCHDOG_PROBE_ENTERED',flush=True)
import faulthandler;faulthandler.enable();faulthandler.dump_traceback_later(80,repeat=False)
import ctypes,sys,os
# Native own-child rusage sample; never enumerate processes or query unrelated PIDs.
# Oversized byte buffer accommodates all supported rusage structure revisions.
lib=ctypes.CDLL('/usr/lib/libproc.dylib');buf=ctypes.create_string_buffer(4096)
pid=os.getpid()if sys.argv[1]=='self_test'else int(sys.argv[1])
code=lib.proc_pid_rusage(pid,2,ctypes.byref(buf))
if code==0:
 user=ctypes.c_uint64.from_buffer(buf,16).value;system=ctypes.c_uint64.from_buffer(buf,24).value
 print('OWN_CHILD_CPU='+str((user+system)/1e9),flush=True)
else:print('OWN_CHILD_CPU_UNAVAILABLE='+str(code),flush=True)
