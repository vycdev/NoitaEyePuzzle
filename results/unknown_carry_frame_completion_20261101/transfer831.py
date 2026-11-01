"""Separate global A forward / B recursive carry algorithms; shared828 local API."""
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'restricted_frame_completion_20261101'))
import model828,oracle828

def canonical(x):return (json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
def digest(x):return hashlib.sha256(x).hexdigest()

class Local:
    def __init__(self,engine):
        self.engine=engine;self.cache={};self.calls=0;self.requests=0;self.hits=0;self.immediate=0
    def get(self,n,start,crop,p,q):
        self.requests+=1
        # Endpoint/crop conflicts have immediate literal zero certificates.
        if len(set(crop))!=len(crop) or (start+len(crop)==n and crop and crop[-1]!=q):
            self.immediate+=1;return (0,None,None)
        if not crop:
            start=0; key=(n,0,(),0,(q-p)%n)
        else:key=(n,start,tuple(crop),p,q)
        if key in self.cache:self.hits+=1
        else:
            nn,ss,cc,pp,qq=key
            inp=dict(n=nn,start=ss,crop=list(cc),enter=pp,anchor=qq,names=list(range(nn)))
            r=(model828 if self.engine=='A' else oracle828).solve(inp)
            self.calls+=1;self.cache[key]=(int(r['count']),r['minimum'],r['minimum_rank'],r)
        count,perm,rank,_=self.cache[key]
        return count,perm,None if rank is None else int(rank)
    def receipt(self):
        return dict(calls=self.calls,requests=self.requests,hits=self.hits,immediate=self.immediate,
            cache=[dict(key=[k[0],k[1],list(k[2]),k[3],k[4]],result=v[3])
                   for k,v in sorted(self.cache.items())])

def invalid(q):
    n,f,s,crop=q['n'],q['f'],q['start'],q['crop']
    return not (n>=3 and f>=1 and 0<=s<=f*n and s+len(crop)<=f*n and
        sorted(q['names'])==list(range(n)) and all(x in q['names'] for x in crop) and
        all(x is None or (isinstance(x,int) and 0<=x<n) for x in (q['initial'],q['final'])))

def matrices(q,local,bug=None):
    n,f=q['n'],q['f'];inv={v:i for i,v in enumerate(q['names'])}
    mats=[]
    for j in range(f):
        lo=max(q['start'],j*n);hi=min(q['start']+len(q['crop']),(j+1)*n)
        crop=[inv[x] for x in q['crop'][lo-q['start']:hi-q['start']]] if hi>lo else []
        start=lo-j*n if crop else 0
        mat=[]
        for p in range(n):
            row=[]
            for end in range(n):
                v=local.get(n,start,crop,p,end)
                if bug=='unused' and len(crop)==n and crop[-1]==end:
                    rel=[(x-p)%n for x in crop]
                    if rel[0] and sorted(rel)==list(range(n)):
                        from math import factorial
                        r=sum(sum(y<x for y in rel[i+1:])*factorial(n-i-1) for i,x in enumerate(rel))-factorial(n-1)
                        if r==16:v=(1,rel,r)
                row.append(v)
            mat.append(row)
        if bug=='carry' and j:mat=mat[1:]+mat[:1]
        mats.append(mat)
    return mats

def initial_allowed(q,p):return q['initial'] is None or q['initial']==p
def final_allowed(q,p):return q['final'] is None or q['final']==p

def make_witness(q,path,ranks,perms):
    n=q['n'];wire=[]
    for j,perm in enumerate(perms):wire += [q['names'][(path[j]+x)%n] for x in perm]
    return dict(initial=path[0],path=path,ranks=[str(r) for r in ranks],wire=wire)

def solve_a(q,local,bug=None):
    if invalid(q):return dict(count='0',status='ZERO',witness=None,zero={'invalid':True})
    mats=matrices(q,local,bug);n=q['n'];f=q['f']
    v=[int(initial_allowed(q,p))*(2 if bug=='double_initial' else 1) for p in range(n)]
    front=[[p for p,x in enumerate(v) if x]]
    for mat in mats:
        v=[sum(v[p]*mat[p][end][0] for p in range(n)) for end in range(n)]
        front.append([p for p,x in enumerate(v) if x])
    count=sum(v[p] for p in range(n) if final_allowed(q,p))
    if bug=='marginals':count=16
    suffix=[[False]*n for _ in range(f+1)]
    suffix[f]=[final_allowed(q,p) for p in range(n)]
    for j in range(f-1,-1,-1):
        suffix[j]=[any(mats[j][p][end][0] and suffix[j+1][end] for end in range(n)) for p in range(n)]
    witness=None
    if count:
        p=min(p for p in range(n) if initial_allowed(q,p) and suffix[0][p]);path=[p];ranks=[];perms=[]
        for j in range(f):
            r,end,perm=min((mats[j][p][end][2],end,mats[j][p][end][1]) for end in range(n)
                if mats[j][p][end][0] and suffix[j+1][end])
            ranks.append(r);perms.append(perm);p=end;path.append(p)
        witness=make_witness(q,path,ranks,perms)
    return dict(count=str(count),status='SUPPORTED' if count else 'ZERO',witness=witness,
                zero=None if count else {'reachable':front,'allowed_final':[p for p in range(n) if final_allowed(q,p)]})

def solve_b(q,local):
    if invalid(q):return dict(count='0',status='ZERO',witness=None,zero={'invalid':True})
    from functools import lru_cache
    mats=matrices(q,local);n=q['n'];f=q['f']
    @lru_cache(None)
    def suffix(j,p):
        if j==f:return int(final_allowed(q,p))
        return sum(edge[0]*suffix(j+1,end) for end,edge in enumerate(mats[j][p]))
    total=sum(suffix(0,p) for p in range(n) if initial_allowed(q,p))
    witness=None
    if total:
        p=next(p for p in range(n) if initial_allowed(q,p) and suffix(0,p));path=[p];perms=[];ranks=[]
        for j in range(f):
            options=[]
            for end,(c,perm,r) in enumerate(mats[j][p]):
                if c and suffix(j+1,end):options.append((r,end,perm))
            r,p,perm=sorted(options)[0];path.append(p);perms.append(perm);ranks.append(r)
        witness=make_witness(q,path,ranks,perms)
    front=[sorted(p for p in range(n) if initial_allowed(q,p))]
    for mat in mats:front.append(sorted({end for p in front[-1] for end,edge in enumerate(mat[p]) if edge[0]}))
    return dict(count=str(total),status='SUPPORTED' if total else 'ZERO',witness=witness,
                zero=None if total else {'reachable':front,'allowed_final':[p for p in range(n) if final_allowed(q,p)]})

def solve(q,local,bug=None):return solve_a(q,local,bug) if local.engine=='A' else solve_b(q,local)
