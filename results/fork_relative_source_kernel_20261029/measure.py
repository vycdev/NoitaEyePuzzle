"""Independent TB3 physical replay and fork-relative diagnostic records."""
from common import *
from kernel import history
import numpy as np
def measure(q):
    k=q['key'];pt=q['pt'];n=len(k['deck']);A=len(k['read']);pi=k.get('pi',list(range(A)));bank=np.array(k['read']);actions=np.array(k['actions']);deck0=np.array(k['deck'])
    assert n==83 and len(set(bank))==A and k.get('H',0)==0
    assert all(sorted(u)==list(range(n)) for u in actions)
    states=[];replay=[]
    for seq in pt:
        d=deck0.copy();tr=[];s=[]
        for a in seq:
            tr.append(d.copy());p=pi[a];s.append(int(d[bank[p]]));d=d[actions[p]]
        states.append(np.array(tr));replay.append(s)
    assert replay==q['S'],'physical ciphertext replay'
    # Independent label-location scatter decode and forward state witness.
    for seq,saved in zip(pt,q['S']):
        loc=np.argsort(deck0);decode=[];lut={int(bank[pi[a]]):a for a in range(A)}
        for c in saved:
            a=lut[int(loc[c])];decode.append(a);loc=np.argsort(actions[pi[a]])[loc]
        assert decode==seq
    rs=history(pt);preserved=diff=diff_down=diff_up=diff_same=0
    for r in rs:
        i,j,t=r['i'],r['j'],r['t'];d=r['d'];a,b=pt[i][t],pt[j][t]
        assert q['S'][i][d]!=q['S'][j][d] and q['S'][i][:d]==q['S'][j][:d]
        same=states[i][t]==states[j][t];F=int(sum(same));FR=int(sum(same[bank]));ret=int(q['S'][i][t]==q['S'][j][t])
        ri,rj=int(bank[pi[a]]),int(bank[pi[b]])
        assert ret==int(states[i][t][ri]==states[j][t][rj])
        r.update(F=F,F_R=FR,reader_bank_size=A,F_R_fraction=FR/A,return_=ret)
        r['return']=r.pop('return_')
        if t+1<min(len(pt[i]),len(pt[j])):
            Fnext=int(sum(states[i][t+1]==states[j][t+1]));FRnext=int(sum((states[i][t+1]==states[j][t+1])[bank]));r.update(F_next=Fnext,F_R_next=FRnext)
            if a==b:assert Fnext==F;preserved+=1
            else:
                diff+=1;diff_down+=Fnext<F;diff_up+=Fnext>F;diff_same+=Fnext==F
    bins=[sum(r['return'] for r in rs if lo<=r['lag']<=hi) for lo,hi in [(1,4),(5,8),(9,16),(17,32)]];total=sum(bins)
    assert total==q['values']['S2']
    return rs,dict(S2=total,E8=(bins[0]+bins[1])/total if total else None,bins=bins,opportunities=len(rs)),dict(equal_F_preserved=preserved,disagree=diff,disagree_F_down=diff_down,disagree_F_up=diff_up,disagree_F_same=diff_same,characters=sum(map(len,pt)))
