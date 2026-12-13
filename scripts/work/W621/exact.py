"""Finite offset CSP for both strings. No chart is exported."""
import itertools as it
import time, json
import link as c
import skip


class Embed:
    def __init__(self,pat,rows):
        self.pat=pat
        self.rows=rows
        self.keys=list(dict.fromkeys(pat[0][0]+pat[1][0]))
        self.opts=[]
        self.full=[]
        for v in self.keys:
            d=skip.options(pat,rows,v,False)
            self.opts.append([(rows[0][a[0][0]+a[0][1]] if a else rows[1][b[0][0]+b[0][1]],a,b) for a,b in d])
            self.full.append((1<<len(d))-1)
        self.cache={}
        self.calls=0
        self.edges=set()
        for seq,_ in pat:
            for a,b in zip(seq,seq[1:]):
                v,u=self.keys.index(a),self.keys.index(b)
                if v!=u: self.edges.update(((v,u),(u,v)))
        self.mult=[sum(s.count(v) for s,_ in pat) for v in self.keys]

    @staticmethod
    def need(a,b):
        g=0
        for i,k in a:
            for j,h in b:
                if i==j: continue
                x,y=(k-h,i-j) if i>j else (h-k,j-i)
                if x<0:return 10000
                g=max(g,(x+y-1)//y)
        return g

    def links(self,v,o,u,g):
        key=v,o,u
        if key not in self.cache:
            x,a,b=self.opts[v][o]
            by={}
            for j,(y,h,k) in enumerate(self.opts[u]):
                if x==y:continue
                gap=max(self.need(a,h),self.need(b,k))
                if gap<10000:by[gap]=by.get(gap,0)|(1<<j)
            self.cache[key]=by
        return sum(m for n,m in self.cache[key].items() if n<=g)

    def solve(self,g):
        def visit(d):
            self.calls+=1
            if not d:return []
            # Preserve all solutions while pruning holes in adjacent slot domains.
            if not all(d.values()):return None
            if all(self.mult[v]==1 for v in d):
                changed=True
                while changed:
                    changed=False
                    for a,b in self.edges:
                        if a not in d or b not in d:continue
                        values=d[a]
                        while values:
                            bit=values&-values
                            values^=bit
                            if not self.links(a,bit.bit_length()-1,b,g)&d[b]:
                                d[a]^=bit
                                changed=True
                                if not d[a]:return None
            v=min(d,key=lambda k:(self.mult[k]==1,bin(d[k]).count('1')))
            live=d.pop(v)
            while live:
                bit=live&-live
                live^=bit
                o=bit.bit_length()-1
                _,a,b=self.opts[v][o]
                if max(self.need(a,a),self.need(b,b))>g:continue
                rest={}
                for u,m in d.items():
                    keep=m&self.links(v,o,u,g)
                    if not keep: break
                    rest[u]=keep
                else:
                    path=visit(rest)
                    if path is not None:return [(a,b)]+path
            return None
        path=visit(dict(enumerate(self.full)))
        if path is None:return None
        ids=[sorted(i+k for z in path for i,k in z[p]) for p in (0,1)]
        x,y=[[row[i] for i in ii] for row,ii in zip(self.rows,ids)]
        s=self.pat[0][0]+self.pat[1][0]
        assert c.base.conflict(s,x+y)[0]==len(s)
        assert all(1<=j-i<=g+1 for ii in ids for i,j in zip(ii,ii[1:]))
        return ids

    def best(self):
        lo=-1; hi=max(map(len,self.rows))
        a=self.solve(hi)
        if a is None:return None
        while hi-lo>1:
            mid=(lo+hi)//2
            y=self.solve(mid)
            if y is None:lo=mid
            else:a=y;hi=mid
        return dict(gap=hi,positions=a,skipped=[ii[-1]+1-ii[0]-len(ii) for ii in a])


def controls(t):
    for i in range(1,151):
        r=c.rng('exact-small',i)
        s=[(r.choices('ABCD',k=3),range(3)) for p in range(2)]
        rows=[r.choices(range(5),k=6) for p in range(2)]
        gap=10
        for u,v in it.product(it.combinations(range(6),3),repeat=2):
            x=[row[j] for row,ids in zip(rows,[u,v]) for j in ids]
            if c.base.code(s[0][0]+s[1][0])==c.base.code(x):
                gap=min(gap,max(j-k-1 for ids in [u,v] for k,j in zip(ids,ids[1:])))
        a=Embed(s,rows).best()
        assert gap==(a['gap'] if a else 10)
    for i in range(1,25):
        r=c.rng('exact-plant',i)
        symbols=r.sample(range(83),83)
        names={};rows=[]
        for s,_ in t:
            y=[]
            for v in s:
                y+=r.sample(symbols,r.randrange(3))
                y.append(names.setdefault(v,symbols[len(names)]))
            rows.append(y)
        assert Embed(t,rows).solve(2)


if __name__=='__main__':
    start=time.monotonic()
    t=skip.patterns(c.source(),2)
    controls(t)
    rows=c.base.eyes()
    data={}
    for p,q in json.loads((c.OUT/'skip.json').read_text())['2-False']['hits']:
        h=Embed(t,[rows[p],rows[q]])
        name=c.NAMES[p]+'-'+c.NAMES[q]
        data[name]=h.best()
        print(name,data[name] and data[name]['gap'],h.calls,time.monotonic()-start,flush=True)
    (c.OUT/'exact.json').write_text(json.dumps(dict(results=data,seconds=time.monotonic()-start),indent=1)+'\n')
