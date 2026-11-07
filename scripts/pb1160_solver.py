"""Frozen hybrid exact solver with calibration-only legal naming refinement."""
from pb1160_native import *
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

def refine(d,rung,ct,o,crib=None,seconds=8,dials=None):
    # Every candidate is a complete legal decode/re-encryption. This does not
    # rename the public clock ranks without checking the changed clock.
    if o['status']!='SAT':return o
    import numpy as np
    table=np.load(G/'calibration_lm.npy');tick=time.monotonic()
    def score(pt):
        total=0.
        for row in pt:
            a=np.array(row,dtype=np.int64);ix=((a[:-3]*27+a[1:-2])*27+a[2:-1])*27+a[3:];total+=float(table[ix].sum())
        return total
    def matches(pt):return crib is None or all(r[:len(c)]==c for r,c in zip(pt,crib))
    before=score(o['plaintext']);current=before;tries=valid=0;passes=0
    for _ in range(2):
        best=None
        for a in range(27):
            for b in range(a+1,27):
                if a==0 and dials is not None:continue
                if time.monotonic()-tick>seconds:break
                key=copy.deepcopy(o['key']);key['bank'][a],key['bank'][b]=key['bank'][b],key['bank'][a];pt=decode(d,key,ct);tries+=1
                if pt is None or not matches(pt):continue
                assert legal_key(d,rung,key) and literal(d,key,pt)==ct;valid+=1;v=score(pt)
                if v>current+1e-9 and (best is None or v>best[0]):best=(v,key,pt)
            if time.monotonic()-tick>seconds:break
        passes+=1
        if best is None:break
        current,key,pt=best;o['key']=key;o['plaintext']=pt
    verify(d,rung,ct,o);o['naming_refinement']=dict(rule='At most2completepair-swap passes; select highest frozen calibration4gram legal complete decode, ties unchanged; at most8seconds inside total call cap. Crib preserved.',tries=tries,legal_candidates=valid,passes=passes,before=before,after=current,seconds=time.monotonic()-tick)
    return o

def solve(d,rung,ct,tag,seconds=600,crib=None,dials=None,support=False):
    tick=time.monotonic();native_seconds=max(.01,(seconds-10)*.8);o=native(d,rung,ct,tag+'_native',seconds=native_seconds,crib=crib,dials=dials,support=support);attempts=[dict(solver='native reduction',status=o['status'],seconds=o.get('seconds'),call=o.get('call'),nodes=o.get('nodes'),support_nodes=o.get('support_nodes'))]
    if o['status']=='CAPPED':
        remain=seconds-10-(time.monotonic()-tick)
        if remain>2:
            ip=G/f'inputs/{tag}_cp.json';op=G/f'outputs/{tag}_cp.json';write(ip,dict(design=d,bank_rung=rung,ciphertext=ct,crib=crib,dials=dials));c=child([sys.executable,'-B','scripts/pb1160_cp.py',str(ip),str(op),str(max(.01,remain-1))],remain,G/f'outputs/{tag}_cp.log')
            oo=read(op) if op.exists() and c['returncode']==0 else dict(status='CAPPED' if c['outer_capped'] or c['returncode']==71 else 'ERROR',reason='CP child did not return a verdict',call=c)
            attempts.append(dict(solver='CP-SAT completion',status=oo['status'],seconds=oo.get('seconds'),call=c));o=oo
    verify(d,rung,ct,o)
    if o['status']=='SAT':
        if crib is not None:assert all(r[:len(c)]==c for r,c in zip(o['plaintext'],crib))
        if dials is not None:assert o['key']['dials']==dials
        refine(d,rung,ct,o,crib,min(8,max(0,seconds-(time.monotonic()-tick)-1)),dials)
    o['attempts']=attempts;o['total_seconds']=time.monotonic()-tick;o['solver_rule']='Native bank-free support and modular equal-letter GAC first, exact CP-SAT only as completion/fallback; first physical witness plus frozen legal residual naming.';return o
if __name__=='__main__':
    x=read(sys.argv[1]);o=solve(x['design'],x['bank_rung'],x['ciphertext'],x['tag'],seconds=x['seconds'],crib=x.get('crib'),dials=x.get('dials'),support=x.get('support',False));write(sys.argv[2],o)
