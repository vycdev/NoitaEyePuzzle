"""Enumerate exactly-three-link pattern capacities under the fixed row marginals."""
from screen import *
from recount import P
from functools import lru_cache


def expand(pat):
    singles = [(i,) for i in range(9) if not any(i in b for b in pat)]
    return tuple(sorted(list(pat)+singles))


all_patterns = list(map(expand,P))


class Panel:
    def __init__(self,p):
        self.p=p
        self.gs=blocks[1][p]
        self.h=[Counter(E[p][i] for i in g) for g in self.gs]
        self.idx={i:j for j,g in enumerate(self.gs) for i in g}
        self.pool=sorted(set(E[p]))
        self.counts=Counter()

    @lru_cache(None)
    def choices(self,rows):
        return tuple(v for v in self.pool if all(self.h[r][v]>=c for r,c in Counter(rows).items()))

    @lru_cache(None)
    def solve(self,mode,req):
        # mode=0 only repeated groups, 1 exact pattern, 2 literal
        order=sorted(range(len(req)),key=lambda k:len(self.choices(req[k][1])))
        ans=[None]*len(req)
        taken=set()
        used=Counter()
        def visit(t):
            if t==len(order):
                return True
            k=order[t]
            side,rows=req[k]
            for v in self.choices(rows):
                if mode and (side,v) in taken:
                    continue
                if any(used[r,v]+n>self.h[r][v] for r,n in Counter(rows).items()):
                    continue
                for r in rows:
                    used[r,v]+=1
                if mode:
                    taken.add((side,v))
                ans[k]=v
                if visit(t+1):
                    return True
                if mode:
                    taken.remove((side,v))
                for r in rows:
                    used[r,v]-=1
            return False
        return tuple(ans) if visit(0) else None

    @lru_cache(None)
    def options(self,seq):
        counts=[0,0,0]
        witnesses=[[],[]]
        for pat in all_patterns:
            parts=[(s,tuple(seq[9*s+i] for i in b),b)
                   for s in (0,1) for b in pat]
            if any(not self.choices(rows) for _,rows,b in parts if len(b)>1):
                continue
            partial=tuple(sorted((0,rows) for _,rows,b in parts if len(b)>1))
            if not self.solve(0,partial):
                continue
            counts[0]+=1
            for mode in (1,2):
                if mode==1:
                    fields=sorted(parts)
                else:
                    fields=sorted((0,tuple(seq[i] for i in b),b) for b in
                                  (b+tuple(i+9 for i in b) for b in pat))
                req=tuple((s,r) for s,r,b in fields)
                vals=self.solve(mode,req)
                if vals:
                    counts[mode]+=1
                    w=[None]*18
                    for (s,r,b),v in zip(fields,vals):
                        for i in b:
                            w[9*s+i]=v
                    assert canon(w[:9])==canon(w[9:]) and len(set(w[:9]))==6
                    assert no_doubles(w[:9]) and no_doubles(w[9:])
                    witnesses[mode-1].append(tuple(w))
                elif mode==1:
                    break
        return counts,witnesses

    def realize(self,i,j,h,cores,rand):
        loc=[s+h+k for s in (i,j) for k in range(9)]
        for t in range(256):
            core=rand.choice(cores)
            y=list(E[self.p])
            pins=dict(zip(loc,core))
            for g,c in zip(self.gs,self.h):
                if not any(k in pins for k in g):
                    continue
                residual=c-Counter(pins[k] for k in g if k in pins)
                bag=list(residual.elements())
                rand.shuffle(bag)
                for k in g:
                    y[k]=pins[k] if k in pins else bag.pop()
                assert not bag
            if no_doubles(y) and canon(y[i:i+12])!=canon(y[j:j+12]):
                packet=list(E)
                packet[self.p]=tuple(y)
                assert all(Counter(y[k] for k in g)==c for g,c in zip(self.gs,self.h))
                assert all(y[k]==E[self.p][k] for k in A[self.p])
                return packet
        return None


def run(p,h):
    panel=Panel(p)
    stats=Counter()
    receipts=[]
    checksum=hashlib.sha256()
    for (i,j),d in G[p].items():
        if d>3:
            continue
        seq=tuple(panel.idx[s+h+k] for s in (i,j) for k in range(9))
        counts,witness=panel.options(seq)
        if not counts[0]:
            continue
        row=[i,j,*counts]
        for mode,n in enumerate(counts):
            if n:
                stats[f'loc{mode}']+=1
                stats[f'pat{mode}']+=n
        for mode,cores in enumerate(witness,1):
            if not cores:
                row.append(None)
                continue
            rand=rng(f'witness-{p}-{h}-{mode}-{i}',j)
            packet=panel.realize(i,j,h,cores,rand)
            if packet is None:
                stats[f'unknown{mode}']+=1
                row.append('?')
                continue
            m=matrix(packet)
            assert m[p,i,j] & (4 if h==3 else 2) and m[p,i,j]<8
            x=packet[p]
            if mode==2:
                assert x[i+h:i+h+9]==x[j+h:j+h+9]
            a,b,z=score(m)
            # Independent equality-mask replay restricted to this panel.
            alt=local_replay(x,p)
            assert m==alt
            call=a>0 and z>0
            stats[f'realized{mode}']+=1
            stats[f'call{mode}']+=int(call)
            stats[f'exclusive{mode}']+=int(m[p,i,j]==(4 if h==3 else 2))
            row.append([m[p,i,j],a,b])
            checksum.update(bytes(x))
        receipts.append(row)
    return dict(stats=stats,sha256=checksum.hexdigest(),rows=receipts)


def local_replay(x,p):
    def bits(i,n):
        return tuple((b,a) for b in range(n) for a in range(b) if x[i+a]==x[i+b])
    z=[bits(i,9) for i in range(len(x)-8)]
    rich={i for i,b in enumerate(z) if len({k for k,_ in b})>=3}
    out={}
    for i,j in G[p]:
        m=sum(1<<t for t,h in enumerate((0,1,3)) if i+h in rich and z[i+h]==z[j+h])
        if m:
            out[p,i,j]=m+8*(bits(i,12)==bits(j,12))
    return out


if __name__=='__main__':
    start=time.monotonic()
    out={}
    for h in (3,1):
        out[h]={}
        for p,g in enumerate(G):
            if g:
                r=run(p,h)
                out[h][PANELS[p]]=r
                print(h,PANELS[p],r['stats'],flush=True)
                Panel.options.cache_clear()
                Panel.solve.cache_clear()
                Panel.choices.cache_clear()
    out['seconds']=time.monotonic()-start
    print(out['seconds'])
    (OUT/'capacity.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
