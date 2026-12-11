"""Rebuild source, draws, tapes and exact references from public bytes and W467 data."""
from collections import Counter,defaultdict
from itertools import product,groupby,accumulate,combinations,chain
import json,time,sys,unicodedata,random
from pathlib import Path
from score import G,R,TRAIN,TEST,sha
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'W445'))
from replay import words_from_public_book,independent_roots
from coverage_check import endpoints_dp,paired_ends
from coverage_fit import longest_disjoint

WIDTH=(98,102,117,101,136,123,118,119,113)
def load(p): return json.loads(p.read_bytes())
def draw(*args): return random.Random(':'.join(map(str,('20261211','W467')+args)))
def schedule(words,width,rng):
    offset=0
    marks=[]
    for i,w in enumerate(words):
        m=None
        if offset>=24 and 5<=len(w)<=9 and rng.random()<.30:
            m=(i,rng.randrange(1,4),'A'+str(rng.randrange(3)),'B'+str(rng.randrange(3)))
        if offset+len(w)+4*(len(marks)+int(m is not None))>width:
            return i,marks
        offset+=len(w)
        if m: marks.append(m)
    raise AssertionError

def read(book):
    if book=='GR':
        txt=Path('data/raw/gutenberg_45046_finnish.txt').read_text().splitlines()
        part=txt[txt.index('1.')+1:next(i for i,s in enumerate(txt) if s.startswith('*** END OF'))]
        seq=unicodedata.normalize('NFC',' '.join(part)).upper()
        w={17:[''.join(g) for k,g in groupby(seq,str.isalpha) if k]}
        blocked=[]
    else:
        w,_=words_from_public_book(book)
        old=independent_roots(w,random.Random('20261203409:primary:roots:'+book),144)
        used=[]
        wide=[2*x for x in WIDTH+WIDTH[:3]]
        for experiment,caps,length in [('main',WIDTH,272),('exposure',wide,273),
                                       ('omission',wide,273),('ordinal',WIDTH,137)]:
            seed='20261209:W445:'+experiment
            blocked=old+(full if experiment=='exposure' else used)
            roots=independent_roots(w,random.Random(seed+':roots:'+book),24*len(caps),blocked,length)
            if experiment=='main':full=roots
            for j,(r,l,h) in enumerate(roots):
                p,i=divmod(j,len(caps))
                rng=random.Random(f'{seed}:marks:{book}:{p}:{i}')
                n,_=schedule(w[r][l:h],caps[i],rng)
                used.append([r,l,l+n])
        blocked=old+used
    taken={(r,i) for r,l,h in blocked for i in range(l,h)}
    roots=[]
    for r in range(17,51):
        cur=0
        start=0
        for i,s in enumerate(w.get(r,[])):
            if (r,i) in taken:cur=0;start=i+1;continue
            cur+=len(s)
            if cur>=136:
                roots.append([r,start,i+1]);cur=0;start=i+1
    assert len(roots)==load(R/'draw.json')['info'][book]['capacity']
    draw(book,'roots').shuffle(roots)
    return w,roots

def edits(env,width,plan,seed,body,flip,mark_rng=None):
    def rng(name):return draw(*seed,body,name)
    n,marks=schedule(env,width-1,mark_rng or rng('marks'))
    assert n==plan['words'] and list(map(list,marks))==plan['marks']
    words=env[:n]
    starts=[0,*accumulate(map(len,words))]
    slots=[i for i in range(n) if starts[i]>=24]
    marked={m[0] for m in marks}
    available=[(i,j) for i in slots if i not in marked for j in range(1,len(words[i]))]
    if len(available)<2*len(marks):
        available.extend((i,j) for i,d,*_ in marks for j in range(len(words[i])-d))
    dec=rng('decoys')
    loc=dec.sample(available,2*len(marks))
    tags=['D'+x for m in marks for x in m[2:]]
    dec.shuffle(tags)
    fixed={p:(x,-1) for p,x in zip(loc,tags)}
    assert sorted([i,j,x] for (i,j),(x,_) in fixed.items())==plan['dec']
    ordinary=''.join(env)[:width-1-len(tags)*2]
    assert len(ordinary)-starts[-1]==plan['tail']
    order=rng('order')
    shift=rng('phase').randrange(1,len(slots))
    proxy=rng('proxy')
    internal=proxy.sample([(i,j) for i in slots for j in range(1,len(words[i])) if (i,j) not in fixed],len(marks))
    final=proxy.sample(slots,len(marks))
    changed=[order.choice([False,True]) for m in marks]
    output={}
    for arm in ('plant','order','cluster','phase','proxy'):
        # Emit end-of-word before the next word's gap zero, if both are occupied.
        insert=fixed.copy()
        for k,(i,d,a,b) in enumerate(marks):
            left=i,len(words[i])-d
            right=i,len(words[i])
            if arm=='proxy':left,right=internal[k],(final[k],len(words[final[k]]))
            if arm=='phase':
                dest=slots[(slots.index(i)+shift)%len(slots)]
                right=dest,len(words[dest])
            if (arm=='order' and changed[k]) or (arm=='cluster' and flip):
                left,right=right,left
            assert left not in insert and right not in insert
            insert[left]=a,2*k
            insert[right]=b,2*k+1
        sites=[]
        offset=1
        for i,w in enumerate(words):
            for j in range(len(w)+1):
                if (i,j) in insert:
                    sites.append([offset,*insert[i,j]])
                    offset+=1
                if j<len(w):offset+=1
        assert sites==plan['sites'][arm] and all(p>=25 for p,x,k in sites)
        if arm in ('plant','order','cluster'):
            site={k:p for p,x,k in sites if k>=0}
            for k,(_,gap,*_) in enumerate(marks):
                assert abs(site[2*k]-site[2*k+1])==gap+1
        output[arm]=sites
    return ordinary,output

