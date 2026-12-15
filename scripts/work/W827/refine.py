"""Follow-up 3. Use a second method only on gaps in the prefix cover.
The two solvers share no partitioning procedure. The last-partner test
without a size limit suffices if even separate prefix reads total <=37.
"""
from common827 import load,save,W
from longplans import menu
from last import test as simultaneous
from six import test as bounded
from hashlib import sha256

def decision(law,w,seconds):
    if sum(map(len,w))<=37:
        return simultaneous(*law,w,5,seconds=seconds)
    return bounded(*law,w,5,seconds=seconds)

def process():
    raw=[r[1:48] for r in W.eyes()[0]]
    plans=menu(raw,47)
    prior=load('longmin')
    assert sha256(b''.join(plans)).hexdigest()==prior['sha']
    out={}
    budget=1760
    for idx,rows in sorted(prior['pending'].items(),key=lambda x:int(x[0])):
        plan=list(plans[int(idx)])
        if sum(plan)>37:break
        record=out[idx]=dict(plan=plan,code=-1,checks=[])
        # Start with open decisions. Check every other setting if no
        # witness is found, even for an unresolved tie.
        for i,m,f,old,*_ in sorted(rows,key=lambda row:row[3]):
            assert i==int(idx)
            if budget<=1:return
            body=[w[f-1:k] for w,k in zip(raw,plan)]
            z=decision(W.deals()[m],body,budget-0.5)
            if old==0:assert z['code']!=1
            budget-=z['cpu']
            record['checks'].append(dict(m=m,f=f,**z))
            print(idx,m,f,old,z['code'],z['splits'],round(budget,1),flush=True)
            if z['code']==1:
                record['code']=1
                break
        if all(z['code']==0 for z in record['checks']) and len(record['checks'])==12:
            record['code']=0
        save('refine',out)
        if record['code']==0:break
if __name__=='__main__':process()
