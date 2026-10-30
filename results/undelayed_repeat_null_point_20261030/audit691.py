"""Separate inverse-location physical and protected-null checks."""
import collections

def inverse(p):
    assert sorted(p)==list(range(len(p)))
    out=[0]*len(p)
    for i,x in enumerate(p):out[x]=i
    return out

def physical(p):
    k=p['key'];actions=[inverse(x) for x in k['actions']];sinv=inverse(k['S']);A=len(k['read']);guards=selected=0
    for pt,ct in zip(p['pt'],p['S']):
        pos=inverse(k['deck']);queue=[None]*k['d'];last=None;out=[];rev=[]
        for a,c in zip(pt,ct):
            shift=0 if k['kind']=='K0' else sum(x+1 for x in queue if x is not None)
            sites=[2*((i+shift)%(len(pos)//2)) if k['kind']=='RAIL' else k['read'][(i+shift)%A] for i in range(A)]
            for i,site in enumerate(sites):
                if k['guard'] and last is not None and pos[last]==site:sites[i]=k['spare'];guards+=1
            assert len(set(sites))==A
            out.append(pos.index(sites[a]));rev.append(sites.index(pos[c]));selected+=int(k['guard'] and sites[a]==k['spare'])
            old=a if not k['d'] else queue.pop(0);move=sinv if old is None else actions[old];pos=[move[x] for x in pos]
            if k['d']:queue.append(a)
            last=c
        assert out==ct and rev==pt
    assert guards==p['guards'] and selected==p['selected_guards']
    return sum(map(len,p['S']))

def null(p,parent):
    permutation=p['null_receipt']['P'];assert sorted(permutation)==list(range(83))
    S,T=parent['S'],p['S'];assert list(map(len,S))==list(map(len,T))
    for i,(s,t) in enumerate(zip(S,T)):
        assert collections.Counter(s)==collections.Counter(t)
        assert all(a!=b for a,b in zip(t,t[1:]))
        opening=max(next((k for k,(x,y) in enumerate(zip(s,u)) if x!=y),min(len(s),len(u))) for j,u in enumerate(S) if i!=j)
        assert s[:opening+1]==t[:opening+1]
    for h in parent['H']:
        for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
            assert T[i][start:start+h['length']]==[permutation[x] for x in S[i][start:start+h['length']]]
    return sum(map(len,T))
