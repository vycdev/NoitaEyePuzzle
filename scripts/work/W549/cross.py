"""Cross-panel packed-pair equalities among verse-compatible suffixes. Counts only."""
import itertools
import json
import time
from collections import Counter
import trial
import verse
import audit


def contacts(a,b):
    positions={}
    for i,x in enumerate(a):
        positions.setdefault(x,[]).append(i)
    return tuple((i,j) for j,y in enumerate(b) for i in positions.get(y,()))


def distances(seq):
    seen={}
    out=[]
    for i,x in enumerate(seq):
        out.append(i-seen.get(x,i))
        seen[x]=i
    return out


def qualify():
    count=0
    for m in trial.MENU:
        t=trial.table(m,6889)[0]
        for stream in trial.verse():
            a,b=verse.blocks(stream[0:110]),verse.blocks(stream[90:188])
            c,d=([t[x] for x in row] for row in (a,b))
            assert contacts(a,b)==contacts(c,d) and distances(a+b)==distances(c+d)
            first=c[0]
            other=83*(first//83)+(first+1)%83
            assert not contacts([first],[other]) and contacts([first],[first])
            assert distances([first,other])!=distances([first,first])
            count+=1
    return count


def main():
    start=time.perf_counter()
    result=dict(plants=qualify())
    targets=[t[26:] for t in audit.carriers()]
    fixed=[tuple(verse.blocks(t)) for t in targets]
    pools=[[] for _ in fixed]
    reference=json.loads((trial.OUT/'verse.json').read_text())
    for i,lang in enumerate(('EN','FI')):
        for mode,verses in zip(('letters','space','marks'),zip(*verse.verse(i))):
            tapes=[]
            for text in verses:
                values=[trial.ABC.index(c) for c in text]
                tapes.append([83*x+y for x,y in zip(values,values[1:])]+[-1])
            counts=verse.matches(tapes,targets,pools)
            assert counts==[t['matches'] for t in reference[lang+'_'+mode][9:]]
    for target,pool in zip(fixed,pools):
        assert all(distances(row)==distances(target) for row in pool)
    result['counts']=list(map(len,pools))
    def compare(i,j):
        want=contacts(fixed[i],fixed[j])
        prev=distances(fixed[i]+fixed[j])
        def test(a,b):
            hit=contacts(a,b)==want
            assert hit==(distances(a+b)==prev)
            return hit
        return test

    root=4
    grid=[[] for _ in pools[root]]
    for j in range(9):
        test=compare(root,j)
        for a,s in zip(grid,pools[root]):
            a.append(sum(test(s,t) for t in pools[j]) if j!=root else 1)
    result['contact_counts']=[len(contacts(fixed[root],t)) for t in fixed]
    result['comparison_count']=sum(len(p) for j,p in enumerate(pools) if j!=root)*len(grid)
    result['support_histogram']=dict(Counter(','.join(map(str,row)) for row in grid))
    result['surviving_E3']=sum(all(row) for row in grid)
    if result['surviving_E3']:
        changed=True
        while changed and all(pools):
            changed=False
            for i,j in itertools.permutations(sorted(range(9),key=lambda j:len(pools[j])),2):
                test=compare(i,j)
                reduced=[a for a in pools[i] if any(test(a,b) for b in pools[j])]
                changed|=len(reduced)<len(pools[i])
                pools[i]=reduced
                if not reduced:
                    break
        result['after_support']=list(map(len,pools))
    result['seconds']=time.perf_counter()-start
    print(result)
    trial.save(trial.OUT/'cross.json',result)


if __name__=='__main__':
    main()
