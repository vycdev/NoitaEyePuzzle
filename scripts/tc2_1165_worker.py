"""Own-child entry point; native exec preserves the supervised PID."""
import os,sys,runpy
from pathlib import Path
engine,ip,op=sys.argv[1:]
if engine=='E1':
    binary=Path(__file__).resolve().parents[1]/'generated/tc2_1165/e1'
    os.execv(str(binary),[str(binary),ip,op])
elif engine=='NULL':
    sys.argv=[str(Path(__file__).with_name('tc2_1165_source.py')),'null',ip,op]
    runpy.run_path(sys.argv[0],run_name='__main__')
else:
    sys.argv=[str(Path(__file__).with_name('tc2_1165_cnf.py')),ip,op]
    runpy.run_path(sys.argv[0],run_name='__main__')
