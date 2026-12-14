import sys, json
sys.path.insert(0,'C:/Users/Vycto/eyeopus/W730')
from w730lib import *
wires=load_wires(); C0=[r[0] for r in wires]
def find_cycle(act,pred):
    # return a short cycle among act using pred (j needs i first: i in pred[j]) -> edge i->j
    import itertools
    for i in act:
        for j in act:
            if i<j and (pred[j]>>i&1) and (pred[i]>>j&1): return [i,j]
    for i,j,k in itertools.permutations(act,3):
        if (pred[j]>>i&1) and (pred[k]>>j&1) and (pred[i]>>k&1): return [i,j,k]
    return 'longer'
res={}
for s in (1,2,3,16):
    P=[r[s:] for r in wires]; Lmax=max(map(len,P))
    for retain in (True,False):
        reasons={}
        for b in range(1,Lmax+1):
            ap=seg_preds(C0,P,0,b,retain)
            if ap is None: reasons[b]='self/final'; continue
            act,pred=ap
            if acyclic(act,pred): reasons[b]='OK'; continue
            cyc=find_cycle(act,pred)
            reasons[b]=cyc if cyc=='longer' else '-'.join(NAMES[x] for x in cyc)
        # compress
        comp=[]; prev=None
        for b in range(1,Lmax+1):
            if reasons[b]!=prev: comp.append([b,reasons[b]]); prev=reasons[b]
        res[f'c{s} {"retain" if retain else "release"}']=comp
        print(s,retain,comp[:40])
# E1-E3 mutual c0 positions (payload index from c1)
P=[r[1:] for r in wires]
def pos(row,x): return [k for k,v in enumerate(row) if v==x]
mut={}
for i in range(9):
    for j in range(9):
        if i<j:
            a=pos(P[i],C0[j]); b=pos(P[j],C0[i])
            if a and b: mut[f'{NAMES[i]}-{NAMES[j]}']=dict(i_has_cj_at=a,j_has_ci_at=b)
print(mut)
res['mutual_c0_pairs_c1_payload_index']=mut
json.dump(res,open('diag.json','w'),indent=1)
