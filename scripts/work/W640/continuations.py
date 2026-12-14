"""Hold the token paths fixed initially, then consider every possible held wire."""
from collections import defaultdict,Counter
from time import process_time as cpu
from unittest.mock import patch
import trial,maps,rivals
from inputs import out,save
from solve import change,menu,timed
from multiple import digest,facts
from screen640 import data,compare

def canonical(raw):
    names={}
    return bytes(names.setdefault(x,83+len(names)) if x>=83 else x for x in raw)

def cut(sig,z):
    # Return signature of other 53 reads, and the requirement at the hole.
    tail=sig[:z]+sig[z+1:]
    names={}
    key=bytes(names.setdefault(x,83+len(names)) if x>=83 else x for x in tail)
    return key,sig[z] if sig[z]<83 else names.get(sig[z],255)

def project(p,m):
    short={k:[r[:30] for r in v] for k,v in p.items()}
    old=set(sum(short['crib'],[]))
    new=set(sum(p['crib'],[]))
    names=sorted(new-{26})
    event=dict(move=m,witness_sites=list(range(27)))
    boards=list(facts(p,m))
    held=[(t,d) for (i,j),t,d,g in boards if j>=30]
    rows=[]
    for partial in maps.maps(short,event):
        root=[83+x for x in range(83)]
        for (i,j),t,d,g in boards:
            if j<30: root[d[partial[t]]]=g
        # The read position at each clock is independent of every nonspace name.
        allreads=[bytes(root[x] for x in d) for _,d in held]
        for s in rivals.extensions(m,partial,old,new):
            raw=bytes(v[s[t]] for (t,_),v in zip(held,allreads))
            rows.append((raw,allreads,bytes(s[t] for t in names)))
    return rows

def observed(p):
    old={g for row in p['glyphs'] for g in row[:30]}
    return canonical([g if g in old else 83+g for row in p['glyphs'] for g in row[30:]])

def packet(p,sig):
    old={g for row in p['glyphs'] for g in row[:30]}
    free=sorted(set(range(83))-old)
    vals=[g if g<83 else free[g-83] for g in sig]
    return dict(crib=p['crib'],glyphs=[r[:30]+vals[6*i:6*i+6] for i,r in enumerate(p['glyphs'])])

def refit(p,r,sig,e):
    q=packet(p,sig)
    result=[]
    for grid in (q,change(q,e)):
        fits={}
        for j,m in enumerate(r['offers'],1):
            a,_,_=compare(grid,m,h=None)
            if a: fits[j]=a[None]
        result.append(fits)
    return result

def analyze(p,r,expected):
    names=sorted(set(sum(p['crib'],[]))-{26})
    clean=defaultdict(int)
    tables=[]
    runs=[]
    for j,m in enumerate(r['offers']):
        rows,t=timed(project,p,m)
        tables.append(rows)
        sigs={canonical(x) for x,_,_ in rows}
        runs.append([len(rows),len(sigs),digest(sigs),t])
        for sig in sigs: clean[sig]|=1<<j
    singles={x:b for x,b in clean.items() if b.bit_count()==1}
    actual=observed(p)
    assert singles[actual]==1<<(r['rank']-1)
    counts=Counter()
    examples={}
    actualhits=set()
    cross=Counter()
    for (i,j),opts in menu(p,27,30).items():
        z=6*i+j-30
        index=defaultdict(dict)
        for sig in singles:
            k,x=cut(sig,z)
            assert x not in index[k]
            index[k][x]=sig
        supports=defaultdict(int)
        for pos,rows in enumerate(tables):
            for raw,reads,sites in rows:
                # Name fresh origins by first appearance outside the hole.
                seen={}
                rest=raw[:z]+raw[z+1:]
                k=bytes(seen.setdefault(x,83+len(seen)) if x>=83 else x for x in rest)
                group=index.get(k)
                if not group: continue
                values=reads[z]
                for t,s in zip(names,sites):
                    if t==p['crib'][i][j]: continue
                    v=values[s]
                    sig=group.get(v if v<83 else seen.get(v,255))
                    if sig is not None: supports[sig,t]|=1<<pos
        counts['empty']+=len(singles)*len(opts)-len(supports)
        for (sig,t),mask in supports.items():
            src=singles[sig]
            tag='true' if src==mask else 'wrong' if mask.bit_count()==1 else 'tie'
            counts[tag]+=1
            if src&mask: counts['survives']+=1
            for b in range(len(tables)):
                if mask&(1<<b):
                    if sig==actual: actualhits.add((i,j,t,b+1))
                    if src!=1<<b: cross[src.bit_length(),b+1,i,j,t]+=1
            if tag!='true' and tag not in examples:
                fits=refit(p,r,sig,(i,j,t))
                assert list(fits[0])==[src.bit_length()] and sum(1<<(b-1) for b in fits[1])==mask
                examples[tag]=dict(sig=list(sig),edit=[i,j,t],fits=fits)
    assert actualhits==expected
    return dict(runs=runs,clean=len(clean),single=len(singles),counts=counts,examples=examples,
                cross=[[*k,v] for k,v in sorted(cross.items())])

def cases():
    singles=trial.read(out/'single.json')['rows']
    for i,(p,r) in enumerate(data(),1):
        if len(r['offers'])==1: continue
        hits={(*e,j) for j,a in enumerate(singles[i-1]['runs'],1) for e,*_ in a['hits']}
        yield str(i),p,r,hits
        if i==5:
            for a,b,x,y in trial.read(out/'correction.json')['pair5']['edits'][0]:
                assert p['crib'][a][b]==x
                p=change(p,(a,b,y))
            # Compare actual support for this off-original control by both primary solvers.
            expected={(*e,j) for j,m in enumerate(r['offers'],1) for e in compare(p,m)[0]}
            assert (5,35,16,2) in expected
            yield 'control',p,r,expected

def main():
    start=cpu()
    rows={}
    for i,p,r,hits in cases():
        a=analyze(p,r,hits)
        rows[i]=a
        print(i,a['clean'],a['single'],a['counts'],len(a['cross']),cpu()-start,flush=True)
        assert cpu()-start<600
        save('continuations.json',dict(cpu=cpu()-start,rows=rows))

if __name__=='__main__':
    with patch.object(maps,'components',rivals.faster()): main()
