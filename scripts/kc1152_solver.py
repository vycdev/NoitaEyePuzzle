"""Exact partial-naming puzzle search. Caps always return UNKNOWN, never empty."""
from kc1152_models import *
sys.setrecursionlimit(6000)
class Wall(Exception): pass
def solve(ct, words, model='A4', rule='BLOCK10', n=83,a=27,cap=30, enumerate_all=False, mutant=False, crib=None):
    start=time.monotonic();deadline=start+cap;nodes=0;keys=[];rs=banks(n,a)
    assigned=[-1]*n;used=[False]*n;plain=[[] for _ in ct]
    crib=crib or [[] for _ in ct]
    def visit(b,t,S,acts,w):
        nonlocal nodes
        nodes+=1
        if nodes%128==1 and time.monotonic()>deadline:raise Wall()
        if b==len(ct):
            # Complete only unused naming destinations, under the same subgroup.
            remaining=collections.defaultdict(list)
            for p in range(n):
                if not used[p]:remaining[color(rule,p,n)].append(p)
            unknown=[y for y in range(n) if assigned[y]<0]
            groups=collections.defaultdict(list)
            for y in unknown:groups[color(rule,y,n)].append(y)
            choices=[list(itertools.permutations(remaining[c])) if enumerate_all else [tuple(remaining[c])] for c in groups]
            for combo in itertools.product(*choices):
                q=assigned[:]
                for ys,ps in zip(groups.values(),combo):
                    for y,p in zip(ys,ps):q[y]=p
                assert sorted(q)==list(range(n))
                pt=[x[:] for x in plain]
                if not mutant:assert encode(pt,acts,q,n,a)==ct
                keys.append(dict(word=list(w),q=q,plaintext=pt))
                if not enumerate_all:return True
            return False
        if t==len(ct[b]):return visit(b+1,0,list(range(n)),acts,w)
        y=ct[b][t]
        choices=range(a) if t>=len(crib[b]) else [crib[b][t]]
        for x in choices:
            p=S[rs[x]]
            new=assigned[y]<0
            if new:
                if used[p] or color(rule,y,n)!=color(rule,p,n):continue
                assigned[y]=p;used[p]=True
            elif assigned[y]!=p and not mutant:continue
            plain[b].append(x)
            T=[S[z] for z in acts[x]]
            found=visit(b,t+1,T,acts,w)
            plain[b].pop()
            if new:assigned[y]=-1;used[p]=False
            if found:return True
        return False
    status='UNSAT'
    try:
        for w in words:
            assert assigned==[-1]*n and not any(used)
            acts=actions(model,tuple(w),n,a)
            if visit(0,0,list(range(n)),acts,w):status='SAT';break
        else:
            if keys:status='SAT_EXHAUSTIVE'
    except Wall:status='UNKNOWN'
    return dict(status=status,nodes=nodes,seconds=time.monotonic()-start,keys=keys)
def first_death(raw,route,cap=.03):
    # Ascending prefixes: a settled UNSAT after settled SAT certifies first death.
    last=0
    for t in range(1,min(len(raw),49)+1):
        row=solve([raw[:t]],route['words'],route['model'],route['naming'],cap=cap)
        if row['status']=='UNSAT':return t,'EXACT'
        if row['status']=='UNKNOWN':return None,'UNKNOWN'
        last=t
    return None,'SURVIVED49' if last==49 else 'UNKNOWN'
