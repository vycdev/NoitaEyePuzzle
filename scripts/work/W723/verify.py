"""Reconstruct genuine banks, plant legal pools and replay any exact boundaries."""
import itertools
import json
import re
import subprocess
import sys
import time
import unicodedata
from collections import Counter
from pathlib import Path
from boundary import GEN,OUT,P,G,S,H,save,terminals

sys.path.insert(0,str(Path('scripts/work/W695').resolve()))
import rewind as w
from rewind import ph,sc,sha

assert P==w.P and G==w.G and S==w.S


def bank(seed,c,a,limit,schedule=None):
    # Literal card shuffles with the duplicate test inside the loop.
    x=seed
    seen=set()
    rows=[]
    trace=[]
    used=0
    while len(rows)<a:
        start=x
        cards=list(range(83))
        reader=0
        for i in range(82,82-c,-1):
            if used>=limit:
                return None
            x=ph.step(x)
            used+=1
            q,r=divmod(i*x,P)
            j=q+int(2*r>P)
            cards[i],cards[j]=cards[j],cards[i]
            if j==0 and i and not reader:
                reader=i
                assert cards[i]==0
                if reader in seen:
                    if schedule is not None:
                        for _ in range(schedule[82-i]-(83-i)):
                            if used>=limit:
                                return None
                            x=ph.step(x)
                            used+=1
                    trace.append(('abort',reader,used))
                    break
        else:
            assert reader==cards.index(0)
            inv=bytes(cards.index(v) for v in range(83))
            raw,end=sc.fy(start)
            assert x==end*pow(G,c-82,P)%P
            assert inv==sc.inverse(raw) and inv[0]==reader
            if reader==0:
                trace.append(('zero',0,used))
                continue
            assert reader not in seen
            seen.add(reader)
            rows.append(inv)
            trace.append(('keep',reader,used))
    assert x==seed*pow(G,used,P)%P
    return x,rows,trace


