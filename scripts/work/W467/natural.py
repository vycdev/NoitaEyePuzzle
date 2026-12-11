"""Constrained ordinary-letter comparator. Uses same packet roots as W467."""
from score import send,hold
from draw import *
from itertools import combinations
import subprocess

def split(envs):
    rows=[]
    for env,n in zip(envs,m.LENGTHS):
        row=[]
        for word in env:
            start=len(row)
            for i,c in enumerate(word):
                row.append((c,(i==len(word)-1) if start>=24 else None))
        rows.append(row[:n-1])
    return rows

def available(row,letter,edge):
    # Earliest finishing placement of single cells with at least one intervening cell.
    best=[]
    for i,(c,kind) in enumerate(row):
        if c==letter and kind==edge and (not best or i>best[-1]+1):best.append(i)
    return best

def chart(rows):
    letters=sorted({c for row in rows for c,_ in row})
    return {(c,edge):[available(row,c,edge) for row in rows] for edge in (False,True) for c in letters}

def alias(rows,sites,rec,key):
    gen=rng('natural',*key)
    counts=[Counter(x for p,x,k in row['sites']['plant']) for row in rec['plans']]
    totals=Counter(c for row in rows for c,_ in row)
    opts={}
    for x in m.TAGS:
        opts[x]=[c for (c,edge),per in sites.items() if edge==(x in m.B)
                 and all(len(seq)>=cnt[x] for seq,cnt in zip(per,counts))
                 and totals[c]>sum(cnt[x] for cnt in counts)]
        gen.shuffle(opts[x])
    order=sorted(m.TAGS,key=lambda x:len(opts[x]))
    for group in [m.B,m.A+m.DA+m.DB]:
        for k in range(1,len(group)+1):
            for subset in combinations(group,k):
                union=set().union(*(opts[x] for x in subset))
                if len(union)<k:return None,dict(hall=subset,letters=sorted(union))
    assigned={}
    left=totals.copy()
    def solve(t):
        if t==len(order):return True
        x=order[t]
        demand=sum(cnt[x] for cnt in counts)
        for c in opts[x]:
            if left[c]<=demand:continue
            if any(y in assigned and assigned[y]==c and (y in m.B)==(x in m.B) for y in assigned):continue
            assigned[x]=c
            left[c]-=demand
            if solve(t+1):return True
            left[c]+=demand
            del assigned[x]
        return False
    if not solve(0):return None,dict(joint=True)
    by_body=[]
    ordinary=[]
    for i,row in enumerate(rows):
        special={}
        for x,c in assigned.items():
            dest=gen.sample(sites[c,x in m.B][i],counts[i][x])
            for j in dest:
                assert j not in special
                special[j]=x
        by_body.append(special)
        ordinary.append(''.join(c for j,(c,_) in enumerate(row) if j not in special))
    # Reuse pool sizes but keep the packet's special names.
    _,temp=chart_for(ordinary,lambda purpose:rng('natural',*key,purpose))
    free=sorted(set(range(83))-{66}-set(rec['names'].values()))
    gen.shuffle(free)
    banks={c:[free.pop() for _ in pool] for c,pool in temp.items()}
    encoded={}
    for mode in ('reset','stagger'):
        for t in range(128):
            seq=[]
            for body,row in enumerate(rows):
                off={c:gen.randrange(len(v)) if mode=='stagger' else 0 for c,v in banks.items()}
                tape=[66]
                for j,(c,kind) in enumerate(row):
                    if j in by_body[body]:
                        tape.append(rec['names'][by_body[body][j]])
                    else:
                        tape.append(banks[c][off[c]%len(banks[c])])
                        off[c]+=1
                seq.append(tape)
            if len(set(chain.from_iterable(seq)))==83:break
        else:return None,dict(phase=True)
        encoded[mode]=seq
        decode={z:c for c,v in banks.items() for z in v}
        decode.update({rec['names'][x]:c for x,c in assigned.items()})
        for i,(tape,row) in enumerate(zip(seq,rows)):
            assert len(tape)==m.LENGTHS[i] and all(x!=y for x,y in zip(tape,tape[1:]))
            assert [decode[z] for z in tape[1:]]==[c for c,e in row]
            for x,z in rec['names'].items():
                assert tape.count(z)==counts[i][x]
                assert all(row[j-1][1]==(x in m.B) and j>=25 for j,v in enumerate(tape) if v==z)
    return encoded,dict(assignment=assigned,banks=banks)

def generate():
    data=m.load(G/'key.json')
    witness={}
    cases=[]
    for book in ('EN','FI','GR'):
        w,_=m.load_words(book) if book!='GR' else (sources(book)[0],None)
        for tag,rec in data['records'].items():
            if tag[:2]!=book:continue
            envs=[w[r][lo:hi] for r,lo,hi in rec['roots']]
            rows=split(envs)
            sites=chart(rows)
            x,cert=alias(rows,sites,rec,(tag,'base'))
            witness[tag]=dict(base=cert)
            if x:
                for mode,t in x.items():cases.append(([tag,'base',mode,'natural'],t))
            misses=Counter()
            for trial in range(128):
                case=attempt(envs,'natural',tag,trial)
                if isinstance(case,str):
                    misses[case]+=1
                    continue
                tapes,fresh=case
                y,c=alias(rows,sites,fresh,(tag,trial))
                if not y:
                    misses[next(iter(c))]+=1
                    continue
                witness[tag].update(trial=trial,fresh=c,names=fresh['names'])
                for mode,t in y.items():
                    cases.append(([tag,'fresh',mode,'natural'],t))
                    cases.append(([tag,'fresh',mode,'plant'],tapes[mode,'clean','plant']))
                break
            witness[tag]['misses']=misses
        print(book,len(cases),flush=True)
    rng('natural','tickets').shuffle(cases)
    dump(G/'natural.json',[v for k,v in cases])
    dump(G/'placements.json',dict(index=[k for k,v in cases],witness=witness))
    dump(R/'placements.json',witness)

def run():
    start=time.monotonic()
    flat=m.load(G/'natural.json')
    results=[]
    for binary in ['check','fit']:
        rows=[]
        with subprocess.Popen([G/binary],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
            for t in flat:
                x=send(proc,[t[i][24:] for i in TRAIN])
                assert len(x)==21
                if x[0]>100000000:
                    rows.append([x[0],None])
                    continue
                rows.append([x[0],hold([t[i][24:] for i in TEST],x[1:11])])
            proc.stdin.close()
            assert proc.wait()==0
        if results:assert results==rows
        results=rows
        print(binary,len(rows),time.monotonic()-start,flush=True)
    dump(G/'natural_fits.json',results)
    dump(R/'natural_seal.json',dict(seconds=time.monotonic()-start,flat=m.digest(G/'natural.json'),
                                      scores=m.digest(G/'natural_fits.json')))
    key=m.load(G/'placements.json')
    summary={}
    for (tag,cohort,mode,arm),(_,fit) in zip(key['index'],results):
        row=summary.setdefault('.'.join([tag[:2],cohort,mode,arm]),Counter())
        row['n']+=1
        if fit is None:
            row['unknown']+=1
            continue
        row['calls']+=fit['call']
        row['admitted']+=fit['admit']>0
        if arm=='plant':
            names=key['witness'][tag]['names']
            ok=[set(fit['roles'][:3]),set(fit['roles'][3:])]==[{names[x] for x in r} for r in (m.A,m.B)]
            row['exact']+=ok
            row['supported']+=ok and fit['call']
    dump(R/'natural.json',summary)
    print(summary)
if __name__=='__main__':
    if sys.argv[1]=='generate':generate()
    else:run()
