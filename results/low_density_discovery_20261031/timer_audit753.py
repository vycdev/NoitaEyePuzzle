"""Descriptive self-only counters for the active worker; no other PID queried."""
import ctypes,os,resource,threading,time
from runtime749 import *
def audit():
 result=dict(pid=os.getpid(),python_threads=threading.active_count(),process_clock=time.get_clock_info('process_time').implementation,wall_clock=time.get_clock_info('monotonic').implementation)
 try:
  lib=ctypes.CDLL('/usr/lib/libproc.dylib');buf=ctypes.create_string_buffer(128);size=lib.proc_pidinfo(os.getpid(),4,0,buf,128)
  result['native_threads']=ctypes.c_int32.from_buffer(buf,84).value if size>=96 else None;result['running_threads']=ctypes.c_int32.from_buffer(buf,88).value if size>=96 else None
 except Exception as e:result['native_thread_counter']=repr(e)
 before=(time.monotonic(),time.process_time(),time.thread_time(),resource.getrusage(resource.RUSAGE_SELF))
 value=pycal();after=(time.monotonic(),time.process_time(),time.thread_time(),resource.getrusage(resource.RUSAGE_SELF))
 result.update(wall=after[0]-before[0],process_cpu=after[1]-before[1],main_thread_cpu=after[2]-before[2],rusage_cpu=after[3].ru_utime+after[3].ru_stime-before[3].ru_utime-before[3].ru_stime,value=value,diagnostic_timer='periodic signal, no watchdog thread')
 try:
  import threadpoolctl
  result['native_pools']=[{k:x.get(k) for k in ['internal_api','num_threads','prefix']} for x in threadpoolctl.threadpool_info()]
 except ImportError:result['native_pools']='threadpoolctl unavailable; environment limits remain1'
 save('TIMER_AUDIT.json',result);return result
