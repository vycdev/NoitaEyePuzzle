"""Write a compact index of every exact window, with matched null rates."""
import csv
import json
import math
from collections import defaultdict
from main import S,A,P,OUT,X

def read(name):
    return json.loads((OUT/(name+'.json')).read_text())

def main():
    first=read('windows_first')
    second=read('windows_second')
    combined=read('windows')
    assert first['plants']==75
    assert first['first']==1 and first['last']+1==second['first'] and second['last']==P-1
    assert first['windows']+second['windows']==combined['windows']==(P-1)*75
    records=first['hits']+second['hits']
    targets={h['seed'] for h in records}
    positions={}
    s=S*pow(A,-1000000,P)%P
    for t in range(-1000000,1000001):
        if s in targets:positions[s]=t
        s=s*A%P
    assert positions[S]==0
    by_column=defaultdict(set)
    all_orders=set()
    for hit in records:
        seed,slot,k,order=(hit[x] for x in ('seed','pos','k','order'))
        assert sorted(order)==list(range(9)) and hit['natural']==(order==list(range(9)))
        # Determine final cards by tracing each output through swaps backwards.
        swaps=[]
        s=seed
        for i in range(82,0,-1):
            s=(16807*(s%127773)-2836*(s//127773))%P
            j=round(i*s/P)
            swaps.append((i,j))
        for idx,msg in enumerate(order):
            card=slot+idx
            for i,j in swaps[::-1]:
                if card==i:card=j
                elif card==j:card=i
            assert X[msg][k]==card
        rel=set()
        m=abs(k)
        if seed==(S+m)%P:rel.add('+k')
        if seed==(S-m)%P:rel.add('-k')
        for q in (m,m+1):
            if q>0 and seed==S*q%P:rel.add('*'+str(q))
            if q>0 and seed*q%P==S:rel.add('/'+str(q))
        if seed in positions:rel.add(f's[{positions[seed]}]')
        assert rel==set(hit['relations'])
        by_column[k].add(tuple(order))
        if k:all_orders.add(tuple(order))
    assert len(records)==combined['matches']
    assert len(all_orders)==combined['new_orders']
    assert sum(h['natural'] and h['k']!=0 for h in records)==len(combined['natural'])
    assert all(len(by_column[int(k)])==v for k,v in combined['per_column_orders'].items())
    with (OUT/'window_hits.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['k','slot','seed','message_indices_zero_based','natural','relations',
                         'column_order_count','column_rate','new_menu_order_count','new_menu_rate','n_orders'])
        n=math.factorial(9)
        for h in sorted(records,key=lambda h:(h['k'],h['seed'],h['pos'])):
            k=h['k']
            c=len(by_column[k])
            writer.writerow([k,h['pos'],h['seed'],' '.join(map(str,h['order'])),h['natural'],
                             ' '.join(h['relations']),c,c/n,len(all_orders) if k else '',
                             len(all_orders)/n if k else '',n])
    direct=read('deals')
    assert sorted((h['k'],h['seed']) for h in records if h['k']>=0 and h['pos']==74)==sorted(
        (h['k'],h['seed']) for h in direct['hits'])
    print('All orders checked:',len(records),'hits,',len(all_orders),'new orders,',len(combined['natural']),'new natural hits')
    size=sum(p.stat().st_size for p in OUT.iterdir())
    assert size<5*1024**2 and all(p.stat().st_size<1024**2 for p in OUT.iterdir())
    print('Total receipt bytes:',size)
if __name__=='__main__':main()
