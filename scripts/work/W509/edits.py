"""One Levenshtein edit per phrase. No key search."""
from windows import *
from functools import lru_cache

ALPH=W012.ALPHABET+'_'
def neighborhood(s):
    out={s}
    for i in range(len(s)+1):
        for c in ALPH:
            out.add(s[:i]+c+s[i:])
            if i<len(s): out.add(s[:i]+c+s[i+1:])
        if i<len(s): out.add(s[:i]+s[i+1:])
    # Independent edit characterization by deleting the first discrepancy
    for v in out:
        if len(v)==len(s): assert sum(i!=j for i,j in zip(s,v))<=1
        else:
            u,w=sorted((s,v),key=len)
            assert any(u==w[:i]+w[i+1:] for i in range(len(w)))
    assert len(out)==1+(len(s)+1)*len(ALPH)-len(s)+len(s)*(len(ALPH)-1)+1+sum(i!=j for i,j in zip(s,s[1:]))
    return sorted(out)

class Index:
    def __init__(self,s):
        self.by=defaultdict(list)
        self.mask=defaultdict(int)
        self.menu=neighborhood(s)
        for i,v in enumerate(self.menu):
            k=partition(tags(v,'',False))
            # independent equality certificate from consecutive occurrences two apart
            assert matrix(k)=={(i,j) for i in range(len(v)) for j in range(i+1,len(v))
                              if v[i]==v[j] and v[i:j].count(v[i])%2==0}
            self.by[k].append(v)
            for j,c in enumerate(v): self.mask[k,j,c]|=1<<i

    def options(self,b):
        for n in sorted(set(map(len,self.menu))):
            for x,g in starts(b,n,False):
                k=partition(g)
                if self.by.get(k): yield x,g,k

    @lru_cache(maxsize=4096)
    def grouped(self,k,positions):
        d=defaultdict(list)
        for v in self.by[k]:
            d[''.join(v[i] for i in positions)].append(v)
        return d

    def lookup(self,k,positions,s):
        m=-1
        for i,c in zip(positions,s):
            m&=self.mask.get((k,i,c),0)
            if not m: break
        return m

def join(L,R,ku,kv,links):
    i,j=zip(*links)
    # Index smaller side, project the other side by position bitsets.
    if len(L.by[ku])>len(R.by[kv]):
        for t,a in join(R,L,kv,ku,tuple(zip(j,i))): yield a,t
        return
    for s,alist in L.grouped(ku,i).items():
        m=R.lookup(kv,j,s)
        while m:
            low=m&-m
            t=R.menu[low.bit_length()-1]
            for a in alist: yield a,t
            m-=low

def alternate(a,t,u,v):
    # For each shared letter, a common phase xor must explain every cross edge
    # and non-edge. Different letters can never share a sign.
    shifts={}
    for i,c in enumerate(a):
        for j,d in enumerate(t):
            same=u[i]==v[j]
            if c==d:
                flip=(a[:i].count(c)+t[:j].count(c)+int(not same))%2
                if shifts.setdefault(c,flip)!=flip: return False
            elif same: return False
    return True

def candidates(a,b,c,idx,task):
    cnt=Counter()
    hits=[]
    for p,g in enumerate(b):
        for (x,u,ku),(y,v,kv) in product(idx.options(g),task.options(g)):
            if y<x+len(u): continue
            cnt['both_local']+=1
            links=tuple((u.index(z),j) for j,z in enumerate(v) if z in u)
            if len(links)<4: continue
            cnt['four']+=1
            # Every required cross edge must connect identical plaintext letters.
            possible=list(join(idx,task,ku,kv,links))
            if possible or cnt['four']%997==1:
                li,ri=zip(*links)
                right=task.grouped(kv,ri)
                direct={(s,t) for s in idx.by[ku] for t in right.get(''.join(s[i] for i in li),())}
                assert direct==set(possible) and len(direct)==len(possible)
            for s,t in possible:
                cnt['same_letter']+=1
                ok=alternate(s,t,u,v)
                assert ok==free(s+t,u+v)
                if not ok: continue
                flags=[partition(tags(s,t,r))==partition(u+v) for r in (False,True)]
                for r,match in enumerate(flags):
                    z=tags(s,t,r)
                    assert match==(matrix(z)==matrix(u+v))
                assert (s,t)!=(a,T)
                fixed=(x,y) in settings(c[p],len(u))
                cnt['phase']+=1
                cnt['fixed_phase']+=fixed
                cnt['either']+=any(flags)
                cnt['carry']+=flags[0]
                cnt['reset']+=flags[1]
                cnt['fixed_either']+=fixed and any(flags)
                hits.append([p,x,y,s,t,len(links),fixed,*flags])
    return cnt,hits

def control(a,idx,task):
    n=0
    for s,t in product((a,a[1:],'_'+a,'Z'+a[1:]),(T,T[:-1],T+'_',T[:-1]+'Z')):
        for r in (False,True):
            g=list(partition(tags(s,t,r)))
            u,v=g[:len(s)],g[len(s):]
            links=tuple((u.index(z),j) for j,z in enumerate(v) if z in u)
            if len(links)<4: continue
            assert (s,t) in join(idx,task,partition(u),partition(v),links)
            assert alternate(s,t,u,v)
            v[0]=u[0]
            assert s[0]!=t[0] and not alternate(s,t,u,v)
            n+=1
    return n

if __name__=='__main__':
    tic=time.monotonic()
    b,c,h=load()
    result={}
    task=Index(T)
    for a in (A,B):
        idx=Index(a)
        controls=control(a,idx,task)
        cnt,hits=candidates(a,b,c,idx,task)
        total=sum(max(0,len(v)-n-m)*(max(0,len(v)-n-m)+1)//2 for v in b
                  for n in range(len(a)-1,len(a)+2) for m in range(14,17))
        print(a,controls,len(idx.menu),len(task.menu),total,cnt,flush=True)
        result[a]=dict(controls=controls,menus=[len(idx.menu),len(task.menu)],total=total,counts=cnt,hits=hits)
    result['seconds']=time.monotonic()-tic
    print(result['seconds'])
    output=json.dumps(result,ensure_ascii=False)
    assert len(output.encode())<1000000
    (OUT/'edits.json').write_text(output+'\n')