def check_packet(tag,rec,book,roots,all_tapes,rate=None,namespace='density'):
    p=int(tag[2:4])
    seed=(tag[:2],p,rec['trial'])
    if rate is not None:seed=(namespace,)+seed
    assert rec['roots']==roots[9*p:9*p+9]
    signs=[draw(*seed,'cluster',j).randrange(2) for j in range(3)]
    assert signs==rec['signs']
    names=rec['names']
    banks=rec['banks']
    assert sorted([66,*names.values(),*chain.from_iterable(banks.values())])==list(range(83))
    available=[i for i in TRAIN if rec['plans'][i]['marks']]
    draw(*seed,'damage').shuffle(available)
    damage={str(i):draw(*seed,'damage',i).randrange(2*len(rec['plans'][i]['marks']))
            for i in available[:2]+list(TEST) if rec['plans'][i]['marks']}
    assert damage==rec['damage']
    for i,(r,l,h) in enumerate(rec['roots']):
        mark_rng=None
        if rate is not None:
            events=draw(*seed,i,'marks','events')
            content=draw(*seed,i,'marks','content')
            class Marker:
                def random(self):return .30*events.random()/(rate/20)
                def randrange(self,*args):return content.randrange(*args)
            mark_rng=Marker()
        ordinary,sites=edits(book[r][l:h],WIDTH[i],rec['plans'][i],seed,i,i in TEST and signs[TEST.index(i)//2],mark_rng)
        for mode,meta in rec['meta'].items():
            counter=Counter(meta['phases'][i])
            encoded=[]
            for x in ordinary:
                encoded.append(banks[x][counter[x]%len(banks[x])])
                counter[x]+=1
            for profile in ('clean','omit'):
                census=None
                for arm,locs in sites.items():
                    special={pos:(meta['replacement'][str(i)] if profile=='omit' and damage.get(str(i))==k
                                  else names[x]) for pos,x,k in locs}
                    stream=iter(encoded)
                    body=[66]+[special[j] if j in special else next(stream) for j in range(1,WIDTH[i])]
                    observed=all_tapes[tag,mode,profile,arm][i]
                    assert body==observed and next(stream,None) is None
                    assert all(x!=y for x,y in zip(body,body[1:]))
                    if census is None:census=Counter(body)
                    assert Counter(body)==census
                    if arm=='plant':protected=body[:24]
                    assert protected==body[:24]

def counts(t,a,b):
    # Literal projected positions, independently of training procedure.
    pa=[i for i,x in enumerate(t) if x in a]
    pb=[i for i,x in enumerate(t) if x in b]
    d=[q-p for p in pa for q in pb]
    return [sum(2<=x<=4 for x in d),sum(-4<=x<=-2 for x in d)]

def check_fit(tapes,obs):
    a,b=obs['roles'][:3],obs['roles'][3:]
    if obs['admit']:
        totals=matched=0
        for i in TRAIN:
            body=tapes[i][24:]
            loc=paired_ends(body)
            dp=endpoints_dp(body,loc,a,b)
            x,y=[sorted(p for c in role for p in loc[c]) for role in [a,b]]
            assert longest_disjoint(x,y)==dp
            totals+=len(x)+len(y);matched+=dp
        assert matched==obs['matched'] and totals-2*matched==obs['unused']
    pairs=[[counts(x,a,b) for x in (tapes[i][24:],tapes[i][24:][::-1])] for i in TEST]
    assert [t[0] for t in pairs]==obs['fr']
    assert all(f==r[::-1] for f,r in pairs)
    def score(bits):
        return sum(x[bit][0]-x[bit][1] for x,bit in zip(pairs,bits))
    d=score([0]*6)
    assert sum(score(s)>=d for s in product((0,1),repeat=6))==obs['p']
    assert sum(score([v for x in s for v in [x,x]])>=d for s in product((0,1),repeat=3))==obs['g']
    assert obs['call']==(obs['p']<=3 and sum(map(sum,obs['fr']))>=12 and sum(f>r for f,r in obs['fr'])>=2)

def main():
    start=time.monotonic()
    seal=load(R/'seal.json')
    assert seal['inputs']==sha(G/'flat.json') and seal['outputs']==sha(G/'fits.json')
    flat=load(G/'flat.json')
    fits=load(G/'fits.json')
    key=load(G/'key.json')
    tapes=dict(zip(map(tuple,key['index']),flat))
    assert len(tapes)==1440
    for book in ['EN','FI','GR']:
        w,roots=read(book)
        for tag,rec in key['records'].items():
            if tag[:2]==book:check_packet(tag,rec,w,roots,tapes)
        print(book,time.monotonic()-start,flush=True)
    again=load(G/'second.json')
    assert len(again)==len(fits)==len(flat)
    for i,(t,row,check) in enumerate(zip(flat,fits,again)):
        assert set(chain.from_iterable(t))==set(range(83))
        detail=[row[0]]
        for fit in row[1:]:
            detail.extend([fit['menu'],fit['admit'],fit['matched'],fit['unused'],*fit['roles']])
            check_fit(t,fit)
        assert detail==check,(i,detail,check)
    (R/'verify.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,panels=len(tapes)*9,
                                      selections=len(fits)*2,sealed=seal['outputs']))+'\n')
if __name__=='__main__':main()