def regenerate(t,c,a,d,schedule=None):
    seed=t*pow(G,-d,P)%P
    end,rows,trace=bank(seed,c,a,d,schedule)
    assert end==t and trace[-1][-1]==d and len(rows)==a
    # Second route, forward stream, inverse rows by reverse exchanges.
    x=seed
    cursor=0
    verified=[]
    seen=set()
    for op,r,stop in trace:
        y=x
        steps=[]
        for i in range(82,82-c,-1):
            y=G*y%P
            steps.append((i,(i*y+P//2)//P))
        q=ph.apply(reversed(steps))
        assert q[0]==r
        if r in seen:
            assert op=='abort' and stop-cursor==(83-r if schedule is None else schedule[82-r])
        else:
            assert stop-cursor==c
            if r:
                verified.append(q)
                seen.add(r)
                assert op=='keep'
            else:
                assert op=='zero'
        x=x*pow(G,stop-cursor,P)%P
        cursor=stop
    assert verified==rows and x==t
    assert ph.deal(x)['D']==sc.fy(t)[0]
    return rows,dict(seed=seed,cost=c,size=a,d=d,end=x,proposals=len(trace),
                     zeros=sum(z[0]=='zero' for z in trace),first=trace[0],
                     last_abort=sum(z[:2]==('abort',1) for z in trace),
                     ordered=sha(b''.join(rows)),unordered=sha(b''.join(sorted(rows))))


def check_pairs(packets):
    return json.loads(subprocess.check_output([sys.executable,'-B',Path(__file__).with_name('pairs.py')],
                                              input=json.dumps(packets),text=True))


def plant_seed(rng,c,a):
    # Require at least one leading zero rejection and a last-swap abort.
    for k in range(100000):
        seed=rng.randrange(1,P)
        if sc.fy(seed)[0][0]!=0:
            continue
        v=bank(seed,c,a,H)
        if v is None or not any(z[:2]==('abort',1) for z in v[2]):
            continue
        t,rows,trace=v
        d=trace[-1][-1]
        assert trace[0]==('zero',0,c)
        checked,receipt=regenerate(t,c,a,d)
        assert rows==checked
        receipt['attempts']=k+1
        # Both leading-zero cuts must be counted by the production scan.
        return rows,receipt
    raise AssertionError('missing planted witness')


def books():
    for path,alphabet in zip(w.BOOK_PATHS,sc.BOOKS[::2]):
        raw=unicodedata.normalize('NFC',path.read_text()).upper()
        text=re.sub('[^'+alphabet[:-1]+']+',' ',raw).strip()
        yield alphabet,bytes(alphabet.index(x) for x in text)


def planted(rng):
    packets={}
    banks=[]
    counts=Counter()
    for c,a in itertools.product((82,83),(74,82)):
        rows,meta=plant_seed(rng,c,a)
        banks.append(meta)
        for alphabet,text in books():
            size=len(alphabet)
            for rule,deck,f in itertools.product(('cycle','fresh'),ph.deal(meta['end']),(1,3)):
                B=ph.deal(meta['end'])[deck]
                order=list(range(a))
                rng.shuffle(order)
                groups=[order[i::size] for i in range(size)]
                lines=[]
                for panel,n in enumerate(sc.LENS):
                    offset=rng.randrange(len(text)-(n-f)+1)
                    plain=text[offset:offset+n-f]
                    cycle_order=groups[:]
                    pool=[[] for _ in groups]
                    if rule=='cycle':
                        for j,g in enumerate(groups):
                            phase=rng.randrange(len(g))
                            cycle_order[j]=g[phase:]+g[:phase]
                    stream=[]
                    for v in plain:
                        if not pool[v]:
                            pool[v]=cycle_order[v][:]
                            if rule=='fresh':
                                rng.shuffle(pool[v])
                        stream.append(pool[v].pop(0))
                    seq=bytes(stream)
                    wire=bytes([B[74+panel],66,5][:f])+ph.encrypt(B,rows,seq)
                    assert w.decode(B,rows,wire,f)==(seq,None)
                    bad=wire[:f+1]+wire[f:f+1]+wire[f+2:]
                    assert w.decode(B,rows,bad,f)==(seq[:1],[f+1,wire[f],0])
                    lines.append(seq.hex())
                    counts['panels']+=1
                    counts['corrupt']+=1
                    counts['letters']+=len(seq)
                packets[f'{c}-{a}-{size}-{rule}-{deck}-{f}']=[lines,a,[rule,groups]]
    # Deliberately impossible controls, all pairs fail in the first panel.
    for a in (74,82):
        packets[f'bad-{a}']=[[(bytes(x for j in range(a) for x in (j,j)).hex())]*9,a,None]
    results=check_pairs(packets)
    for a in (74,82):
        assert all(v['lower']==a for v in results[f'bad-{a}'].values())
    for key,(lines,n,pools) in packets.items():
        counts['pairs']+=n*(n-1)//2
        if pools:
            rule,groups=pools
            counts['inside']+=sum(len(g)*(len(g)-1)//2 for g in groups)
            counts[rule]+=1
    raw=subprocess.check_output([GEN/'scan'],input=' '.join(str(v['end']) for v in banks)+'\n',text=True)
    for k,v in enumerate(banks):
        seq=list(map(int,raw.splitlines()[2+2*k+v['cost']-82].split()[1:]))
        assert seq[:2]==[v['end'],v['cost']]
        ds=seq[9:]
        if v['size']==82:
            ds=ds[1+ds[0]:]
        hits=ds[1:ds[0]+1]
        assert v['d'] in hits and v['d']-v['cost'] in hits
        v['starts']=len(hits)
    return dict(banks=banks,counts=counts,stats=results)


def openings(lines,f):
    evidence=Counter()
    for i,j in itertools.combinations(range(9),2):
        target=24 if j<3 else 20 if i>=6 else 9 if i>=4 and i!=5 and j!=5 else 5 if i>=3 else 2
        expected=target-(f-1)
        n=min(len(lines[i]),len(lines[j]))
        actual=next((k for k in range(n) if lines[i][k]!=lines[j][k]),n)
        assert actual==min(expected,n)
        evidence[target]+=1
    return evidence


def inputs():
    decks,data=w.inputs()
    assert ph.swap_tape(S,9)[1]==1465118639
    assert ph.swap_tape(S,82)[1]==278659395
    assert all(v[1:3]==bytes([66,5]) for v in data)
    return decks,data,openings([v[1:] for v in data],1)


def trial(rows,B,data,f):
    codes=[]
    errors={}
    for label,msg in zip(w.NAMES,data):
        p,err=w.decode(B,rows,msg,f)
        codes.append(p)
        if err:
            errors[label]=err
    openings(codes,f)
    return [v.hex() for v in codes],errors


def main():
    before=time.perf_counter()
    _,rng=terminals()
    ctrl=planted(rng)
    print(ctrl['counts'],ctrl['banks'],flush=True)
    middle=time.perf_counter()
    decks,data,op=inputs()
    boundary=json.loads((OUT/'boundary.json').read_text())
    complete={}
    trials={}
    witnesses=[]
    for rec in boundary['records']:
        for a in (74,82):
            c=rec['cost']
            t=rec['terminal']
            for d in rec[f'hits{a}']:
                rows,meta=regenerate(t,c,a,d)
                witnesses.append(meta)
                if t!=S:
                    continue
                assert ph.deal(meta['end'],True)==decks
                for deck,f in itertools.product(decks,(1,3)):
                    key=f'{c}-{a}-{d}-{deck}-{f}'
                    lines,errors=trial(rows,decks[deck],data,f)
                    trials[key]=dict(lines=lines,errors=errors)
                    if not errors:
                        complete[key]=[lines,a,None]
    stats=check_pairs(complete)
    files=[Path('data/derived/messages.json'),Path('data/derived/trigrams.csv'),
           Path('results/work/W671/deck.json')]+w.BOOK_PATHS
    pins={str(p.relative_to(w.ROOT) if p.is_absolute() else p):sha(p.read_bytes()) for p in files}
    info=dict(inputs=pins,openings=op,
              decks={k:v.hex() for k,v in decks.items()},witnesses=witnesses,
              trials=trials,stats=stats,seconds=[middle-before,time.perf_counter()-middle])
    print(len(witnesses),len(trials),len(stats),op,info['seconds'])
    save('controls',ctrl)
    save('replay',info)


if __name__=='__main__':
    main()
