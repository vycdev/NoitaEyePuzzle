"""Audit all retained positive records, including background hits, from scratch."""
from sources import R,G,desc,json,time
from positions import ref,P
from ports import get,port_seed
from pathlib import Path
import collections
def main():
    start=time.monotonic()
    report=get('nulls')
    targets=report['target_order']
    assert len(set(targets))==len(targets)==2009
    pools=[collections.Counter() for _ in range(10)]
    observed=0
    for part in range(2):
        f=G/f'null{part}.log'
        m=report['metadata'][str(part)]
        assert desc(f.read_bytes())==[m['bytes'],m['sha256']]
        # A world cannot span partitions. Aggregate global sets one part at a time.
        maps=[set() for _ in range(4)]
        for line in f.open():
            if line.startswith('end '):continue
            q,w,x,y,old,new,d=map(int,line.split()[1:])
            assert 0<=d<=9
            s=ref.seed_state(w,x,y)
            for _ in range(d):s=ref.step(s)
            assert s==targets[q]
            observed+=1
            for k in ([0,5] if not d else [0]):
                pools[k+4][q]+=1
                pools[k][q]+=int(old!=-1)
                pools[k+1][q]+=int(new!=-1)
                j=2*int(k!=0)
                for idx in {old,new}-{-1}:maps[j].add((q,w,idx))
                maps[j+1].add((q,w,x,y))
        for j,k in enumerate([2,3,7,8]):
            pools[k].update(row[0] for row in maps[j])
    assert report['scores']==[[c[q] for c in pools] for q in range(len(targets))]
    ranks=[2000-sum(c[i]<c[0] for i in range(10,len(targets))) for c in pools]
    assert ranks==report['rank_of_2000']
    assert report['bonferroni20']==[min(1,x*20/2000) for x in ranks]
    for name in ['primary','broad','extension','rooms','frames','pilot']:
        d=get(name)
        prefix='' if name=='extension' else 'log_'
        assert desc((G/(name+'.log')).read_bytes())==[d[prefix+'bytes'],d[prefix+'sha256']]
    d=get('distance')
    assert desc((G/'distances.u32').read_bytes())==[d['file_bytes'],d['sha256']]
    for k,data in get('history')['files'].items():
        assert desc((G/'history'/(k+'.lua')).read_bytes())==[data['size'],k]
    result=dict(records=observed,distances='forward replay exact',count_checks=10*len(targets),ranks=ranks,
                seconds=time.monotonic()-start)
    print(result)
    (R/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
