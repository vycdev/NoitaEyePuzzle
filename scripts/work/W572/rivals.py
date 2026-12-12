"""Enumerate visible maps and their possible suffixes modulo new glyph names."""
from collections import Counter,defaultdict
from itertools import combinations
from time import process_time
from unittest.mock import patch
from trial import G,R,read,write,utc
from checks import incidence,contradiction,swap,width,test,verdict,backward,faster
from schedule import forward_wire
from audit import apply_key
from packets import frame_ok
import maps

def neighborhood(offers):
    seen=set(offers)
    yield from offers
    for m in offers:
        for i,j in combinations(range(83),2):
            other=tuple(swap(m,i,j))
            if other not in seen and 8<=width(other)<=16:
                seen.add(other)
                yield other

def extensions(m,partial,old,new):
    chosen={t:partial[t] for t in old}
    occupied=set(chosen.values())
    def visit(remaining):
        slots=[s for s in range(1,83) if m[s]!=82 and s not in occupied and
                s-1 not in occupied and (s+1)%83 not in occupied]
        fill=[]
        for s in slots:
            if not fill or s>fill[-1]+1: fill.append(s)
        if len(occupied)+len(fill)<27: return
        if not remaining:
            extra=iter(fill)
            yield [chosen[t] if t in chosen else next(extra) for t in range(27)]
            return
        t=remaining[0]
        for s in slots:
            chosen[t]=s
            occupied.add(s)
            yield from visit(remaining[1:])
            occupied.remove(s)
            del chosen[t]
    yield from visit(sorted(new-old))

def named(w,plain):
    names=list(dict.fromkeys(t for row in plain for t in row[:36] if t!=26))
    sites=dict(zip(names,w['sites']))
    sites[26]=0
    rest=iter(sorted(set(w['sites'])-set(sites.values())))
    return [sites[t] if t in sites else next(rest) for t in range(27)]

