"""One/two omitted source cells with unlimited ciphertext skips."""
from itertools import combinations
from collections import Counter
import json
from time import perf_counter
from math import comb
from random import Random
from order import occurrences,greedy
from screen import OUT,load,formats


def remove(x,m,indices):
    return ''.join(a for i,a in enumerate(x) if i not in indices),m-sum(i<m for i in indices)


def controls():
    rng = Random(46908)
    for _ in range(50):
        text = ''.join(rng.choices('ABC',k=7))
        y = rng.choices(range(5),k=9)
        for k in (1,2):
            for deletion in combinations(range(len(text)),k):
                x,m = remove(text,3,deletion)
                chars = ''.join(a for a,n in Counter(x).items() if n>1)
                direct = set()
                for sub in combinations(range(len(y)),len(x)):
                    if all(x[i]!=x[j] or y[sub[i]]==y[sub[j]]
                           for i,j in combinations(range(len(x)),2)):
                        direct.update(range(sub[m-1]+1,sub[m]+1))
                assert direct==occurrences(x,y,m,chars)==greedy(x,y,m,chars)
    for p,ss in formats():
        for s in ss:
            for k in (1,2):
                x,m = remove(p+s,len(p),[2,len(p)+1][:k])
                chars = ''.join(a for a,n in Counter(x).items() if n>1)
                assert m in occurrences(x,x,m,chars)==greedy(x,x,m,chars)


def main():
    t = perf_counter()
    controls()
    panels = load()
    rows = []
    for k in (1,2):
        found = False
        for mode,(p,ss) in enumerate(formats()):
            for v,s in enumerate(ss):
                stats = Counter()
                survivors = []
                for deletion in combinations(range(len(p+s)),k):
                    x,m = remove(p+s,len(p),deletion)
                    if x.count('O')==5 and x.count('E')==4:
                        stats['core_intact']+=1
                        continue
                    stats['tested_masks']+=1
                    chars = 'OE'+''.join(a for a,n in Counter(x).items() if a not in 'OE' and n>1)
                    for name,(c,d,_,joins) in panels.items():
                        for step in (1,-1):
                            y,z = c[::step],d[::step]
                            stats['tests']+=1
                            cuts = occurrences(x,y,m,'OE')
                            assert cuts==greedy(x,z,m,'OE')
                            if not cuts:
                                continue
                            stats['oe_survived']+=1
                            hits = occurrences(x,y,m,chars)
                            assert hits==greedy(x,z,m,chars) and hits<=cuts
                            if hits:
                                found = True
                                actual = set(h if step==1 else len(y)-h for h in hits)
                                survivors.append([deletion,name,step,len(hits),sorted(actual&set(joins))])
                assert stats['core_intact']==comb(len(p+s)-9,k)
                assert stats['core_intact']+stats['tested_masks']==comb(len(p+s),k)
                assert stats['tests']==18*stats['tested_masks']
                rows.append(dict(k=k,mode=mode,v=v,stats=stats,survivors=survivors))
                print(k,mode,v,stats,len(survivors),flush=True)
        if found:
            break
    (OUT/'omissions.json').write_text(json.dumps(rows,indent=1)+'\n')
    print('seconds',perf_counter()-t)


if __name__=='__main__':
    main()
