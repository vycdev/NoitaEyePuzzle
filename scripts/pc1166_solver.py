"""Chronological exact puzzle search with CP-SAT completion and legal naming."""
from pc1166_native import *
def decode(d,key,ct):
    inv={x:a for a,x in enumerate(key['bank'])};pt=[]
    for b,row in enumerate(ct):
        aa=[]
        for t,g in enumerate(row):
            p=driven_phase(d,b,t,aa);x=(raw(g,b,t)-key['dials'][p])%83
            if x not in inv:return None
            aa.append(inv[x])
        pt.append(aa)
    return pt

def matches(pt,crib):return crib is None or all(a<0 or a==v for row,cr in zip(pt,crib) for v,a in zip(row,cr))
def refine(d,ct,o,crib,seconds,dials=None):
    if o['status']!='SAT' or seconds<=0:return
    import numpy as np
    table=np.load(G/'calibration_lm.npy');tick=time.monotonic()
    def score(pt):
        total=0.
        for row in pt:
            a=np.array(row,dtype=np.int64);ix=((a[:-3]*27+a[1:-2])*27+a[2:-1])*27+a[3:];total+=float(table[ix].sum())
        return total
    before=current=score(o['plaintext']);tries=valid=0
    for _ in range(2):
        best=None
        for a in range(27):
            for b in range(a+1,27):
                if time.monotonic()-tick>seconds:break
                if a==0 and dials is not None:continue
                key=copy.deepcopy(o['key']);key['bank'][a],key['bank'][b]=key['bank'][b],key['bank'][a];pt=decode(d,key,ct);tries+=1
                if pt is None or not matches(pt,crib):continue
                assert legal_key(d,'R2',key) and literal(d,key,pt)==ct;valid+=1;v=score(pt)
                if v>current+1e-9 and (best is None or v>best[0]):best=(v,key,pt)
            if time.monotonic()-tick>seconds:break
        if best is None:break
        current,key,pt=best;o['key']=key;o['plaintext']=pt
    o['naming_refinement']=dict(tries=tries,legal_candidates=valid,before=before,after=current,seconds=time.monotonic()-tick)

def solve(d,ct,tag,seconds=600,crib=None,dials=None,support=False):
    tick=time.monotonic();native_seconds=max(.01,(seconds-10)*.9)
    o=native(d,'R2',ct,tag+'_chron',seconds=native_seconds,crib=crib,dials=dials,support=support)
    attempts=[dict(solver='PCHRON chronological matching',status=o['status'],seconds=o.get('seconds'),nodes=o.get('nodes'),call=o.get('call'))]
    if o['status']=='CAPPED':
        remain=seconds-10-(time.monotonic()-tick)
        if remain>2:
            ip=G/f'inputs/{tag}_cp.json';op=G/f'outputs/{tag}_cp.json';write(ip,dict(design=d,bank_rung='R2',ciphertext=ct,crib=crib,dials=dials));c=child([sys.executable,'-B','scripts/pc1166_cp.py',str(ip),str(op),str(max(.01,remain-1))],remain,G/f'outputs/{tag}_cp.log')
            o=read(op) if op.exists() and c['returncode']==0 else dict(status='CAPPED' if c['outer_capped'] or c['returncode']==71 else 'ERROR',reason='CP child did not return',call=c)
            attempts.append(dict(solver='CP-SAT completion',status=o['status'],seconds=o.get('seconds'),call=c))
    verify(d,'R2',ct,o)
    if o['status']=='SAT':
        assert matches(o['plaintext'],crib)
        if dials is not None:assert o['key']['dials']==dials
        refine(d,ct,o,crib,min(8,max(0,seconds-(time.monotonic()-tick)-1)),dials);verify(d,'R2',ct,o)
    o['attempts']=attempts;o['total_seconds']=time.monotonic()-tick;return o
if __name__=='__main__':
    x=read(sys.argv[1]);o=solve(x['design'],x['ciphertext'],x['tag'],x['seconds'],x.get('crib'),x.get('dials'),x.get('support',False));write(sys.argv[2],o)
