"""Read each projected path against the original text, without a rank key."""
from prepare import *
from collections import defaultdict


def main():
    wire=read_eyes()
    sections=book()
    cache={}
    observed=defaultdict(list)
    unique=set()
    for row in (TMP/'success').read_text().splitlines():
        assert row not in unique
        unique.add(row)
        idx,a,r,s,sizes=row.split()
        idx,a,r,s=map(int,(idx,a,r,s))
        groups=[['AÄÅ','OÖ','UY','E','I'],['AOUÅ','ÄÖY','EI']][a]
        y=wire[idx]
        assert len(y)==len(sizes)
        if r not in cache:
            inv=[]
            pos=0
            for i,(w,line) in enumerate(sections[r]):
                for c in w:
                    if c in V:
                        inv.append((pos,c,i,line))
                    pos+=1
            cache[r]=inv
        vals=cache[r]
        crosses=[]
        breaks=[]
        q=s
        chunks=defaultdict(list)
        for j,k in enumerate(map(int,sizes)):
            part=vals[q:q+k]
            assert k and len(part)==k and part[-1][0]-part[0][0]==k-1
            for h in range(q+1,q+k):
                if vals[h-1][2]!=vals[h][2]:
                    crosses.append(h)
                if vals[h-1][3]!=vals[h][3]:
                    breaks.append(h)
            chunks[y[j]].append(''.join(z[1] for z in part))
            q+=k
        loss=literal=0
        for seq in chunks.values():
            assert any(all(set(g)&set(t) for t in seq) for g in groups)
            loss+=len(set(seq))>1
            literal+=not set.intersection(*map(set,seq))
        observed[NAMES[idx]].append(dict(runo=r+1,start=s,end=q,lines=[vals[s][3],vals[q-1][3]],
            sizes=sizes,crossings=crosses,line_breaks=breaks,fail_exact=loss,fail_literal=literal))
    result={}
    for name,rows in observed.items():
        stats=dict(count=len(rows),spans=sorted(set((v['runo'],v['start'],v['end']) for v in rows)))
        for key in ('crossings','line_breaks','fail_exact','fail_literal'):
            vals=[v[key] if isinstance(v[key],int) else len(v[key]) for v in rows]
            stats[key]=dict(Counter(vals))
        stats['forced_crossings']=sorted(set.intersection(*({(r['runo'],b) for b in r['crossings']} for r in rows)))
        print(name,str(stats)[:500])
        result[name]=dict(stats=stats,examples=rows if len(rows)<500 else rows[:2])
    (OUT/'explain.json').write_text(json.dumps(result,indent=1)+'\n')

if __name__=='__main__':
    main()
