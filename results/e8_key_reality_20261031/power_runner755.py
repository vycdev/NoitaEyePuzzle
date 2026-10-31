import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import power755 as P
trace=[];original=P.corner_result
def record(mats):
 z=original(mats);trace.append(z);return z
P.corner_result=record
P.power()
P.save('generated/corner_power_trace.json',trace)
P.save('POWER_TRACE.json',{'status':'LATE_DESCRIPTIVE','calls':len(trace),'instrumentation':'delegates to byte-frozen corner_result, records returned object without altering values; first1000 independent cells, next1000 perfect within-key coupling','trace_hash':P.digest(trace)})
