"""Conditional equality tests over legal word cuts. No decryption."""
from prepare import *
from collections import defaultdict
from functools import lru_cache
import subprocess


class Layout:
    def __init__(self,words):
        self.text=''.join(words)
        self.v=[]       # (vowel letter offset, earliest start, latest end)
        self.word=[]    # word indices
        self.bounds=[0]
        for j,w in enumerate(words):
            a=self.bounds[-1]
            b=a+len(w)
            v=[a+i for i,c in enumerate(w) if c in V]
            assert v
            self.v.extend((x,a if not i else v[i-1]+1,b if i==len(v)-1 else v[i+1])
                          for i,x in enumerate(v))
            self.word.extend([j]*len(v))
            self.bounds.append(b)
        self.edges=set(self.bounds)

    @lru_cache(maxsize=16000)
    def choices(self,i,k):
        x,l,_=self.v[i]
        z,_,r=self.v[i+k-1]
        assert z-x==k-1 and self.word[i]==self.word[i+k-1]
        starts=[l] if l in self.edges else range(l,x+1)
        ends=[r] if r in self.edges else range(z+1,r+1)
        # When a previous vowel ends a word or a following one starts it,
        # the bound is exactly the word edge. No chunk spans words.
        return {self.text[a:b]:(a,b) for a in starts for b in ends}

    def domains(self,start,widths):
        rows=[]
        for k in widths:
            rows.append(self.choices(start,k))
            start+=k
        return rows


class Count:
    def __init__(self):
        self.nodes=0

    def visit(self):
        self.nodes+=1
        if self.nodes>5000000:
            raise OverflowError('search cap')


def solve(y,rows,counter):
    # Intersect margins for repeated positions. Pair constraints then
    # propagate possible joins and alternating flags in both directions.
    where=defaultdict(list)
    for i,c in enumerate(y):
        where[c].append(i)
    keys=sorted(where,key=lambda c:-len(where[c]))
    domains={}
    for c in keys:
        available=set.intersection(*(set(rows[i]) for i in where[c]))
        if not available:
            return
        domains[c]=[(w,f) for w in sorted(available) for f in (0,1)]
    adjacent=defaultdict(list)
    for j in range(1,len(y)):
        a,b=y[j-1:j+1]
        assert a!=b
        adjacent[a,b].append((j,False))
        adjacent[b,a].append((j,True))

    def can(a,u,b,v):
        if u==v:
            return False
        for j,swap in adjacent.get((a,b),()):
            (p,k),(q,h)=(v,u) if swap else (u,v)
            if rows[j-1][p][1]!=rows[j][q][0] or h!=int(p==q and not k):
                return False
        return True

    # A flagged copy needs an identical predecessor.
    for i in range(1,len(y)):
        c=y[i]
        domains[c]=[u for u in domains[c] if not u[1] or u[0] in rows[i-1]]
        if not domains[c]:
            return
    chosen={}

    def search(d):
        counter.visit()
        if not d:
            return [chosen[c] for c in y]
        a=min(d,key=lambda c:len(d[c]))
        for u in d[a]:
            remaining={}
            for b in d:
                if b!=a:
                    good=[v for v in d[b] if can(a,u,b,v)]
                    if not good:
                        break
                    remaining[b]=good
            else:
                chosen[a]=u
                hit=search(remaining)
                if hit:
                    return hit
    return search(domains)


def other(layout,y,s,widths,counter):
    # Independent chronology: expand left/right from the vowels by letter,
    # stopping at adjacent vowels and word breaks. No shared domain tables.
    runs=[]
    for k in widths:
        a=layout.v[s][0]
        b=a+k
        assert layout.v[s+k-1][0]==b-1
        while a not in layout.edges and layout.text[a-1] not in V:
            a-=1
        while b not in layout.edges and layout.text[b] not in V:
            b+=1
        left=[a] if a in layout.edges else range(a,layout.v[s][0]+1)
        right=[b] if b in layout.edges else range(layout.v[s][0]+k,b+1)
        runs.append([(l,r,layout.text[l:r]) for l in left for r in right])
        s+=k
    valid={}
    for i,c in enumerate(y):
        a={v[2] for v in runs[i]}
        valid[c]=valid[c]&a if c in valid else a
        if not valid[c]:
            return False
    tokens=[]

    def visit(j,p):
        counter.visit()
        if j==len(y):
            return True
        for l,r,w in runs[j]:
            if (j and p!=l) or w not in valid[y[j]]:
                continue
            flags=(0,1) if not j else (int(tokens[-1]==(w,0)),)
            for f in flags:
                if all((t==(w,f))==(y[i]==y[j]) for i,t in enumerate(tokens)):
                    tokens.append((w,f))
                    if visit(j+1,r):
                        return True
                    tokens.pop()
        return False
    return visit(0,None)


