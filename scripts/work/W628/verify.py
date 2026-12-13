"""Read-only W628 verification. From repository root: python3 -B scripts/work/W628/verify.py"""
from audit import *
from recheck import check_frame
from controls import shuffle
from check_curve import check as curve
from joint_check import audit as joint
import tiny_trade

def main():
    start=time.perf_counter()
    x=inputs()
    saved=json.loads((OUT/'allocations.json').read_text())
    checks=json.loads((OUT/'checks.json').read_text())
    for key,xs in cases(x):
        d=saved[key]
        assert audit(xs,d)==checks['proofs'][key]
        g,p=events(xs)
        assert len(d['clique'])==mis(g)
        assert sum(size(v) for v in g.values())==2*d['edges']
        frame,drop=key.split('_')
        mask=511 if drop=='all' else 511^(1<<names.index(drop))
        subset=json.loads((OUT/(frame+'_exact.json')).read_text())['costs'][str(mask)]
        assert len(d['groups'])==subset['lo']
    assert tiny()==checks['tiny']
    assert [plant(i) for i in range(24)]==checks['plants']
    print('Primary cases, tiny checks and plants passed',flush=True)
    controls=json.loads((OUT/'N.json').read_text())
    assert len(controls)==99
    for i,rec in enumerate(controls):
        packet=shuffle(x,i)
        row=[]
        for t in (0,1):
            xs=[s[t:] for s in packet]
            g,p=events(xs)
            assert (g,p)==graph(xs)
            row.extend([max(p)[0],mis(g)])
        assert row==rec
    print('N replay passed',flush=True)
    for frame,t,n in [('body',0,3),('payload',1,4)]:
        check_frame(frame,[s[t:] for s in x])
        curve(frame,t,n)
        joint(frame)
    tiny_trade.main()
    print('All checks passed',time.perf_counter()-start)

if __name__=='__main__':main()
