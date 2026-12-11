"""Finite permutation and transcription-error checks on the E3 band join."""
from itertools import permutations,combinations
from collections import Counter
import json
from replay import OUT,SRC,pack,shape
from screen import shape_starts

def ball(w):
    return {tuple(w[:i]+[d]+w[i+1:]) for i in range(len(w)) for d in range(5) if d!=w[i]}


def main():
    rows=json.loads((SRC/'eyes.json').read_text())['east-3']
    def parse(lines):
        return pack({(r,row['x0']//6+2*c):v for r,row in enumerate(lines) for c,v in enumerate(row['v'])})
    strips=parse(rows)
    v=json.loads((SRC/'seq.json').read_text())['east-3']
    swapped=parse(rows[:8]+rows[10:]+rows[8:10])
    assert [len(s) for s in swapped.values()]==[26]*4+[7,26]
    assert [t['value'] for s in swapped.values() for t in s]==v[:104]+v[130:]+v[104:130]
    stats={}
    for o in permutations(range(1,7)):
        key=''.join(map(str,o))
        w=[c['value'] for b in o for c in strips[b]]
        ids=sum([list(range(26*(b-1),min(137,26*b))) for b in o],[])
        assert w==[v[j] for j in ids]
        hits=shape(w)
        assert hits==shape_starts(w)
        i=ids.index(129)
        physical=any(ids[j:j+8]==list(range(101,109)) for j in hits)
        successor=w[i+1] if i+1<len(w) else None
        assert physical==('45' in key) and (successor==20)==('56' in key)
        stats[key]=dict(seam=physical,shape=bool(hits),excess=len(hits)-int(physical),
                        successor=successor,clean=all(x!=y for x,y in zip(w,w[1:])))
    table={}
    for name,predicate in [('all',lambda k:True),('top',lambda k:k[0]=='1'),
                           ('frame',lambda k:k[0]=='1' and k[-1]=='6' and '34' in k),
                           ('clean_frame',lambda k:k[0]=='1' and k[-1]=='6' and '34' in k and stats[k]['clean'])]:
        keys=[k for k in stats if predicate(k)]
        table[name]=dict(total=len(keys),seam=sum(stats[k]['seam'] for k in keys),
                         exact_any=sum(stats[k]['shape'] for k in keys),
                         other_hits=sum(stats[k]['excess'] for k in keys),
                         successors=Counter(str(stats[k]['successor']) for k in keys),
                         both=[k for k in keys if stats[k]['seam'] and stats[k]['successor']==20],
                         shapes_and_20=[k for k in keys if stats[k]['shape'] and stats[k]['successor']==20])
        if len(keys)<10: table[name]['orders']=keys
    assert len(table['all']['both'])==24 and table['all']['seam']==120
    digits={b:[t['digits'] for t in strips[b][:2]] for b in (6,3,2)}
    matrix={}
    for a,b in combinations(digits,2):
        comparisons={}
        for name,offsets in [('alone',[0]),('left',[-1,0]),('right',[0,1]),('both',[-1,0,1])]:
            u,z=[sum([strips[5][-1]['digits'] if j<0 else digits[t][j] for j in offsets],[]) for t in (a,b)]
            d=sum(i!=j for i,j in zip(u,z))
            x,y=ball(u),ball(z)
            assert len(x)==len(y)==4*len(u)
            assert (tuple(z) in x)==(d==1)
            assert bool((x|{tuple(u)})&(y|{tuple(z)}))==(d<=2)
            comparisons[name]=dict(distance=d,one_error_ambiguities=len((x|{tuple(u)})&(y|{tuple(z)})))
        matrix[str(a)+str(b)]=comparisons
    suffix={}
    for name,w in json.loads((SRC/'seq.json').read_text()).items():
        suffix[name]=[[j for j in range(l-1,len(w)) if w[j-l+1:j+1]==v[130-l:130]] for l in (1,2,3)]
    result=dict(table=table,distances=matrix,digits=digits,suffix=suffix)
    print({name:{k:(len(v) if type(v)==list else v) for k,v in row.items()} for name,row in table.items()})
    print(table['clean_frame'],digits,matrix,suffix)
    (OUT/'orders.json').write_text(json.dumps(result,indent=1)+'\n')

if __name__=='__main__': main()
