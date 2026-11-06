"""Owned affine consumer and independent physical position replay."""
from rj1130_models import *
def rows_text(rows):return str(len(rows))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in rows)+'\n'
def acts_text(kind,k,n=83,A=27):return '\n'.join(' '.join(map(str,r))for r in actions(kind,k,n,A))+'\n'
def call(mode,text,label,cap=30):
    ip=G/f'inputs/{label}.txt';op=G/f'outputs/{label}.json';ep=G/f'outputs/{label}.stderr';ip.write_text(text);start=time.monotonic()
    try:
        with op.open('w')as out,ep.open('w')as err:subprocess.run([str(G/'affine'),mode],input=text,text=True,stdout=out,stderr=err,timeout=cap+5,check=True)
        obj=read(op)
    except subprocess.TimeoutExpired:obj=dict(status='CAPPED',reason='own_child_watchdog');write(op,obj)
    rec=dict(mode=mode,label=label,seconds=time.monotonic()-start,cap=cap,input=pin(ip),output=pin(op),stderr=pin(ep));write(G/f'outputs/{label}.call.json',rec)
    return obj,rec

def census(kind,ct,label,n=83,A=27,cap=30):
    text=f'{n} {A}\n4\n'+''.join(acts_text(kind,k,n,A)for k in range(4))+rows_text(ct)+str(cap)+'\n'
    return call('census',text,label,cap)

def build():
    subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/rj1130_affine.cpp'),'-o',str(G/'affine')],check=True)
    subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/rt1065_native.cpp'),'-o',str(G/'independent.dylib')],check=True)

# Definitions have no mutable historical module initialization.
defs(ROOT/'scripts/m93_1126_controls.py',{'literal','literal_encode'},globals())
