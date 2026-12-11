"""Generate W467 flat inputs. Reconstruct prior reservations from public sources only."""
import sys, time, json, hashlib, re, unicodedata
from pathlib import Path
from collections import Counter
from itertools import chain
from fractions import Fraction
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'W445'))
import make_tapes as m
from coverage_tapes import earliest_packing
from homophone_tapes import allocate, emit
from coverage_check import optimal_pack
from replay import words_from_public_book, independent_roots

G=Path('generated/work_W467')
R=Path('results/work/W467')
TRAIN=(0,3,6)
TEST=(1,2,4,5,7,8)
ARMS=('plant','order','phase','proxy','cluster')
def rng(*keys):
    return m.rng_for('20261211:W467',*keys)
def dump(path,x):
    path.write_text(json.dumps(x,separators=(',',':'),sort_keys=True)+'\n')

def prior(book,w):
    old=m.sample_envelopes(w,m.w409_rng('roots',book),144)
    assert old==independent_roots(w,m.w409_rng('roots',book),144)
    used=[]
    wide=tuple(n*2 for n in m.LENGTHS+m.LENGTHS[:3])
    for name,caps,size in [('main',m.LENGTHS,272),('exposure',wide,273),
                           ('omission',wide,273),('ordinal',m.LENGTHS,137)]:
        seed='20261209:W445:'+name
        reserved=old+(main if name=='exposure' else used)
        roots=m.sample_envelopes(w,m.rng_for(seed,'roots',book),24*len(caps),reserved,letters=size)
        assert roots==independent_roots(w,m.rng_for(seed,'roots',book),24*len(caps),reserved,letters=size)
        if name=='main': main=roots
        for j,(r,l,h) in enumerate(roots):
            p,i=divmod(j,len(caps))
            words,_=m.body_plan(w[r][l:h],caps[i],m.rng_for(seed,'marks',book,p,i))
            used.append([r,l,l+len(words)])
    return old+used

def sources(book):
    if book=='GR':
        path=Path('data/raw/gutenberg_45046_finnish.txt')
        s=path.read_text().split('\n1.\n',1)[1].split('*** END OF')[0]
        words=re.findall(r'[^\W\d_]+',unicodedata.normalize('NFC',s).upper())
        w={i:[] for i in range(17,51)}
        w[17]=words
        pin=m.digest(path)
        old=[]
    else:
        w,pin=m.load_words(book)
        assert (w,pin)==words_from_public_book(book)
        old=prior(book,w)
    roots=earliest_packing(w,old,136)
    assert len(roots)==optimal_pack(w,old,136)
    capacity=len(roots)
    if capacity<216:
        extra={i:w.get(i-16,[]) if i<33 else [] for i in range(17,51)}
        extra_roots=[[r-16,l,h] for r,l,h in earliest_packing(extra,[],136)]
        rng(book,'extra').shuffle(extra_roots)
        roots.extend(extra_roots[:216-capacity])
    assert len(roots)>=216
    rng(book,'roots').shuffle(roots)
    return w,roots[:216],dict(capacity=capacity,pin=pin,supplement=max(0,216-capacity))

def plan(env,n,draw,coin):
    words,marks=m.body_plan(env,n-1,draw('marks'))
    dec,capacity=m.make_decoys(words,marks,draw('decoys'))
    slots=m.phase_slots(words)
    if len(slots)<2: return None
    rot=draw('phase').randrange(1,len(slots))
    shift=dict(zip(slots,slots[rot:]+slots[:rot]))
    occupied={(i,j) for i,j,_ in dec}
    pool=[(i,j) for i in slots for j in range(1,len(words[i])) if (i,j) not in occupied]
    if len(pool)<len(marks): return None
    proxy=draw('proxy')
    inside=proxy.sample(pool,len(marks))
    ends=proxy.sample(slots,len(marks))
    flips=draw('order')
    edits={a:[] for a in ARMS}
    for k,(i,d,a,b) in enumerate(marks):
        left=(i,len(words[i])-d)
        right=(i,len(words[i]))
        for arm in ARMS:
            u,v=left,right
            if arm=='proxy': u,v=inside[k],(ends[k],len(words[ends[k]]))
            if arm=='phase': v=(shift[i],len(words[shift[i]]))
            swapped=(arm=='order' and flips.randrange(2)) or (arm=='cluster' and coin)
            edits[arm].extend([v,u] if swapped else [u,v])
    tail=n-1-sum(map(len,words))-4*len(marks)
    ordinary=''.join(env)[:n-1-4*len(marks)]
    sites={}
    for arm,pairs in edits.items():
        labels=[x for mark in marks for x in mark[2:]]
        events=[(i,j,x,k) for k,((i,j),x) in enumerate(zip(pairs,labels))]
        events.extend((i,j,x,-1) for i,j,x in dec)
        offsets=[sum(map(len,words[:i])) for i in range(len(words))]
        sites[arm]=[(1+offsets[i]+j+t,x,k) for t,(i,j,x,k) in enumerate(sorted(events))]
    return ordinary,dict(words=len(words),tail=tail,marks=marks,dec=dec,sites=sites,
                        overflow=capacity<len(dec),shift=rot)

