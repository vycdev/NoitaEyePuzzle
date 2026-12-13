"""Audit the singleton quotient and the joint pruning on uncompressed cases."""
from pathlib import Path
import io,itertools,json,subprocess,time
from joint import packet
from replay import read,out
from signs import rng,base
from roles import versions


def checks():
    buf=io.StringIO()
    for x in read():
        print(len(x),*x,file=buf)
    n=0
    for i in range(1,10001):
        r=rng('jointcheck',i)
        w=[]
        for word in 'SEEK THE END TELEPORT YOUR REWARD'.split():
            chars=list(word)
            r.shuffle(chars)
            w.append(''.join(chars))
        s=''.join(w)
        print(i,0,s,file=buf)
        if i<=512:
            original={(tuple(base.code(t)),tuple(pos)) for _,t,pos,_ in versions(w)}
            for pair in ('SK','LP','YU','WA'):
                permuted=[u.translate(str.maketrans(pair,pair[::-1])) for u in w]
                assert original=={(tuple(base.code(t)),tuple(pos)) for _,t,pos,_ in versions(permuted)}
            if original:
                z,pos=r.choice(sorted(original))
                y=[66]
                names=r.sample([k for k in range(83) if k!=66],40)
                for j,u in enumerate(z):
                    if j and pos[j]-pos[j-1]>1:
                        y.append(names[-1])
                    y.append(names[u])
                assert base.legal(y)
                n+=1
                print(-i,1,s,len(y),*y,file=buf)
    raw=subprocess.check_output(['generated/work_W601/joint_check'],input=buf.getvalue(),text=True)
    data=[list(map(int,s.split())) for s in raw.splitlines()]
    assert len(data)==10000+n
    return dict(plants=n,positives=sum(i>0 and h>0 for i,a,b,h in data),
                all_forms=sum(a for i,a,b,h in data),through_filter=sum(b for i,a,b,h in data),
                full=sum(h for i,a,b,h in data))


def summary():
    _,a,b,c=packet()
    rows=[]
    for lo in (0,108):
        lines=Path(f'generated/work_W601/part{lo}.txt').read_text().splitlines()
        assert len(lines)==108
        rows.extend([list(map(int,r.split())) for r in lines])
    assert [z[0] for z in rows]==list(range(len(a)))
    sums=[sum(col) for col in zip(*rows)]
    assert sums[1:4]==[154430,1496880,209536]
    assert [r[4] for r in rows[:4]]==[32187,51427,22622,18632]
    assert [sums[5]*2,sums[6]*2,sums[7]*4]==[16,294,960]
    return dict(rows=rows,total=16*len(a)*len(b)*len(c),hits=16*sums[4],
                finalists=rows[107][-1]+rows[-1][-1])


if __name__=='__main__':
    start=time.monotonic()
    report=checks()
    print(report,time.monotonic()-start,flush=True)
    data=summary()
    data['checks']=report
    (out/'joint.json').write_text(json.dumps(data))
    print(data['hits'],data['total'],data['finalists'],data['hits']/data['total'])
