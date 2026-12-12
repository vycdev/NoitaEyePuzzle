"""Run from repository root with python3 -B scripts/work/W565/screen.py."""
import csv
import hashlib
import itertools as it
import json
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, 'scripts')
import corpus

OUT = Path('results/work/W565')
LENGTHS = [98,102,117,101,136,123,118,119,113]
ATLAS = Path('results/eye_passage_context_atlas_20261029/ATLAS.json')
RULES = [('WALL','MELT'), ('WALL','ME'), ('TEXT ON TILE','HIDE')]


def rng(arm, case):
    s = f'W565|{arm}|{case}'
    return random.Random(int.from_bytes(hashlib.sha256(s.encode()).digest(), 'big'))


def code(seq):
    seen = {}
    return tuple(seen.setdefault(x, len(seen)) for x in seq)


def load():
    src = corpus.load()
    csvrows = list(csv.DictReader(open('data/derived/trigrams.csv')))
    bodies = {}
    for name,n in zip(corpus.NAMES, LENGTHS):
        m = src[name]
        assert corpus.triangles(m['rows']) == m['trigrams']
        # Walk alternating triangles by triangle ordinal, not triplets of columns.
        rows = m['rendered_stream'].rstrip('5').split('5')
        assert [list(map(int,r)) for r in rows] == m['rows']
        vals = []
        for j in range(0,len(rows),2):
            u,v = rows[j:j+2]
            count, rem = divmod(len(u)+len(v),3)
            assert rem == 0
            for k in range(count):
                x = (3*k+1)//2
                d = v[x]+v[x-1]+u[x] if k%2 else u[x]+u[x+1]+v[x]
                val = int(d,5)
                r = csvrows.pop(0)
                assert list(r.values()) == [name,str(len(vals)),str(j//2),
                                            ('up','down')[k%2],d,str(val)]
                vals.append(val)
        assert vals == m['values'] and len(vals)==n+1 and vals[1]==66
        bodies[name[0].upper()+name[-1]] = vals[1:]
    assert not csvrows
    ranks = sorted(set(it.chain.from_iterable(bodies.values())))
    assert len(ranks)==83
    atlas = json.loads(ATLAS.read_text())['rows']
    assert len(atlas)==18
    for row in atlas:
        legs = [bodies[b][i:j] for b,(i,j) in zip(row['bodies'],row['coordinates'])]
        assert all(list(code(l))==row['core_signature'] for l in legs)
        assert sorted(set(zip(*legs)))==sorted(map(tuple,row['forward_map']))
    return {b:tuple(map(ranks.index,s)) for b,s in bodies.items()},atlas


def anchors(atlas,reverse=False):
    out = defaultdict(list)
    for row in atlas:
        a,b = row['bodies']
        (s,t),(u,v) = row['coordinates']
        assert t-s==v-u==row['length']
        for k in range(t-s):
            x,y = (t-1-k,v-1-k) if reverse else (s+k,u+k)
            out[a,x,b,y].append((row['id'],s,t,u,v))
    return out


def token(s):
    return tuple((c,i>0 and c!=' ' and s[i-1]==c) for i,c in enumerate(s))


def menu(rules=RULES):
    for short,space,swap in it.product(range(2),repeat=3):
        pair = []
        for left,right in (rules[short],rules[2]):
            sep = ' '*space
            l,r = left.replace(' ',sep),right.replace(' ',sep)
            pair.append((l+sep+'IS'+sep+r,len(l+sep)))
        if swap:
            pair.reverse()
        yield ('ME' if short else 'MELT')+f'-{space}-{swap}',pair


def compile_pair(pair):
    (a,i),(b,j) = pair
    x,y = token(a),token(b)
    shared = {c for c,f in set(x)&set(y) if not f and c not in ' IS'}
    return len(shared)>=2,code(x+y),(-i,len(a)-i,-j,len(b)-j)


def windows(wires,anchor,shape):
    a,x,b,y = anchor
    i,j,k,l = shape
    if x+i<1 or y+k<1 or x+j>len(wires[a]) or y+l>len(wires[b]):
        return None
    return wires[a][x+i:x+j]+wires[b][y+k:y+l]


def pairs(seq):
    return {(i,j) for j in range(len(seq)) for i in range(j) if seq[i]==seq[j]}


def replay(wires,anchor,pair):
    # Rebuild tokens backwards using lowercase for the flagged copy.
    # Derive the pivot by counting back from the rightmost S.
    text,wire = [],[]
    for (b,p),(s,_) in zip((anchor[:2],anchor[2:]),pair):
        after = s[::-1].index('S')+2
        end = p+after
        if end>len(wires[b]) or end-len(s)<1:
            return None
        for z,c in enumerate(reversed(s)):
            h = len(s)-z-1
            text.append(c.lower() if h and s[h-1]==c else c)
            wire.append(wires[b][end-1-z])
    return pairs(text)==pairs(wire)


def screen(wires,atlas):
    sites = anchors(atlas)
    assert sites==anchors(atlas,True)
    receipt = {'raw':sum(map(len,sites.values())), 'unique':len(sites),
               'multiplicity':dict(Counter(map(len,sites.values())))}
    conflicts,hits = [],{}
    for key,pair in menu():
        ok,pattern,shape = compile_pair(pair)
        assert ok
        i,j,k,l = shape
        stats = Counter()
        found = set()
        for pos,legs in sites.items():
            a,x,b,y = pos
            seq = windows(wires,pos,shape)
            alt = replay(wires,pos,pair)
            if seq is None:
                assert alt is None
                continue
            stats['tested']+=1
            stats['raw']+=len(legs)
            head = next(h for h,(r,s) in enumerate(zip(wires[a],wires[b])) if r!=s)
            strict = any(x+i>=s and x+j<=t and y+k>=u and y+l<=v for _,s,t,u,v in legs)
            stats['inside']+=strict
            stats['outsideHead']+=min(x+i,y+k)>=head
            stats['outside24']+=min(x+i,y+k)>=24
            first = wires[a][x]==wires[b][y]
            second = wires[a][x+1]==wires[b][y+1]
            stats['I']+=first
            stats['S']+=second
            stats['IS']+=first and second
            got = code(seq)
            assert alt==(got==pattern)
            if alt:
                found.add(pos)
                stats['hits']+=1
                stats['outsideHeadHits']+=min(x+i,y+k)>=head
            else:
                h = next(h for h in range(len(seq)) if got[h]!=pattern[h])
                g = next(g for g in range(h) if (seq[g]==seq[h])!=(pattern[g]==pattern[h]))
                conflicts.append((key,*pos,x+i,y+k,g,h,pattern[g],pattern[h],seq[g],seq[h]))
        hits[key]=found
        stats['hits']=len(found)
        if key.startswith('ME-'):
            stats['inherited']=len(found & hits[key.replace('ME-','MELT-')])
            stats['new']=stats['hits']-stats['inherited']
        receipt[key]=dict(stats)
    with (OUT/'conflicts.csv').open('w') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow('setting a x b y startA startB g h tokenG tokenH rankG rankH'.split())
        writer.writerows(conflicts)
    receipt['hits']={key:sorted(v) for key,v in hits.items()}
    return receipt


def legal(s):
    return all(x!=y for x,y in zip(s,s[1:]))


def controls(wires,atlas):
    cases=[]
    a,x,b,y = next(iter(anchors(atlas)))
    for key,pair in menu():
        ok,pattern,shape = compile_pair(pair)
        i,j,k,l = shape
        for p,q in [(1-i,1-k),(len(wires[a])-j,len(wires[b])-l),(x,y)]:
            pos = (a,p,b,q)
            gen = rng('inject',len(cases))
            bank = gen.sample([r for r in range(83) if r!=wires[a][0]],len(set(pattern))+1)
            plant = {}
            for (s,h),panel,pivot in zip(pair,[a,b],[p,q]):
                row = [wires[panel][0]]+[None]*(len(wires[panel])-1)
                row[pivot-h:pivot-h+len(s)] = [bank[pattern[(0 if panel==a else len(pair[0][0]))+z]]
                                               for z in range(len(s))]
                for z in range(1,len(row)):
                    if row[z] is None:
                        row[z] = gen.choice([r for r in range(83) if r not in row[z-1:z+2]])
                assert legal(row)
                plant[panel]=tuple(row)
            assert ok and code(windows(plant,pos,shape))==pattern and replay(plant,pos,pair)
            row=list(plant[b])
            row[q]=bank[-1]
            assert legal(row)
            plant[b]=tuple(row)
            assert code(windows(plant,pos,shape))!=pattern and not replay(plant,pos,pair)
            cases.append((key,*pos))
    assert len(cases)==24
    return cases


def n1(wires,case):
    gen = rng('N1',case)
    out={}
    for b,s in wires.items():
        while True:
            tail=list(s[1:])
            gen.shuffle(tail)
            t=s[:1]+tuple(tail)
            if legal(t):
                out[b]=t
                break
    return out


def draw(case):
    gen = rng('text',case)
    def perm(s):
        letters = list(s.replace(' ',''))
        gen.shuffle(letters)
        seq=iter(letters)
        return ''.join(' ' if c==' ' else next(seq) for c in s)
    return [(perm(l),perm(r)) for l,r in RULES]


def total(wires,sites,rules):
    # Every setting requires the same two cross-equalities.
    viable=[(a,x,b,y) for a,x,b,y in sites if wires[a][x:x+2]==wires[b][y:y+2]]
    count=0
    for _,pair in menu(rules):
        ok,pattern,shape=compile_pair(pair)
        if ok:
            for pos in viable:
                w=windows(wires,pos,shape)
                count+=w is not None and code(w)==pattern
    return count,len(viable)


def run():
    start=time.monotonic()
    wires,atlas=load()
    assert all(map(legal,wires.values()))
    injections=controls(wires,atlas)
    stats=screen(wires,atlas)
    sites=anchors(atlas)
    obs,viable=total(wires,sites,RULES)
    assert obs==sum(map(len,stats['hits'].values()))
    stats['controls']=injections
    stats['obs']=obs
    stats['ISsites']=viable
    for arm in ['N1','text']:
        dist=Counter()
        for c in range(999):
            w,r=(n1(wires,c),RULES) if arm=='N1' else (wires,draw(c))
            dist[total(w,sites,r)]+=1
        stats[arm]={'joint_hits_ISsites':sorted([h,v,n] for (h,v),n in dist.items()),
                    'p':(1+sum(n for (h,v),n in dist.items() if h>=obs))/1000}
    stats['seconds']=time.monotonic()-start
    (OUT/'screen.json').write_text(json.dumps(stats,indent=2)+'\n')
    del stats['controls']
    print(stats)


if __name__=='__main__':
    run()
