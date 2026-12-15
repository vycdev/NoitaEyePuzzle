"""Comparison compatibility for a reduced, independently verified requirement."""
from common827 import load,save,packets
from horizons import test
from last import test as simultaneous
from longplans import menu
from hashlib import sha256
import sys

def runone(idx):
    proof=load('refine')[idx]
    assert proof['code']==0 or (idx=='22241' and load('tie')['code']==0)
    plan=proof['plan']
    assert sum(plan)==37
    report=load('longmin')
    plans=menu([w[1:48] for w in next(packets())[2]],47)
    assert sha256(b''.join(plans)).hexdigest()==report['sha']
    assert list(plans[int(idx)])==plan
    result=dict(plan=plan,packets={})
    left=600
    for name,laws,wires in packets():
        if name=='eye':break # already decided, see refine.json
        rows=result['packets'][name]=[]
        order=[(0,1),(3,3),(2,3),(2,1),(3,1),(0,3),(4,3),(4,1),(5,1),(5,3),(1,3),(1,1)]
        for m,f in order:
            w=[row[f:x+1] for x,row in zip(plan,wires)]
            if left<1:break
            a=test(*laws[m],w,5,seconds=left-0.5)
            left-=a['cpu']
            row=dict(m=m,f=f,domains=a)
            rows.append(row)
            if a['code']==1:
                assert a['bank']<=37
                break
        # If no positive, fill domain gaps with a different traversal.
        if len(rows)==12 and not any(z['domains']['code']==1 for z in rows):
            for row in rows:
                if row['domains']['code']==0:continue
                if left<1:break
                m,f=row['m'],row['f']
                w=[r[f:x+1] for x,r in zip(plan,wires)]
                b=simultaneous(*laws[m],w,5,seconds=left-0.5)
                left-=b['cpu']
                row['repair']=b
                if b['code']==1:break
        print(name,len(rows),round(left,3),[(z['m'],z['f'],z['domains']['code'],
            z.get('repair',{}).get('code')) for z in rows if z['domains']['code']
            or z.get('repair',{}).get('code')],flush=True)
        save('longcheck_'+idx,result)
if __name__=='__main__':runone(sys.argv[1] if len(sys.argv)>1 else '22249')
