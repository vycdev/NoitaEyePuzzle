"""When does the same move need reader changes to survive one token error?"""
from time import process_time as cpu
from collections import defaultdict,Counter
from unittest.mock import patch
import trial,maps,rivals
from inputs import out,save
from solve import change,menu,timed
from continuations import project,canonical,cut,packet
from verify_wire import reverse_rows,check
from screen640 import data,compare
from multiple import digest

def reverse_trans(p,m):
    (rows,tab),time=timed(reverse_rows,p,m)
    out=set()
    for x,_,deck,s in rows:
        positions=[tab[i][j][s[t]] for i,r in enumerate(p['crib']) for j,t in enumerate(r)]
        seen=Counter(positions)
        for i,r in enumerate(p['crib']):
            for j in range(30,36):
                if r[j]==26 or seen[positions[36*i+j]]!=1: continue
                for u,v in s.items():
                    if u!=26 and tab[i][j][v] not in seen:
                        out.add((x,i,j,u))
    return len(out),time

def study(p,m):
    rows,t=timed(project,p,m)
    active=sorted(set(sum(p['crib'],[]))-{26})
    old=set(t for r in p['crib'] for t in r[:30])
    sigs={canonical(x) for x,_,_ in rows}
    special=Counter()
    examples={}
    n=swaps=0
    for (i,j),opts in menu(p,27,30).items():
        z=6*i+j-30
        index=defaultdict(dict)
        for sig in sigs:
            key,val=cut(sig,z)
            index[key][val]=sig
        same=set()
        refit=set()
        for raw,reads,sites in rows:
            seen={}
            other=raw[:z]+raw[z+1:]
            key=bytes(seen.setdefault(x,83+len(seen)) if x>=83 else x for x in other)
            grp=index[key]
            for u,s in zip(active,sites):
                if u==p['crib'][i][j]: continue
                y=reads[z][s]
                code=y if y<83 else seen.get(y,255)
                if code in grp:
                    refit.add((grp[code],u))
                    if code==255 and raw[z]>=83 and raw[z] not in seen:
                        same.add((grp[code],u))
        n+=len(refit)
        swaps+=len(same)
        for sig,u in sorted(refit-same):
            x=sig[z]
            tag=('unique' if x>=83 and sig.count(x)==1 else 'repeated',
                 p['crib'][i][j] in old,u in old)
            special[tag]+=1
            if tag not in examples:
                q=packet(p,sig)
                e=(i,j,u)
                keys=[compare(g,m,h=None)[0][None] for g in (q,change(q,e))]
                assert keys[0]['sites']!=keys[1]['sites']
                examples[tag]=[list(sig),e,keys]
    size,rt=reverse_trans(p,m)
    assert size==swaps
    return dict(times=[t,rt],sigs=len(sigs),run=[len(rows),len(sigs),digest(sigs)],
                same=n,transpositions=swaps,special=[[*k,v,examples[k]] for k,v in sorted(special.items())])

def main():
    start=cpu()
    rows={}
    prev=trial.read(out/'continuations.json')['rows']
    for i,(p,r) in enumerate(data(),1):
        a=[study(p,m) for m in r['offers']]
        n=sum(x['sigs'] for x in a)
        count=sum(x['same'] for x in a)
        if str(i) in prev:
            d=prev[str(i)]
            assert d['single']==d['clean']==n and count==d['counts']['survives']
            assert [x['run'] for x in a]==[x[:3] for x in d['runs']]
        else:
            empty=n*sum(map(len,menu(p,27,30).values()))-count
            check(p,r,dict(runs=[a[0]['run']],single=n,clean=n,cross=[],
                           counts=dict(empty=empty,survives=count,true=count)))
        rows[str(i)]=a
        print(i,n,count,sum(x['transpositions'] for x in a),cpu()-start,flush=True)
        assert cpu()-start<600
        save('selfcheck.json',dict(cpu=cpu()-start,rows=rows))
if __name__=='__main__':
    with patch.object(maps,'components',rivals.faster()): main()
