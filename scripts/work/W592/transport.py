"""Independent reverse reads, arc consistency and full support projection."""
from collections import defaultdict, Counter
from itertools import chain
from time import process_time as cpu
import json
from pathlib import Path
from hashlib import sha256

R=Path('results/work/W592')
def load(name):
    return json.loads((R/name).read_text())
def save(name,value):
    (R/name).write_text(json.dumps(value,separators=(',',':'))+'\n')

def flat(rows):
    return list(chain.from_iterable(rows))

def trace(m,row,j,s):
    for token in reversed(row[:j]):
        if token==26: s=m[s]
        s=(s+1)%83
    return s

def tables(text,m):
    return [[bytes(trace(m,r,j,s) for s in range(83)) for j in range(len(r))] for r in text]

def capacity(used,ban):
    # DP for independent subset on path 1..82 after fixing 0.
    a=b=0
    for p in range(1,83):
        ok=p!=ban and p not in used and p-1 not in used and (p+1)%83 not in used
        a,b=b,max(b,a+int(ok))
    return len(used)+b

def fits(text,wire,m,tab,only_old=False):
    """No prefix components. Each binary constraint is a slot permutation."""
    old=set(t for r in text for t in r[:30])|{26}
    tokens=old if only_old else set(flat(text))|{26}
    ban=m.index(82)
    slots=set(range(83))
    domains={t:slots-{ban} for t in tokens}
    domains[26]&={0}
    edges=[]
    for r,glyphs in enumerate(wire):
        for j,g in enumerate(glyphs):
            domains[27+g]=slots.copy()
            edges.append((text[r][j],27+g,tab[r][j]))
    def visit(d):
        while True:
            changed=False
            for t,g,p in edges:
                allowed={s for s in d[t] if p[s] in d[g]}
                if not allowed: return
                if len(allowed)<len(d[t]):
                    d[t]=allowed
                    changed=True
                if len(allowed)<len(d[g]):
                    d[g]={p[s] for s in allowed}
                    changed=True
            if any(not v for v in d.values()): return
            site=[next(iter(v)) for t,v in d.items() if t<27 and len(v)==1]
            glyph=[next(iter(v)) for g,v in d.items() if g>=27 and len(v)==1]
            if len(set(site))!=len(site) or len(set(glyph))!=len(glyph): return
            if any((s+1)%83 in site for s in site): return
            forbidden={x%83 for s in site for x in (s-1,s,s+1)}
            used=set(glyph)
            for x,v in d.items():
                if len(v)>1:
                    w=v-(forbidden if x<27 else used)
                    if not w: return
                    if len(w)<len(v):
                        changed=True
                        d[x]=w
            if not changed: break
        if capacity(set(site),ban)<27: return
        todo=[t for t in old if len(d[t])>1]
        if todo:
            t=min(todo,key=lambda t:(len(d[t]),t))
            for s in sorted(d[t]): yield from visit(d|{t:{s}})
            return
        deck={next(iter(v)):g-27 for g,v in d.items() if g>=27}
        assert len(deck)==len(set(flat(wire)))
        sites={t:next(iter(d[t])) for t in old}
        def finish(ts):
            if not ts:
                yield sites.copy(),deck
                return
            t=ts[0]
            occupied=set(sites.values())
            for s in sorted(d[t]):
                if any((s+i)%83 in occupied for i in (-1,0,1)): continue
                sites[t]=s
                if capacity(occupied|{s},ban)>=27: yield from finish(ts[1:])
                del sites[t]
        yield from finish(sorted(tokens-old))
    yield from visit(domains)

def restrict(sig,cells,free):
    names={}
    out=bytearray()
    for c in cells:
        x=sig[c]
        if x in free:
            if x not in names: names[x]=free[len(names)]
            x=names[x]
        out.append(x)
    return bytes(out)

def support(text,wire,m,only_old=False):
    tab=tables(text,m)
    free=sorted(set(range(83))-set(flat(wire)))
    old=set(t for row in text for t in row[:30])|{26}
    held=[(t,tab[i][j]) for i,row in enumerate(text) for j,t in enumerate(row)
          if j>=30 and (not only_old or t in old)]
    records={}
    count=0
    for sites,deck in fits(text,wire,m,tab,only_old):
        names=deck.copy()
        result=bytearray()
        for t,perm in held:
            x=perm[sites[t]]
            if x not in names: names[x]=free[len(names)-len(deck)]
            result.append(names[x])
        records.setdefault(bytes(result),bytes(sites.get(t,255) for t in range(27)))
        count+=1
    assert records
    return records,count