def chart_for(ordinary,draw):
    total=Counter(''.join(ordinary))
    maxima={c:max(s.count(c) for s in ordinary) for c in sorted(total)}
    sizes={c:1+int(any(c+c in s for s in ordinary)) for c in maxima}
    while sum(sizes.values())<70:
        c=max((c for c in sizes if sizes[c]<maxima[c]),key=lambda c:Fraction(total[c],sizes[c]+1))
        sizes[c]+=1
    assert sum(sizes.values())==70
    names=dict(zip(m.TAGS,draw('tags').sample([x for x in range(83) if x!=66],12)))
    # W445 allocate reserves twelve. Replace the frame slot by a dummy letter.
    banks=allocate(names,dict(sizes,FRAME=1),draw('chart'))
    spare=banks.pop('FRAME')[0]
    for v in banks.values():
        if 66 in v: v[v.index(66)]=spare
    return names,banks

def attempt(envs,*key,shared=None,stream=rng):
    def draw(*parts): return stream(*key,*parts)
    signs=[draw('cluster',j).randrange(2) for j in range(3)]
    rows=[plan(env,n,lambda x:draw(i,x),i in TEST and signs[TEST.index(i)//2])
          for i,(env,n) in enumerate(zip(envs,m.LENGTHS))]
    if None in rows: return 'slots'
    ordinary,plans=zip(*rows)
    count=Counter(x for row in plans for mark in row['marks'] for x in mark[2:])
    if len(count)<6:return 'tags'
    names,banks=shared or chart_for(ordinary,draw)
    ids={c:i for i,c in enumerate(banks)}
    raw=[[ids[c] for c in s] for s in ordinary]
    avail=[i for i in TRAIN if plans[i]['marks']]
    draw('damage').shuffle(avail)
    if len(avail)<2:return 'dose'
    damage={}
    for i in avail[:2]+list(TEST):
        if plans[i]['marks']:
            damage[i]=draw('damage',i).randrange(2*len(plans[i]['marks']))
            x=plans[i]['marks'][damage[i]//2][2+damage[i]%2]
            count[x]-=1
    if min(count.values())<1:return 'loss'
    out={}
    meta={}
    for mode in ('reset','stagger'):
        for t in range(128):
            gen=draw('phase',mode,t)
            phases=[{c:gen.randrange(len(v)) if mode=='stagger' else 0 for c,v in banks.items()} for _ in raw]
            encoded=[emit(s,ids,banks,p) for s,p in zip(raw,phases)]
            if len(set(chain.from_iterable(encoded)))==70:break
            if mode=='reset':raise AssertionError
        else:return 'stagger'
        replacement={}
        for arm in ARMS:
            clean=[]
            for row,seq in zip(plans,encoded):
                body=[66]+seq
                for pos,x,k in row['sites'][arm]:body.insert(pos,names[x])
                clean.append(body)
            out[mode,'clean',arm]=clean
        for i,k in damage.items():
            allowed=set(chain.from_iterable(banks.values()))
            for arm in ARMS:
                pos,= [p for p,x,j in plans[i]['sites'][arm] if j==k]
                body=out[mode,'clean',arm][i]
                allowed.difference_update(body[pos-1:pos+2])
            replacement[i]=draw('replace',i,mode).choice(sorted(allowed))
        for arm in ARMS:
            altered=[b[:] for b in out[mode,'clean',arm]]
            for i,k in damage.items():
                pos,=[p for p,x,j in plans[i]['sites'][arm] if j==k]
                altered[i][pos]=replacement[i]
            out[mode,'omit',arm]=altered
        meta[mode]=dict(phases=phases,replacement=replacement,phase_trial=t)
    for tapes in out.values():
        assert list(map(len,tapes))==list(m.LENGTHS)
        assert set(chain.from_iterable(tapes))==set(range(83))
        assert all(b[0]==66 and all(a!=c for a,c in zip(b,b[1:])) for b in tapes)
    return out,dict(names=names,banks=banks,plans=plans,damage=damage,meta=meta,signs=signs)

def main():
    start=time.monotonic()
    tickets=[]
    provenance={}
    info={}
    for book in ('EN','FI','GR'):
        w,roots,stats=sources(book)
        print(book,stats,flush=True)
        fails=Counter()
        for p in range(24):
            block=roots[9*p:9*p+9]
            envs=[w[r][lo:hi] for r,lo,hi in block]
            for t in range(128):
                case=attempt(envs,book,p,t)
                if isinstance(case,str):
                    fails[case]+=1
                    continue
                tapes,record=case
                tag=f'{book}{p:02}'
                provenance[tag]=dict(record,trial=t,roots=block)
                tickets.extend(((tag,*k),v) for k,v in tapes.items())
                break
            else:print('CAP',book,p)
        info[book]=dict(stats,rejected=fails)
    rng('tickets').shuffle(tickets)
    dump(G/'flat.json',[v for k,v in tickets])
    dump(G/'key.json',dict(records=provenance,index=[k for k,v in tickets]))
    dump(R/'draw.json',dict(info=info,packets=len(provenance),seconds=time.monotonic()-start))
    print((R/'draw.json').read_text())
if __name__=='__main__':main()
