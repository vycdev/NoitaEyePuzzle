"""Follow-up 9: independent weighted replay and attribution of collisions."""
import subprocess
import sys
import struct
from collections import Counter
import numpy as np
from common import P,N,S,BULK,save,sha
from retry_inverse import simulate,RULES,matrix,load

TINY = [(i+3,*rule[1:]) for i,n in enumerate([27,30,74,82,83]) for rule in RULES if rule[0]==n]


def execute(p,r,target,menu,rows):
    data = struct.pack('<II',target,len(menu))+menu.tobytes()+struct.pack('<I',len(rows))+rows.tobytes()
    run = subprocess.run([BULK/'sliding',str(p),str(r)],input=data,capture_output=True)
    if run.returncode:
        raise RuntimeError(run.stderr.decode())
    stats = []
    seconds = []
    for line in run.stdout.decode().splitlines():
        if line.startswith('seconds'):
            seconds.append(float(line.split()[1]))
        else:
            stats.append(list(map(int,line.split())))
    assert len(stats)==30 and len(seconds)==5
    return stats,seconds


def tiny():
    for p in (31,43):
        ends = np.array([[simulate(s,*rule,p,3)[0] for rule in TINY] for s in range(1,p)],dtype='<u4')
        sample = ends[:3]
        retry = set(sample.ravel())
        menu = retry | {2,3,7,9,10}
        for r in (0,1):
            stats,_ = execute(p,r,5,np.array(sorted(menu),dtype='<u4'),sample)
            for row in stats:
                j=TINY.index(tuple(row[:4]))
                full=Counter(ends[:,j])
                own=Counter(sample[:,j])
                assert row[4:]==[len(full),len(set(full)&menu),full[5],
                                 sum(full[v] for v in menu),sum(full[v] for v in retry),
                                 sum(full[v] for v in own),len(own),sum(c>1 for c in own.values()),
                                 sum(c for c in own.values() if c>1)], row
    print('Independent exhaustive tiny checks passed')


def census(r):
    path=BULK/'targets.u32'
    assert sha(path.read_bytes())==load('union')['sha256']
    stats,times=execute(P,r,S,np.fromfile(path,dtype='<u4'),matrix()[:,:,0].copy())
    save(f'sliding{r}.json',dict(columns=['n','R','force','k','support','matched','S','whole',
         'any_retry','same_retry','same_count','shared_targets','shared_seeds'],rows=stats,seconds=times))
    print('mode',r,'seconds',times)


def compare():
    report=load('conditional')['profiles']
    rows=load('sliding0')['rows']+load('sliding1')['rows']
    assert len(rows)==len(RULES)==60
    data=matrix()[:,:,0]
    out=[]
    for j,row in enumerate(sorted(rows)):
        assert tuple(row[:4])==RULES[j]
        old=report[j]
        assert row[4:8]==[old['support'],old['matched_endpoints'],old['preimages_S'],old['weighted_hits']]
        whole,retry,same,n,shared,alias=row[7:]
        assert whole>=retry>=same>=len(data)
        _,mult=np.unique(data[:,j],return_counts=True)
        assert [len(mult),int(sum(mult>1)),int(sum(mult[mult>1]))]==[n,shared,alias]
        out.append(dict(rule=RULES[j],whole=whole,any_retry=retry,same=same,
                        outside_probability=(same-len(data))/(N-len(data)),
                        shared_targets=shared,ambiguous_seeds=alias))
    save('collision.json',dict(denominator_outside=N-len(data),profiles=out))
    for k in ('whole','any_retry','same','outside_probability','ambiguous_seeds'):
        values=[r[k] for r in out]
        print(k,min(values),max(values))


if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='tiny':
        tiny()
    elif mode=='compare':
        compare()
    else:
        census(int(mode))
