"""Resolve E's pair-2 collisions by direct synthesis, check via equality bits."""
from collections import Counter,defaultdict
from time import process_time as cpu
from unittest.mock import patch
import trial,maps,rivals
from inputs import out,save
from solve import timed,menu
from large import tests
from continuations import canonical,project,refit
from verify_wire import check

def main():
    start=cpu()
    c=trial.read(out/'candidates.json')['rows']
    assert c['9']['pairs']==[] and c['control']['pairs']==[[1,2,[35]]]
    control=trial.read(out/'continuations.json')['rows']['control']
    assert control['counts']['wrong']==840
    i,p,moves=next(tests())
    assert i=='2'
    active=sorted({x for a,b,z in c[i]['pairs'] for x in (a,b)})
    tables=[]
    runs=[]
    clean=defaultdict(set)
    names=sorted(set(sum(p['crib'],[]))-{26})
    for j,m in enumerate(moves,1):
        rows,t=timed(project,p,m)
        assert len(rows)==1
        tables.append(rows[0])
        runs.append([1,1,t])
        clean[canonical(rows[0][0])].add(j)
    single={x:min(v) for x,v in clean.items() if len(v)==1}
    counts=Counter()
    cross=Counter()
    examples={}
    for (a,b),opts in menu(p,27,30).items():
        z=6*a+b-30
        fitted=defaultdict(set)
        for j,(raw,reads,sites) in enumerate(tables,1):
            for token in opts:
                obs=raw[:z]+bytes([reads[z][sites[names.index(token)]]])+raw[z+1:]
                sig=canonical(obs)
                if sig in single: fitted[sig,token].add(j)
        counts['empty']+=len(single)*len(opts)-len(fitted)
        for (sig,u),ranks in fitted.items():
            src=single[sig]
            if src in ranks: counts['survives']+=1
            tag='tie' if len(ranks)>1 else 'true' if src in ranks else 'wrong'
            counts[tag]+=1
            for j in ranks-{src}:
                assert src in active and j in active
                cross[src,j,a,b,u]+=1
            if tag!='true' and tag not in examples:
                # Any outside move fitting the clean or edited grid would
                # have occurred in the necessary projection pairs.
                fits=refit(p,dict(offers=[moves[k-1] for k in active]),sig,(a,b,u))
                selected=[{active[k-1]:w for k,w in group.items()} for group in fits]
                assert set(selected[0])=={src} and set(selected[1])==ranks
                examples[tag]=dict(sig=list(sig),edit=[a,b,u],selected=selected)
    ref=dict(clean=len(clean),single=len(single),counts=counts,runs=runs,
             cross=[[*k,v] for k,v in sorted(cross.items())],examples=examples)
    print(len(active),counts,ref['cross'],cpu()-start,flush=True)
    ref['check']=check(p,dict(offers=moves),ref)
    assert cpu()-start<900
    save('resolution.json',dict(cpu=cpu()-start,pair2=ref))
if __name__=='__main__':
    with patch.object(maps,'components',rivals.faster()): main()
