"""Rebuild local-split counts from all witness and contradiction receipts."""
from collections import Counter
from common import *
from widen import direct


def main():
    before=time.process_time()
    bycell={r['cell']:r for r in json.loads((OUT/'separate.json').read_text())['cells']}
    rem={(r['cell'],r['panel'],r['offset']):r for r in json.loads((OUT/'remainder.json').read_text())['cells']}
    parts={(r['cell'],r['panel'],r['offset']):r for r in json.loads((OUT/'partition.json').read_text())['cells']}
    for k,r in rem.items():
        if r['code']==3:
            assert parts[k]['left']==0 and sum(a[-1] for a in parts[k]['certificates'])==r['nodes']
    wires,_=inputs()
    rows=[]
    for st in settings():
        if label(st) not in bycell:continue
        row=bycell[label(st)]
        failed={(j,i) for j,i,cert in row['failures'] if cert or rem[label(st),j,i]['code']==3}
        src,starts,_=source(st.lang)
        tally=Counter()
        ps=[packet(st,w[st.start:st.start+a]) for a,w in zip((24,20),wires)]
        local=[];cache={}
        for p in ps:
            code=screen(p,src,starts)[0]
            local.append([(0,i) for i,v in zip(starts,code) if v==3])
        for pair in direct(ps,[src],local):
            indices=[(j,i) for j,(_,i) in enumerate(pair)]
            if set(indices)&failed:
                tally['excluded']+=1
                continue
            for j,i in indices:
                if (j,i) not in cache:
                    p=ps[j]
                    cache[j,i]=domains(p,src[i:i+len(p.y)],True)[1]
            L,R=map(cache.get,indices)
            sizes=[set(a)&set(b) for a,b in zip(L,R)]
            if not all(sizes):tally['sizes_disjoint']+=1
            else:
                totals={0}
                for opts in sizes:
                    totals={t+m for t in totals for m in opts if t+m<=82}
                tally['sum_pass' if 82 in totals else 'sum_fail']+=1
        assert sum(tally.values())==sum(row['stats'].values())
        for status,num in row['stats'].items():
            if status!='unknown':assert tally[status]>=num
        rows.append(dict(cell=label(st),stats=tally,local_tests=sum(row['distinct']),failed_local=len(failed)))
    totals=sum((r['stats'] for r in rows),Counter())
    assert sum(totals.values())==3972
    print(totals,sum(r['local_tests'] for r in rows),sum(r['failed_local'] for r in rows))
    save('reconcile.json',dict(cpu=time.process_time()-before,total=totals,cells=rows))


if __name__=='__main__':main()
