"""Rebuild decisions from the independent predecessor detector and interval offers."""
from clash import *
from itertools import product
from math import comb
from fractions import Fraction

def push(text,key):
    bank,reset,moves=key
    inv=[[m.index(p) for p in range(83)] for m in (moves[0],moves[26])]
    initial=[reset.index(g) for g in range(83)]
    result=[]
    for row in text:
        pos=initial[:]
        emit=[]
        for x in row:
            emit.append(pos.index(bank[x]))
            step=inv[int(x==26)]
            pos=[step[p-1] for p in pos]
        result.append(emit)
    return result

def find_clash(rows,c):
    groups=defaultdict(set)
    for row in rows:
        for i,x,j,y in row: groups[i,j,y-x].add(x)
    for (i,j,d),xs in sorted(groups.items()):
        prior=[{},{}]
        for x in sorted(xs):
            pair=c[i][x],c[j][x+d]
            for m,u in enumerate(pair):
                first,v=prior[m].setdefault(u,(x,pair))
                if pair!=v:
                    return (i,first,j,first+d),(i,x,j,x+d),xs

def repair(rows,a,b):
    best=None
    for target in (b,a):
        offers=[]
        for row in rows:
            if target not in row:
                offers.append([row])
            else:
                x=row.index(target)
                offers.append([q for q in (row[:x],row[x+1:]) if q])
        for option in product(*offers):
            flat=[e for group in option for e in group]
            value=len(set(flat)),len(flat)
            if best is None or value>best:
                best=value
                trial=option
    return trial

def audit(rec,books,alt,counts,examples,signs):
    master,t,events=rec
    idx=master-BASE-80000
    lang=('EN','FI')[idx%2]
    book_i=books[idx%4]
    _,offsets=s.tree_source(book_i,s.derive(master,'source'),'P')
    text=restore(book_i,dict(master=master,offsets=offsets),s.FULL)
    key=s.key(master+100000*t)
    c=push(text,key)
    assert c==circular(text,key) and s.legal(c)
    raw=alt(c)
    rows=[s.coordinates(w) for w in margin(raw)]
    if not events:
        assert find_clash(rows,c)==None
        return
    (original,inside),_=secondary(raw)
    depth=defaultdict(list)
    for row in rows:
        for z,e in enumerate(row): depth[e].append((len(row),min(z,len(row)-z-1)))
    for step,ev in enumerate(events):
        a,b,covered=find_clash(rows,c)
        assert list(a+b)==ev[:8]
        trial=repair(rows,a,b)
        remaining=set(e for group in trial for e in group)
        assert a not in remaining or b not in remaining
        flag=int(a not in remaining)-int(b not in remaining)
        i,x,j,y=a
        end=b[1]
        d=y-x
        h,k=[max(depth[v])[1] for v in (a,b)]
        p,q=original[a],original[b]
        u,v=inside[a],inside[b]
        decision=[flag,((k>h)-(k<h)) or flag,(q>p)-(q<p),(v>u)-(v<u)]
        assert ev[8:]==decision+[h,k,p,q,u,v]
        errors=[text[i][z]!=text[j][z+d] for z in (x,end)]
        phase='later' if step else 'first'
        stat=counts[lang+'/'+phase]
        stat['cases']+=1
        stat['bad'+str(sum(errors))]+=1
        if not any(errors):
            changed=[z for z in range(x+1,end) if (text[i][z]==26)!=(text[j][z+d]==26)]
            assert changed
            where='covered' if all(z in covered for z in changed) else (
                'gap' if all(z not in covered for z in changed) else 'mixed')
            stat[where]+=1
            examples.setdefault(lang+'/'+phase,dict(master=master,step=step,ends=[a,b],
                glyphs=[[c[i][z],c[j][z+d]] for z in (x,end)],
                letters=[[text[i][z],text[j][z+d]] for z in (x,end)],space_mismatch=changed,
                windows=[[row[0][1],row[-1][1]+1] for row in rows if row[0][0]==i
                         and row[0][2]==j and row[0][3]-row[0][1]==d]))
        assert flag
        for num,label in [(2,'original'),(3,'interior')]:
            if not decision[num]: continue
            stat[label+'/warn']+=1
            hit=errors[int(decision[num]<0)]
            stat[label+'/hit']+=hit
            for alt_i,name in enumerate(('direct','depth')):
                baseline=errors[int(decision[alt_i]<0)]
                stat[label+'/'+name]+=baseline
                signs[lang+'/'+phase+'/'+label+'/'+name][hit-baseline]+=1
        rows=trial
    assert find_clash(rows,c)==None

def main():
    start=time.monotonic()
    books=bands()
    alt=distance_detector()
    counts=defaultdict(Counter)
    examples={}
    signs=defaultdict(Counter)
    for shard in range(2):
        p=WORK/f'clash{shard}.json'
        assert sha256(p.read_bytes()).hexdigest()==read(OUT/f'clash_seal{shard}.json')['rank']['sha256']
        for rec in read(p): audit(rec,books,alt,counts,examples,signs)
    report=read(OUT/'clash.json')
    for lang in ['EN','FI']:
        a=counts[lang+'/first']
        b=counts[lang+'/later']
        for k in a.keys()|b.keys():
            if k in ('covered','mixed','gap'): continue
            assert a[k]==report['stats'][lang+'/first'].get(k,0)
            assert a[k]+b[k]==report['stats'][lang+'/all'].get(k,0)
    for name,d in signs.items():
        if '/first/' not in name: continue
        n=d[-1]+d[1]
        # Count loss subsets, using repeated fair-coin recursion.
        dist=[1]
        for _ in range(n): dist=[x+y for x,y in zip(dist+[0],[0]+dist)]
        prob=Fraction(sum(dist[:d[-1]+1]),2**n)
        assert float(prob)==report['raw'][name.replace('/first/','/')]
    result=dict(counts=counts,examples=examples,signs=signs,seconds=time.monotonic()-start)
    save(OUT/'check_clash.json',result)
    print(examples)
if __name__=='__main__': main()
