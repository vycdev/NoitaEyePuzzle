print('765_PROBE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,time,json,ctypes,os
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from runtime749 import calibration,save
x=[calibration() for _ in range(20)];lib=ctypes.CDLL('/usr/lib/libproc.dylib');b=ctypes.create_string_buffer(512);rc=lib.proc_pid_rusage(os.getpid(),0,b);u=ctypes.c_uint64.from_buffer(b,16).value;s=ctypes.c_uint64.from_buffer(b,24).value
row=dict(own_cpu=time.process_time(),rc=rc,native_raw_user=u,native_raw_sys=s,calibrations=x);save('NATIVE_CPU_PROBE.json',row);print({k:v for k,v in row.items() if k!='calibrations'},flush=True)
