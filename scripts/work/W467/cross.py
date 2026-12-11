"""Cross low and high exposure on disjoint reservations with constant naming."""
from density import *
from itertools import product

def third(book):
    w,original,_=sources(book)
    old=prior(book,w) if book!='GR' else []
    bank=earliest_packing(w,old,136)
    rng(book,'roots').shuffle(bank)
    assert bank[:216]==original
    remain=bank[216:]
    rng('density',book,'roots').shuffle(remain)
    if len(remain)<432:
        extra={i:w.get(i-16,[]) if i<33 else [] for i in range(17,51)}
        new=[[r-16,l,h] for r,l,h in earliest_packing(extra,[],136)]
        rng('density',book,'extra').shuffle(new)
        remain.extend(new)
    assert remain[:216]==m.load(R/'rates.json')['roots'][book]
    assert len(remain)>=432
    return w,remain[216:432]

def paired(envs,book,p,trial):
    base=('cross',book,p,trial)
    words={}
    for rate in (6,11):
        words[rate]=[]
        for i,(env,n) in enumerate(zip(envs,m.LENGTHS)):
            raw,marks=m.body_plan(env,n-1,Mixed((*base,i,'marks'),rate))
            words[rate].append(''.join(env)[:n-1-4*len(marks)])
    core=[min(x,y,key=len) for x,y in zip(words[6],words[11])]
    letters=set(''.join(core))
    if any(set(''.join(v))-letters for v in words.values()):return 'letter'
    shared=chart_for(core,lambda *keys:rng(*base,*keys))
    if any(c+c in s for s in words[6]+words[11] for c,v in shared[1].items() if len(v)==1):
        return 'double'
    def mixed(*parts):
        if parts[-1]=='marks':return Mixed(parts,rate)
        return rng(*parts)
    copies={}
    records={}
    for rate in (6,11):
        case=attempt(envs,*base,shared=shared,stream=mixed)
        if isinstance(case,str):return case
        copies[rate],records[rate]=case
    out=[]
    for a,b in product([6,11],repeat=2):
        for (mode,prof,arm),seq in copies[a].items():
            test=copies[b][mode,prof,arm]
            assert all(x[:24]==y[:24] for x,y in zip(seq,test))
            mix=[x if i in TRAIN else y for i,(x,y) in enumerate(zip(seq,test))]
            if len(set(chain.from_iterable(mix)))!=83:return 'coverage'
            out.append(((f'{book}{p:02}',a,b,mode,prof,arm),mix))
    return out,records

def generate_cross():
    start=time.monotonic()
    keys={}
    cards=[]
    info={}
    for book in ['EN','FI','GR']:
        w,roots=third(book)
        losses=Counter()
        for p in range(24):
            block=roots[9*p:9*p+9]
            envs=[w[r][lo:hi] for r,lo,hi in block]
            for t in range(128):
                case=paired(envs,book,p,t)
                if isinstance(case,str):
                    losses[case]+=1
                    continue
                out,records=case
                keys[f'{book}{p:02}']={k:dict(v,trial=t,roots=block) for k,v in records.items()}
                cards.extend(out)
                break
            else:losses['cap']+=1
        print(book,losses,flush=True)
        info[book]=dict(losses=losses,roots=roots)
    rng('cross','tickets').shuffle(cards)
    dump(G/'cross.json',[t for label,t in cards])
    dump(G/'cross_key.json',dict(records=keys,index=[label for label,t in cards]))
    dump(R/'cross_draw.json',dict(info=info,packets=len(keys),seconds=time.monotonic()-start))

def run_cross(binary):
    start=time.monotonic()
    inp=G/'cross.json'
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
            if i%500==0:print(binary,i,time.monotonic()-start,flush=True)
        proc.stdin.close()
        assert proc.wait()==0
    out=G/f'cross_{binary}.json'
    dump(out,rows)
    dump(R/f'cross_{binary}.json',dict(sha=sha(out),input=sha(inp),seconds=time.monotonic()-start,
                                       distinct=learn.cache_info().misses))
if __name__=='__main__':
    if sys.argv[1]=='generate':generate_cross()
    else:run_cross(sys.argv[1])
