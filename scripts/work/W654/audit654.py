"""Reconstruct every support from individual deletions, using card positions."""
from collections import Counter
from itertools import combinations
from common654 import data, cpu, allmoves, save, digest, OUT, replace, restore
from distance654 import normalize, tail
from continuations import packet
import forward654, json

def read(name): return json.loads((OUT/(name+'.json')).read_text())

def literal(p,m,key):
    assert sorted(key['deck'])==sorted(m)==list(range(83))
    sites=key['sites']
    assert len(set(sites))==len(sites)==27 and sites[26]==0
    assert all(0<=x<83 and m[x]!=82 and (x+1)%83 not in sites for x in sites)
    inv=[m.index(x) for x in range(83)]
    actual=[]
    for row in p['crib']:
        pos=[key['deck'].index(g) for g in range(83)]
        emitted=[]
        for t in row:
            emitted.append(pos.index(sites[t]))
            pos=[(x-1)%83 for x in pos]
            if t==26: pos=[inv[x] for x in pos]
        actual.append(emitted)
    assert actual==p['glyphs']
    return digest(actual)

def deletions(a,b):
    return [js for js in combinations(range(len(a)),len(a)-len(b)) if [x for j,x in enumerate(a) if j not in js]==b]

def analyze(p,row,m):
    counts=Counter()
    hist=Counter()
    extras=[]
    old={x for r in p['crib'] for x in r[:30]}
    seen={}
    clean=normalize(tail(p),old)
    obs={}
    for i,js,hits in row['supports']:
        a=p['crib'][i]
        short=a[:js[0]]+a[js[0]+1:]
        assert js==[j for j in range(30,36) if a[:j]+a[j+1:]==short]
        opts=set()
        for x,g,t in hits:
            assert x==row['rank']
            b=restore(short,g,t)
            opts.add((g,t,tuple(b)))
            q=replace(p,i,b)
            if tail(q) not in seen:
                key=forward654.clean(q['crib'],p['glyphs'],m,27)
                seen[tail(q)]=literal(q,m,key)
        assert len(opts)==len(hits)
        for j in js:
            assert (j,a[j],tuple(a)) in opts
            assert (i,j) not in obs
            obs[i,j]=tuple(short)
            unknown={b for g,t,b in opts}
            known={b for g,t,b in opts if g==j}
            token={b for g,t,b in opts if t==a[j]}
            space={b for g,t,b in opts if (t==26)==(a[j]==26)}
            hist[len(known),len(unknown)]+=1
            counts['textAmb']+=len(unknown)>1
            counts['spaceDeletions']+=a[j]==26
            counts['spaceDelTextAmb']+=a[j]==26 and len(unknown)>1
            counts['gapOnlyAmb']+=len(unknown)==1 and len(opts)>1
            counts['spaceFlagTextAmb']+=len(space)>1
            counts['tokenTextAmb']+=len(token)>1
            counts['knownTextAmb']+=len(known)>1
            counts['additional']+=len(unknown-known)
            counts['affected']+=bool(unknown-known)
            for tag,group in [('known',known),('unknown',unknown)]:
                distinct={normalize(tail(replace(p,i,list(b))),old) for b in group}
                assert clean in distinct
                counts[tag+'PatternAmb']+=len(distinct)>1
                counts[tag+'SpacePathAmb']+=any(any((x==26)!=(y==26) for x,y in zip(a,b)) for b in group)
            for b in sorted(unknown-known):
                edits=[[z,u,v] for z,(u,v) in enumerate(zip(a,b)) if u!=v]
                extras.append([i,j,edits,sorted((g,t) for g,t,v in opts if v==b)])
    assert len(obs)==54 and len(set(seen.values()))==1
    counts['literalGrids']=len(seen)
    return dict(counts=counts,hist=sorted([*k,v] for k,v in hist.items()),extras=extras)

def run():
    start=cpu()
    grids=data()
    primary=read('primary')['grids']
    globalRows=read('global')['grids']
    omitted=read('omitted')['grids']
    rows=[]
    total=Counter()
    audit=[]
    for i,(p,r) in enumerate(grids,1):
        moves,_=allmoves(i,r)
        row=primary[i-1]
        assert digest(moves)==omitted[i-1]['moveHash'] and digest(r['offers'])==row['moveHash']
        assert all(not c and not hits for j,c,hits,t in omitted[i-1]['runs'])
        assert len(row['runs'])+len(omitted[i-1]['runs'])==len(moves)==len(globalRows[i-1]['runs'])
        assert all(z[1]!='UNKNOWN' for z in globalRows[i-1]['runs'])
        d=analyze(p,row,r['generator'])
        total.update(d['counts'])
        rows.append(d)
        for j,w in globalRows[i-1]['rivals'].items():
            text=[a[:] for a in p['crib']]
            for z,g,old,t in w['edits']:
                assert text[z][g]==old
                text[z][g]=t
            q=p|dict(crib=text)
            same=literal(q,moves[int(j)-1],w['key'])
            key=forward654.clean(p['crib'],p['glyphs'],r['generator'],27)
            assert literal(p,r['generator'],key)==same
            cuts=[]
            for z,(a,b,sub) in enumerate(zip(p['crib'],text,w['shared'])):
                if len(sub)==6:
                    assert sub==a[30:]==b[30:]
                    continue
                left=deletions(a[30:],sub)
                right=deletions(b[30:],sub)
                assert left and right
                cuts.append((z,left,right))
            assert sum(len(v[0]) for z,v,u in cuts)==w['minimum']
            audit.append(dict(pair=i,rank=j,originalKey=key,wireHash=same,cuts=cuts))
    for example in read('cross')['examples'].values():
        p,r=grids[1]
        moves,_=allmoves(2,r)
        a=packet(p,example['signature'])
        i=example['panel']
        b=replace(a,i,a['crib'][i][:30]+example['after'])
        assert literal(a,moves[example['x']-1],example['keyA'])==literal(b,moves[example['y']-1],example['keyB'])
    save('audit.json',dict(cpu=cpu()-start,counts=total,rows=rows,rivals=audit))
    print(total,cpu()-start)
if __name__=='__main__': run()
