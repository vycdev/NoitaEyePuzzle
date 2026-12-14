"""Run from repository root with python3 -B."""
import json
import random
import subprocess
import time
from pathlib import Path

OUT=Path('results/work/W723')
GEN=Path('generated/work_W723')
P,G,S,H=2147483647,16807,234899046,65536


def save(name,obj):
    data=json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n'
    assert len(data.encode()) < 2**20
    (OUT/(name+'.json')).write_text(data)


def terminals():
    rng=random.Random(723)
    ts=[rng.randrange(1,P) for _ in range(99)]
    assert len(set(ts+[S]))==100
    return ts,rng


def main():
    start=time.perf_counter()
    ts,_=terminals()
    records=[]
    tiny=[]
    times=[]
    with subprocess.Popen([GEN/'scan'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        proc.stdin.write(' '.join(map(str,[S]+ts))+'\n')
        proc.stdin.close()
        for k,line in enumerate(proc.stdout):
            if k<4:
                print(line.strip(),flush=True)
            fields=line.split()
            nums=list(map(int,fields[1:]))
            if fields[0]=='tiny':
                tiny.append(dict(zip('n length tapes cuts zeros last_swap_aborts accepts_at_end'.split(),nums)))
            else:
                x,c,*rest=nums
                assert (x,c)==(([S]+ts)[len(records)//2],82+len(records)%2)
                record=dict(zip('terminal cost accepts zeros last_swap_aborts aborts leading_zeros reached74 reached82'.split(),nums[:9]))
                v=rest[7:]
                for a in ('hits74','hits82'):
                    n=v[0]
                    record[a]=sorted(v[1:1+n])
                    v=v[1+n:]
                assert not v
                records.append(record)
            if k in (1,3,201):
                times.append(time.perf_counter()-start)
    assert proc.returncode==0 and len(records)==200 and len(tiny)==2
    assert min(min(r['leading_zeros'],r['last_swap_aborts']) for r in records[:2])>0
    table=[[len(r[a]) for r in records[j:j+2] for a in ('hits74','hits82')] for j in range(0,len(records),2)]
    def describe(v):
        return dict(S=v[0],null_total=sum(v[1:]),positive=sum(x>0 for x in v[1:]),
                    ge=sum(x>=v[0] for x in v[1:]),median=sorted(v[1:])[49],maximum=max(v[1:]))
    summary={k:describe(v) for k,v in zip(['82/74','82/82','83/74','83/82'],zip(*table))}
    summary['combined']=describe(list(map(sum,table)))
    print(summary,times)
    save('boundary',dict(cumulative_seconds=times,tiny=tiny,records=records,summary=summary))


if __name__=='__main__':
    main()
