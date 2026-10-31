print('774_COUNTER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common774 import *
import ctypes,resource
lib=ctypes.CDLL('/usr/lib/libSystem.B.dylib');lib.proc_pid_rusage.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_void_p];lib.proc_pid_rusage.restype=ctypes.c_int
class Timebase(ctypes.Structure):_fields_=[('numer',ctypes.c_uint32),('denom',ctypes.c_uint32)]
tb=Timebase();assert lib.mach_timebase_info(ctypes.byref(tb))==0

def own_rusage_info():
 b=ctypes.create_string_buffer(1024);assert lib.proc_pid_rusage(os.getpid(),0,ctypes.byref(b))==0
 return ctypes.c_uint64.from_buffer(b,16).value+ctypes.c_uint64.from_buffer(b,24).value
raw0=own_rusage_info();cpu0=time.process_time();usage0=resource.getrusage(resource.RUSAGE_SELF);z=774000000
for i in range(1000000):z=(1664525*z+1013904223)&0xffffffff
usage1=resource.getrusage(resource.RUSAGE_SELF);cpu=time.process_time()-cpu0;raw=own_rusage_info()-raw0;ru=(usage1.ru_utime+usage1.ru_stime)-(usage0.ru_utime+usage0.ru_stime);raw_seconds=raw/1e9;converted=raw_seconds*tb.numer/tb.denom
out=dict(pid=os.getpid(),process_cpu=cpu,rusage_self_cpu=ru,proc_pid_raw_delta=raw,mach_timebase=dict(numer=tb.numer,denom=tb.denom),raw_seconds=raw_seconds,watch765_converted_seconds=converted,raw_relative_error=abs(raw_seconds-cpu)/cpu,converted_relative_error=abs(converted-cpu)/cpu,value=z,own_only=True)
out['watch_startup_conversion_agrees']=out['converted_relative_error']<.05;out['raw_nanoseconds_agrees']=out['raw_relative_error']<.05;save('COUNTER_AUDIT.json',out);print(json.dumps(out),flush=True)