def witness(layout,y,s,widths,choice,m):
    # Split every other vowel separately and use the first sorted
    # cut for each remaining vowel before testing the inherited flag.
    rows=layout.domains(s,widths)
    spans=[d[w] for d,(w,f) in zip(rows,choice)]
    start=spans[0][0]
    end=spans[-1][1]
    prior=[]
    p=start
    for i in reversed(range(s)):
        opts=sorted((w,a) for w,(a,b) in layout.choices(i,1).items() if b==p)
        assert opts
        w,p=opts[0]
        prior.append(w)
    assert p==0
    pre=prior[::-1]
    after=[]
    p=end
    for i in range(s+sum(widths),len(layout.v)):
        w,p=min((w,b) for w,(a,b) in layout.choices(i,1).items() if a==p)
        after.append(w)
    assert p==len(layout.text)
    words=pre+[w for w,_ in choice]+after
    assert len(words)-s>=m and ''.join(words)==layout.text
    boundaries={0}
    p=0
    for w in words:
        assert len(re.findall('['+V+']+',w))==1
        p+=len(w)
        boundaries.add(p)
    assert layout.edges<=boundaries
    tokens=[(w,i%2) for w,g in groupby(words) for i,_ in enumerate(g)]
    actual=tokens[s:s+len(y)]
    assert pair_prefix(actual,0,y)[0]==len(y)
    assert code(actual)==code(y)
    return dict(first_letter=start,last_exclusive=end,chunk_lengths=[len(w) for w,_ in choice],
                first_flag=actual[0][1])


def controls():
    tested=0
    for case in range(96):
        rnd=Random(int.from_bytes(hashlib.sha256(f'W645|margins|{case}'.encode()).digest(),'big'))
        words=[''.join(rnd.choices('AAEKT',k=5))+'A' for _ in range(2)]
        layout=Layout(words)
        widths=[1]*len(layout.v)
        y=[0]
        for _ in widths[1:]:
            y.append((y[-1]+rnd.randrange(1,5))%5)
        possibilities=set()
        for mask in range(1<<10):
            cut=[0]+[j for i,j in enumerate([1,2,3,4,5,7,8,9,10,11]) if mask>>i&1]+[6,12]
            cut.sort()
            parts=[layout.text[l:r] for l,r in zip(cut,cut[1:])]
            if all(sum(c in V for c in w)==1 for w in parts):
                for f in (0,1):
                    tokens=[(parts[0],f)]
                    for w in parts[1:]:
                        tokens.append((w,int(tokens[-1]==(w,0))))
                    possibilities.add(tuple(code(tokens)))
        for sample in (y,list(min(possibilities))):
            oracle=tuple(code(sample)) in possibilities
            assert bool(solve(sample,layout.domains(0,widths),Count()))==oracle
            assert other(layout,sample,0,widths,Count())==oracle
            tested+=1
    return tested


def project(idx,h,d):
    with (TMP/'tapes').open() as f:
        run=subprocess.run([TMP/'project_checked',str(idx),str(h),str(d)],stdin=f,capture_output=True,check=True)
    records=sorted(run.stdout.splitlines())
    n,k=map(int,run.stderr.split())
    assert k==len(records)
    return records,n


def main():
    before=time.monotonic()
    report={'controls':controls(),'panels':{}}
    wire=read_eyes()
    layouts=[Layout([w for w,_ in section]) for section in book()]
    ceiling=json.loads((OUT/'paths.json').read_text())
    for idx,y in enumerate(wire):
        top=ceiling[idx*2]['length']
        history=[]
        for h in range(top,0,-1):
            paths,n=project(idx,h,0)
            primary=Count()
            result=dict(length=h,projected=len(paths),visits=n)
            for entry in paths:
                rr,ss,ww=entry.decode().split()
                r,s,k=int(rr),int(ss),list(map(int,ww))
                layout=layouts[r]
                choice=solve(y[:h],layout.domains(s,k),primary)
                if choice:
                    v=witness(layout,y[:h],s,k,choice,len(y))
                    result.update(runo=r+1,offset=s,widths=ww,witness=v)
                    break
            result['search']=primary.nodes
            history.append(result)
            if 'witness' in result:
                if h<top:
                    replay,n2=project(idx,h+1,1)
                    assert replay==prev
                    check=Count()
                    for entry in replay:
                        rr,ss,ww=entry.decode().split()
                        assert not other(layouts[int(rr)],y[:h+1],int(ss),list(map(int,ww)),check)
                    result.update(replay_visits=n2,replay_search=check.nodes)
                break
            prev=paths
        print(NAMES[idx],result,flush=True)
        report['panels'][NAMES[idx]]=history
        report['seconds']=time.monotonic()-before
        (OUT/'openings.json').write_text(json.dumps(report,indent=1)+'\n')

if __name__=='__main__':
    main()
