"""Public local-equation input model and sound, incomplete domain reducer."""
from common736 import *
import numpy as np
def build(q):
    N=q.get('N',83);A=q.get('A',41);S=q['S'];gap=q.get('gap',12)
    acts=q.get('actions')
    if acts is None:acts=next(x['actions'] for x in read(G/'geometry.json') if x['id']==q['cell'])[:A]
    tokens=[2*a+b for a in range(A) for b in ((0,) if a<3 else (0,1))]
    U=np.array([acts[k//2][k%2] for k in tokens],dtype=np.int16)
    inv=np.argsort(U,axis=1).astype(np.int16);lookup={k:i for i,k in enumerate(tokens)}
    edges={};paths=[];siblings={};parent=[]
    for body in S:
        p=-1;path=[]
        for face in body:
            k=(p,face)
            if k not in edges:
                n=len(edges);edges[k]=n;parent.append(p);siblings.setdefault(p,[]).append(n)
            p=edges[k];path.append(p)
        paths.append(path)
    pairs=[]
    for s,path in zip(S,paths):
        for i in range(len(s)):
            for j in range(i+1,min(len(s),i+gap+1)):
                pairs.append((tuple(path[i:j+1]),s[i]==s[j]))
    dom=[set(tokens) for _ in edges]
    if 'pins' in q:
        for path,pt in zip(paths,q['pins']['pt']):
            for n,a in zip(path,pt):
                k=2*a+(q['pins']['bits'][a] if a>=3 else 0)
                dom[n].intersection_update([k])
    return {'N':N,'A':A,'S':S,'tokens':tokens,'U':U,'inverse':inv,'lookup':lookup,'paths':paths,'siblings':list(siblings.values()),'pairs':pairs,'dom':dom}
def reduce_domains(m,deadline,passes=5):
    """Each operation forgets constraints; it can remove only unsupported tokens."""
    N=m['N'];dom=m['dom'];inv=m['inverse'];U=m['U'];ix=m['lookup'];removed=0;events=[]
    def narrow(n,support,why):
        nonlocal removed
        old=len(dom[n]);dom[n].intersection_update(support);removed+=old-len(dom[n])
        if old!=len(dom[n]) and len(events)<32:events.append({'node':n,'before':old,'after':len(dom[n]),'reason':why})
        return bool(dom[n])
    if any(not d for d in dom):return {'unsat':True,'removed':removed,'events':events,'reason':'inconsistent supplied tree witness'}
    # Valid at every odd toy N as well: its exceptional site is N-1.
    for path,equal in m['pairs']:
        if equal and len(path)==2:return {'unsat':True,'removed':0,'events':[],'reason':'adjacent equal'}
        if equal and len(path)==4 and not narrow(path[0],{0},'gap3 earlier index 0'):
            return {'unsat':True,'removed':removed,'events':events,'reason':'gap3 domain empty'}
    for run in range(passes):
        before=removed
        for path,equal in m['pairs']:
            if time.monotonic()>deadline:raise TimeoutError('domain reducer cap')
            if not equal:continue
            rows=[[ix[k] for k in sorted(dom[n])] for n in path]
            F=[]
            initial=np.zeros(N,dtype=bool)
            for k in dom[path[0]]:initial[inv[ix[k],2*(k//2)]]=True
            F.append(initial)
            for rr in rows[1:-1]:
                nxt=np.zeros(N,dtype=bool);nxt[inv[rr][:,F[-1]].ravel()]=True;F.append(nxt)
            B=[None]*len(F);B[-1]=np.zeros(N,dtype=bool)
            B[-1][[2*(k//2) for k in dom[path[-1]]]]=True
            for j in range(len(F)-2,-1,-1):
                prev=np.zeros(N,dtype=bool);prev[U[rows[j+1]][:,B[j+1]].ravel()]=True;B[j]=prev
            supports=[]
            supports.append({k for k in dom[path[0]] if B[0][inv[ix[k],2*(k//2)]]})
            for j,n in enumerate(path[1:-1],1):
                supports.append({k for k in dom[n] if np.any(B[j][inv[ix[k],F[j-1]]])})
            supports.append({k for k in dom[path[-1]] if F[-1][2*(k//2)]})
            for n,sup in zip(path,supports):
                if not narrow(n,sup,'equal-pair chain support'):
                    return {'unsat':True,'removed':removed,'events':events,'reason':'equal-pair chain domain empty','passes':run+1}
        for sib in m['siblings']:
            forced=[next(iter(dom[n]))//2 for n in sib if len({k//2 for k in dom[n]})==1]
            if len(set(forced))!=len(forced):return {'unsat':True,'removed':removed,'events':events,'reason':'sibling singleton collision'}
            for n in sib:
                if len({k//2 for k in dom[n]})>1:
                    if not narrow(n,{k for k in dom[n] if k//2 not in forced},'distinct sibling singleton'):
                        return {'unsat':True,'removed':removed,'events':events,'reason':'sibling domain empty'}
        if removed==before:break
    return {'unsat':False,'removed':removed,'events':events,'passes':run+1}
