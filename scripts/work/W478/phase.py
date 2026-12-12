from trial import MENU, OUT, data
from itertools import combinations
import json
import subprocess
import time


def main():
    start=time.perf_counter()
    _,_,pkt=data()
    stream=''.join(' '.join([str('FRI'.index(m))]+list(words))+'\n' for _,words,m in MENU)
    out=iter(subprocess.check_output(['generated/work_W478/phase'],input=stream,text=True).splitlines())
    records={}
    for (a,u,m),(b,v,n) in combinations(MENU,2):
        tags=a+'_'+b
        records[tags]=[]
        for k in range(3):
            s=next(out)
            assert len(s)==210
            number=s.count('0')
            first=(s[1:]+s[:1]).find('0')+1 or None
            longest=max(map(len,(s+s).split('0'))) if number else None
            cost=sum(s[1:len(row)//3].count('0') for row in pkt)
            records[tags].append([number,first,longest,cost,s])
    assert next(out,None) is None
    summary={}
    for pair in ('FF','RR','II','FR','FI','IR'):
        entries=[vs for tag,vs in records.items() if ''.join(sorted([tag[3],tag[-1]]))==pair]
        summary[pair]=[]
        for k in range(3):
            col=list(zip(*(e[k] for e in entries)))
            stats=[[min(q),max(q)] if q else None for q in ([x for x in c if x is not None] for c in col[:4])]
            shared=[i for i in range(210) if all(s[i]=='0' for s in col[-1])]
            summary[pair].append([stats,shared])
            print(pair,k,stats,len(shared),shared[:5])
    (OUT/'phase.json').write_text(json.dumps(dict(records=records,summary=summary,
        seconds=time.perf_counter()-start))+'\n')


if __name__=='__main__':
    main()
