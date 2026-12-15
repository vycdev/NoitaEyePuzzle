"""Check the cyclic spelling family over every ordering of depths."""
from base import *

def tiny():
    counts=Counter()
    for q in range(2,8):
        for d in range(1,q):
            for missed in itertools.combinations(range(q),d):
                seq=list(range(q))*2+[j for j in range(q) if j not in missed]
                n=len(seq)
                for a in range(n):
                    word=seq[a:]+seq[:a]
                    for y,c in enumerate(word):
                        m=word.count(c);j=word[:y].count(c)
                        if y<q-d:assert j==0
                        if y>=n-(q-d):assert j==m-1
                        if q<=y<n-q and m==3:assert j==1
                        counts['visits']+=1
                counts['orders']+=1
    assert {i for i in range(6) if (i%2==0 or i%3==0) and (i%2==1 or i%3==2)}=={2,3}
    return counts

class Orders:
    def __init__(self):
        self.p=subprocess.Popen([GEN/'cycles'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    def trial(self,lane,pack,low,single=-1,cap=60):
        lines=[f'{lane} {len(pack)} {low} {single} {cap}']
        for ev in pack.values():
            lines.append(str(len(ev)))
            lines.extend('%d %d %d'%e for e in ev)
        self.p.stdin.write('\n'.join(lines)+'\n')
        self.p.stdin.flush()
        out=self.p.stdout.readline().split()
        assert len(out)==2+4*len(pack),out
        done=int(out[0])
        return dict(done=done,cpu=float(out[1]),results={name:list(map(int,out[j:j+4]))
            for name,j in zip(pack,range(2,len(out),4))})
    def close(self):
        self.p.stdin.close();assert self.p.wait()==0

def actual(lang,x):
    n=(27,30)[lang]
    if lang:return list(range(n))*2+[i for i in range(n) if (x>>i)&1==0]
    return list(range(n))*3+[x]

def python_check(ev,word,lang):
    # For a proposed turn directly enumerate all integers mod 6 or 12 at
    # every repeated predecessor. Propagate ends by eliminating unsupported
    # turns one at a time.
    period=6 if lang else 12
    bytime=defaultdict(lambda:defaultdict(set))
    for g,y,t in ev:bytime[t][g].add(y)
    d=[set(range(82)) for _ in range(83)]
    link=[]
    @lru_cache(None)
    def divisors(a,y):
        v=word[a:]+word[:a]
        x=v[y];j=v[:y].count(x);m=v.count(x)
        return set(range(j,period,m))
    for t,rows in bytime.items():
        ranks=set.union(*rows.values())
        ends=lang and min(ranks)<22 and max(ranks)>=60
        choices={2,3} if ends else set(range(period))
        for g,ys in rows.items():
            if len(ys)<2 and not ends:continue
            masks={a:set.intersection(choices,*(divisors(a,y) for y in ys)) for a in d[g]}
            d[g]={a for a in d[g] if masks[a]}
            if not d[g]:return 0,0
            if ends:link.append((g,choices,masks))
    changed=True
    while changed:
        changed=False
        for g,choices,masks in link:
            old=len(choices)+len(d[g])
            choices.intersection_update(set.union(*(masks[a] for a in d[g])))
            d[g]={a for a in d[g] if masks[a]&choices}
            if not d[g]:return 1,0
            if len(d[g])+len(choices)!=old:changed=True
    return 1,1

def practice(O):
    t=time.monotonic()
    stats=tiny()
    r=rng('cycle/controls')
    cpu=[0.,0.]
    for lang in (0,1):
        alpha=W.ALPHA[lang];txt=M.old.P.kal(lang)
        for i in range(24):
            x=sum(1<<j for j in r.sample(range(30),8)) if lang else r.randrange(27)
            word=actual(lang,x);book=''.join(alpha[j] for j in word)
            _,B,f,_,_,a,N=sample('free',lang,i,r)
            ws=[];roots={}
            for j,n in enumerate(M.old.P.LENS):
                z=r.randrange(len(txt)-200)
                letters=txt[z:z+n-f]
                if j//3!=1:
                    share=(24 if j<3 else 20)-f+1
                    letters=roots.setdefault(j//3,letters[:share])+letters[share:]
                xs=encode(B,f,book,a,N,letters)
                w=[W.C0[j],66,5][:f]+xs
                assert verify(B,f,book,a,N,w)==(None,letters)
                ws.append(w)
            ev=M.ranks(ws,B,f)[0]
            tests={'planted':ev,'uniform':sorted(set((r.randrange(8),r.randrange(82),r.randrange(30)) for _ in range(120)))}
            for h in range(4):
                tests[str(h)]=sorted(set((r.randrange(6),r.randrange(82),r.randrange(16)) for _ in range(18+h*7)))
            expected={k:python_check(v,word,lang) for k,v in tests.items()}
            assert expected['planted']==(1,1)
            for lane in (0,1):
                data=O.trial(lane,tests,3-lang,x)
                cpu[lane]+=data['cpu']
                assert data['done']==1
                for k,v in data['results'].items():
                    assert tuple(v[:2])==expected[k],(lane,lang,i,k,v,expected[k])
            stats['planted']+=1
            for k,v in expected.items():stats[str(v)]+=1
    print(stats)
    save('cycle_controls',dict(cpu=cpu,stats=stats,elapsed=time.monotonic()-t))

def run(O,lane,part):
    start=time.monotonic()
    pack={}
    for name,ws,D in packets():
        if (part=='eyes')!=(name=='eye'):continue
        for deck,B in D.items():
            _,ev,raw=traces(ws,B)
            pack[name+'/'+deck]=ev if lane==0 else sorted(set(raw),reverse=True)
    runs=[O.trial(lane,pack,low,cap=120 if part=='null' else 300) for low in (3,2)]
    for v in runs:print(v,flush=True)
    save('cycles_'+str(lane)+'_'+part,dict(lane=lane,part=part,rows=runs,
        fields='local_survivors linked_survivors sum_indices first_index',elapsed=time.monotonic()-start))

if __name__=='__main__':
    O=Orders()
    if sys.argv[1]=='controls':practice(O)
    else:run(O,int(sys.argv[1]),sys.argv[2])
    O.close()