def run(i,row,plain,deadline,menu=None):
    start=process_time()
    pair=row['pair']
    p=read(G/'tapes'/pair/'packet.json')
    full=read(G/'filter'/pair/'in.json')[0]['plant']['crib']
    short=dict(crib=[r[:30] for r in full],glyphs=p['glyphs'])
    old,new=[{t for r in text for t in r} for text in (short['crib'],full)]
    assert 26 in old
    edges=incidence(short)
    offers=list(map(tuple,row['offers']))
    outcomes=defaultdict(dict)
    counts=Counter()
    feasible=[]
    def tick():
        if process_time()>=deadline: raise TimeoutError
    with patch.object(maps,'components',faster()):
        for m in (neighborhood(offers) if menu is None else menu):
            tick()
            counts['candidates']+=1
            if contradiction(edges,m):
                assert m not in offers
                counts['forced_reject']+=1
                continue
            event=dict(move=list(m),witness_sites=list(range(27)))
            observed=set()
            for partial in maps.maps(short,event):
                tick()
                key=tuple(partial[t] for t in sorted(old))
                assert key not in observed
                observed.add(key)
                counts['maps30']+=1
                # New token sites do not affect earlier positions or advances.
                prefix=apply_key(list(range(83)),m,partial,short['crib'])
                fixed={}
                for path,wire in zip(prefix,short['glyphs']):
                    for x,g in zip(path,wire): assert fixed.setdefault(x,g)==g
                assert len(set(fixed.values()))==len(fixed)
                unused=sorted(set(range(83))-set(fixed.values()))
                for sites in extensions(m,partial,old,new):
                    tick()
                    left=iter(unused)
                    table=fixed.copy()
                    paths=forward_wire(list(range(83)),m,sites,full)
                    for path in paths:
                        for x in path[30:]:
                            if x not in table: table[x]=next(left)
                    deck=[table[x] if x in table else next(left) for x in range(83)]
                    sig=tuple(deck[x] for path in paths for x in path[30:])
                    counts['visible36']+=1
                    if m in outcomes[sig]: continue
                    w=dict(deck=deck,sites=sites)
                    wire=[r+list(sig[6*j:6*j+6]) for j,r in enumerate(short['glyphs'])]
                    assert forward_wire(deck,m,sites,full)==wire
                    backward(dict(crib=full,glyphs=wire),m,w)
                    outcomes[sig][m]=w
                    counts['incidences']+=1
                    if counts['incidences']>=100000: raise TimeoutError
            if observed:
                assert verdict(test(short,event))=='SAT'
                feasible.append(m)
            else: counts['graph_reject']+=1
    assert set(offers)<=set(feasible)
    counts['moves30']=len(feasible)
    counts['off_list']=len(feasible)-len(offers)
    counts['extensions']=len(outcomes)
    flags=[]
    for sig,keys in outcomes.items():
        tick()
        available=set(keys)&set(offers)
        missing=set(keys)-available
        counts['ambiguous']+=len(keys)>1
        counts['offer_tie']+=len(available)>1
        counts['no_offer']+=not available
        counts['singleton']+=len(available)==1
        if len(available)!=1 or not missing: continue
        selected=next(iter(available))
        nearby=any(sum(x!=y for x,y in zip(selected,m))==2 for m in missing)
        counts['false_possible']+=1
        counts['caught' if nearby else 'remote_only']+=1
        wire=[r+list(sig[6*j:6*j+6]) for j,r in enumerate(short['glyphs'])]
        packet=dict(crib=full,glyphs=wire)
        admissions=[]
        for m in sorted(set(offers)|missing):
            tick()
            result=test(packet,dict(move=list(m),witness_sites=list(range(27))))
            assert verdict(result)==('SAT' if m in keys else 'UNSAT')
            if m in keys:
                body=forward_wire(keys[m]['deck'],m,named(keys[m],plain),plain)
                assert [r[:36] for r in body]==wire
                admissions.append(dict(move=m,on_list=m==selected,frame=frame_ok(body)))
        flags.append(dict(sig=sig,nearby=nearby,admissions=admissions))
    write(G/f'reverse_{i}.json',dict(feasible=feasible,flags=flags,
        outcomes=[[sig,[feasible.index(m) for m in keys]] for sig,keys in outcomes.items()]))
    return dict(cpu=process_time()-start,counts=counts,flags=len(flags),new=len(new-old))

def main():
    start=process_time()
    scores=read(R/'scores.json')['rows']
    plains={str(a['group']):a['plain'] for a in read(G/'reveal.json')['answers'].values() if a['role']=='plant'}
    rows={}
    for i,r in sorted(scores.items(),key=lambda z:int(z[0])):
        path=G/f'reverse_{i}.json'
        if not path.exists():
            before=process_time()
            try:
                rows[i]=run(i,r,plains[i],min(before+(400 if i=='9' else 550),start+950))
            except TimeoutError:
                rows[i]=dict(status='UNKNOWN',cpu=process_time()-before)
        if path.exists():
            data=read(path)
            a=set(map(tuple,r['offers']))
            ms=list(map(tuple,data['feasible']))
            c=Counter()
            for _,indexes in data['outcomes']:
                n=sum(ms[j] in a for j in indexes)
                c['ambiguous']+=len(indexes)>1
                c['singleton']+=n==1
                c['none']+=n==0
                c['tie']+=n>1
                c['incidences']+=len(indexes)
                c['false']+=n==1 and len(indexes)>1
            assert c['false']==len(data['flags'])
            rows.setdefault(i,{})['recount']=dict(c,moves=len(ms),extensions=len(data['outcomes']),
                    caught=sum(f['nearby'] for f in data['flags']))
        print(utc(),i,rows[i],flush=True)
        write(R/'reversal.json',dict(utc=utc(),rows=rows,cpu=process_time()-start))

if __name__=='__main__': main()