def witness(text,wire,m,sites,cells,sig):
    sites=list(sites)
    occupied=set(sites)-{255}
    for t,p in enumerate(sites):
        if p==255:
            s=next(s for s in range(83) if m[s]!=82 and all((s+d)%83 not in occupied for d in (-1,0,1)))
            sites[t]=s
            occupied.add(s)
    cards={}
    obs={(i,j):g for i,r in enumerate(wire) for j,g in enumerate(r)}
    obs.update({(c//6,30+c%6):x for c,x in zip(cells,sig,strict=True)})
    for (i,j),g in obs.items():
        slot=trace(m,text[i],j,sites[text[i][j]])
        assert cards.setdefault(slot,g)==g
    assert len(cards)==len(set(cards.values()))
    spare=iter(sorted(set(range(83))-set(cards.values())))
    deck=[cards[p] if p in cards else next(spare) for p in range(83)]
    return dict(deck=deck,sites=sites)

def run(pair,text,wire,moves):
    from link import replay,sat
    start=cpu()
    free=sorted(set(range(83))-set(flat(wire)))
    old=set(t for r in text for t in r[:30])
    oc=[j for j,t in enumerate(flat([r[30:] for r in text])) if t in old]
    levels=[[i for i in range(54) if i%6<h] for h in range(7)]
    data=[]
    rows=[]
    previous=[]
    for i,m in enumerate(moves):
        if cpu()-start>900: raise TimeoutError
        records,count=support(text,wire,m)
        projected={restrict(s,oc,free) for s in records}
        previous.append(projected)
        data.append(records)
        rows.append(dict(fits=count,full=len(records),old=len(projected),
                         digest=sha256(b''.join(sorted(records))).hexdigest()))
    print(pair,'supports',sum(len(r) for r in data),cpu()-start,flush=True)
    if pair=='9':
        links=load('links.json')['rows']
        assert len(links)==768
        for r in links:
            x,y=previous[8+r['i']],previous[r['rank']-1]
            assert [len(x),len(y),len(x&y)]==r['projection'] and not x&y
    history=[]
    adverse=[]
    for cells in levels:
        masks={}
        for i,records in enumerate(data):
            if cpu()-start>900: raise TimeoutError
            for sig in records:
                key=restrict(sig,cells,free) if len(cells)<54 else sig
                masks[key]=masks.get(key,0)|(1<<i)
        summary=Counter(extensions=len(masks))
        first=None
        for key,mask in masks.items():
            n=mask.bit_count()
            o=(mask&255).bit_count()
            summary['incidences']+=n
            summary['ambiguous']+=int(n>1)
            summary['cross']+=int(n>o>0)
            summary['offer_tie']+=int(o>1)
            summary['singleton']+=int(o==1)
            summary['no_offer']+=int(o==0)
            if o==1 and n>1:
                summary['false_possible']+=1
                if first is None: first=key,mask
        history.append(dict(h=30+len(cells)//9,**summary))
        print(pair,history[-1],flush=True)
        if first:
            sig,mask=first
            indices=[(mask&255).bit_length()-1,mask.bit_length()-1]
            obs=[r+list(sig[j*len(cells)//9:(j+1)*len(cells)//9]) for j,r in enumerate(wire)]
            short=[r[:len(obs[0])] for r in text]
            proofs=[]
            for j in indices:
                full=next(s for s in data[j] if restrict(s,cells,free)==sig)
                w=witness(text,wire,moves[j],data[j][full],cells,sig)
                replay(short,wire,sig,moves[j],w)
                proofs.append(w)
            for j,m in enumerate(moves[:8]):
                w=sat(dict(crib=short,glyphs=obs),dict(move=m))
                assert bool(w)==(j==indices[0])
                if w: replay(short,wire,sig,m,w)
            adverse.append(dict(indices=indices,sig=list(sig),keys=proofs))
    if pair=='2':
        expected=json.loads(Path('results/work/W572/global_reverse.json').read_text())['rows']['2']['counts']
        assert all(history[-1].get(k,0)==expected[k] for k in
                   ('extensions','incidences','ambiguous','offer_tie','singleton','no_offer','false_possible'))
    save('census'+pair+'.json',dict(history=history,rows=rows,examples=adverse,cpu=cpu()-start))
    print(pair,cpu()-start,flush=True)

if __name__=='__main__':
    from link import inputs
    for i in ['9','2']:
        text,wire,offers,off=inputs(i)
        run(i,text,wire,offers+off)
