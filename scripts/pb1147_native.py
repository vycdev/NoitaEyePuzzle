"""Owned native finite known-bank consumer; literal witness checking."""
from pb1147_model import *
def compile_native():
    exe=G/'r0_native';src=ROOT/'scripts/pb1147_r0_native.cpp'
    if not exe.exists() or exe.stat().st_mtime<src.stat().st_mtime:subprocess.run(['clang++','-std=c++17','-O3',str(src),'-o',str(exe)],check=True)
    return exe

def native(d,ct,n=83,A=27,seconds=20):
    tick=time.monotonic();exe=compile_native();B=list(bank(d['bank_recipe'],n,A));zs=[[raw(g,b,t,n,d.get('opening',49)) for t,g in enumerate(row)] for b,row in enumerate(ct)];items=[str(n),str(A),str(d['period']),str(d.get('opening',49)),str(d['mode']),str(len(ct)),str(seconds),*map(str,B)]
    for row in zs:items.extend([str(len(row)),*map(str,row)])
    try:p=subprocess.run([str(exe)],input=' '.join(items)+'\n',capture_output=True,text=True,timeout=seconds+2,check=True)
    except subprocess.TimeoutExpired:return dict(status='WALL',seconds=time.monotonic()-tick,complete=False,source='nativewatchdog')
    parts=p.stdout.split();status=parts[0];o=dict(status=status,nodes=int(parts[1]),seconds=time.monotonic()-tick,complete=status!='WALL',source='finiteforwarddials')
    if status=='SAT':
        K=list(map(int,parts[2:]));assert len(K)==d['period'];key=dict(bank=B,dials=K);pt=[];lookup={v:a for a,v in enumerate(B)}
        for b,row in enumerate(ct):
            letters=[]
            for t,g in enumerate(row):
                p=driven_phase(d,b,t,letters);letters.append(lookup[(raw(g,b,t,n,d.get('opening',49))-K[p])%n])
            pt.append(letters)
        assert literal(d,key,pt,n,A)==ct;o.update(key=key,plaintext=pt)
    return o

def death_native(d,ct,call_cap=20,total_cap=24):
    tick=time.monotonic();lo=0;hi=sum(map(len,ct))+1;calls=[];target=sum(map(len,ct));wall=False
    while True:
        remaining=total_cap-(time.monotonic()-tick)
        if remaining<=0:wall=True;break
        o=native(d,prefix(ct,target),seconds=min(call_cap,remaining));calls.append(dict(H=target,status=o['status'],seconds=o['seconds'],nodes=o.get('nodes')))
        if o['status']=='SAT':lo=max(lo,target)
        elif o['status']=='UNSAT':hi=min(hi,target)
        else:wall=True;break
        if hi-lo==1 or lo==sum(map(len,ct)):break
        target=(lo+hi)//2
    exact=hi if hi-lo==1 and hi<=sum(map(len,ct)) else None
    return dict(first_death=exact,lower_SAT=lo,upper_UNSAT=hi if hi<=sum(map(len,ct)) else None,status='EXACT' if exact else 'WALL' if wall else 'SURVIVES',calls=calls,seconds=time.monotonic()-tick)
