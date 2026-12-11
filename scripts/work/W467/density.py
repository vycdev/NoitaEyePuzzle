"""Placement-only rate choice and fresh high-exposure check at W467 widths."""
from score import send,hold,sha
from draw import *
from power import integer_exposure
from itertools import accumulate
from math import comb
from functools import lru_cache
import subprocess

def fresh(book):
    w,original,info=sources(book)
    old=prior(book,w) if book!='GR' else []
    bank=earliest_packing(w,old,136)
    rng(book,'roots').shuffle(bank)
    assert bank[:216]==original
    remain=bank[216:]
    rng('density',book,'roots').shuffle(remain)
    if len(remain)<216:
        extra={i:w.get(i-16,[]) if i<33 else [] for i in range(17,51)}
        new=[[r-16,l,h] for r,l,h in earliest_packing(extra,[],136)]
        rng('density',book,'extra').shuffle(new)
        remain.extend(new[:216-len(remain)])
    assert len(remain)>=216
    return w,remain[:216]

def terms(words,cap):
    # Polynomial as separate success/failure powers. Gap choices are counted.
    active=Counter({(0,0,-100,0,0):1})
    table=Counter()
    offset=0
    for word in words:
        eligible=offset>=24 and 5<=len(word)<=9
        following=Counter()
        for (m,r,last,k,u),v in active.items():
            for gap in (range(4) if eligible else [0]):
                successes=k+(gap>0)
                failures=u+(not gap and eligible)
                new=m+(gap>0)
                end=offset+len(word)
                if end+4*new>cap:
                    table[m,r,k+(gap>0),failures]+=v
                    continue
                extra=gap>0 and end-gap+1-last<=4
                following[new,r+extra,end if gap else last,successes,failures]+=v
        offset+=len(word)
        active=following
    assert not active
    ref,d=integer_exposure(list(map(len,words)),cap)
    # Exact check at original rate. Pad unused draws with total mass one.
    assert sum(map(len,words))>cap
    assert sum(ref.values())==d
    return table,ref,d

def dist(poly,rate):
    table,ref,d=poly
    out=Counter()
    for (m,r,k,u),v in table.items():out[m,r]+=v*(rate/60)**k*(1-rate/20)**u
    assert abs(sum(out.values())-1)<1e-10
    if rate==6:assert all(abs(n/d-out[x])<1e-10 for x,n in ref.items())
    return out

def pbound(laws):
    # Inclusion-exclusion for visibility twice, conditional on total training pairs.
    t=Counter({0:1})
    for i in TRAIN:
        new=Counter()
        for (m,_),p in laws[i].items():
            for k,v in t.items():new[k+m]+=p*v
        t=new
    vis=sum(p*(1-3*(2/3)**k+3*(1/3)**k)**2 for k,p in t.items() if k>=3)
    h=Counter({(0,0):1})
    for i in TEST:
        new=Counter()
        for (m,r),p in laws[i].items():
            for (hit,active),v in h.items():new[min(12,hit+m+r),min(5,active+(m>0))]+=p*v
        h=new
    return vis,h[12,5],vis*h[12,5]

def rates():
    start=time.monotonic()
    curves={}
    roots={}
    for book in ['EN','FI','GR']:
        w,positions=fresh(book)
        roots[book]=positions
        polys=[terms(w[r][lo:hi],m.LENGTHS[i%9]-1) for i,(r,lo,hi) in enumerate(positions)]
        for rate in range(6,21):
            laws=[dist(p,rate) for p in polys]
            grid=[pbound(laws[i:i+9]) for i in range(0,216,9)]
            curves.setdefault(rate,{})[book]=[sum(x) for x in zip(*grid)]
    selected=next((x for x in curves if all(v[2]>=18 for v in curves[x].values())),20)
    dump(R/'rates.json',dict(curves=curves,selected=sorted({selected,20}),roots=roots,seconds=time.monotonic()-start))
    print([(x,[round(v[2],3) for v in row.values()]) for x,row in curves.items()],selected,flush=True)

class Mixed:
    def __init__(self,keys,rate):
        self.events=rng(*keys,'events')
        self.content=rng(*keys,'content')
        self.rate=rate
    def random(self):
        return 0 if self.events.random()<self.rate/20 else 1
    def randint(self,*args):return self.content.randint(*args)
    def choice(self,*args):return self.content.choice(*args)

def generate():
    start=time.monotonic()
    spec=m.load(R/'rates.json')
    cards=[]
    keys={}
    failures={}
    def mixed(*parts):
        if parts[-1]=='marks':return Mixed(parts,rate)
        return rng(*parts)
    for book in ['EN','FI','GR']:
        w,roots=fresh(book)
        assert spec['roots'][book]==roots
        for rate in spec['selected']:
            losses=Counter()
            for p in range(24):
                block=roots[9*p:9*p+9]
                envs=[w[r][lo:hi] for r,lo,hi in block]
                for trial in range(128):
                    case=attempt(envs,'density',book,p,trial,stream=mixed)
                    if isinstance(case,str):
                        losses[case]+=1
                        continue
                    tag=f'{book}{p:02}.{rate}'
                    tapes,rec=case
                    keys[tag]=dict(rec,trial=trial,roots=block)
                    cards.extend(((tag,*k),v) for k,v in tapes.items())
                    break
                else:losses['cap']+=1
            failures[book+str(rate)]=losses
            print(book,rate,losses,flush=True)
    rng('density','tickets').shuffle(cards)
    dump(G/'dense.json',[v for k,v in cards])
    dump(G/'dense_key.json',dict(index=[k for k,v in cards],records=keys))
    dump(R/'density_draw.json',dict(seconds=time.monotonic()-start,losses=failures,packets=len(keys)))

def run(binary):
    start=time.monotonic()
    inp=G/'dense.json'
    flat=m.load(inp)
    with subprocess.Popen([G/binary],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        @lru_cache(None)
        def learn(train):
            x=send(proc,train)
            assert len(x)==21
            return x
        rows=[]
        for i,t in enumerate(flat):
            x=learn(tuple(tuple(t[j][24:]) for j in TRAIN))
            rows.append([x[0],None if x[0]>100000000 else hold([t[j][24:] for j in TEST],x[1:11]),
                         hold([t[j][24:] for j in TEST],x[11:])])
            if i%200==0:print(binary,i,time.monotonic()-start,flush=True)
        proc.stdin.close()
        assert proc.wait()==0
    out=G/f'dense_{binary}.json'
    dump(out,rows)
    dump(R/f'dense_{binary}.json',dict(sha=sha(out),input=sha(inp),seconds=time.monotonic()-start,
                                       distinct=learn.cache_info().misses))
if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='rates':rates()
    elif cmd=='generate':generate()
    else:run(cmd)
