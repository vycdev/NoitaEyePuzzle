"""Conditional closeout stages after the exposed pilot has checkpointed."""
from em1173_common import *
for script,args in [('em1173_ladder.py',['freeze']),('em1173_ladder.py',['run']),('em1173_gate.py',[]),('em1173_fallback.py',[]),('em1173_eye.py',[]),('em1173_close.py',[])]:
 subprocess.run([PY,str(ROOT/'scripts'/script),*args],check=True)
