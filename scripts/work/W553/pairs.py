"""Validate joins, then intersect six-state banks with independent lower-state catalogues."""
from memory import *
from join import read


def write(dest,values):
    with dest.open('wb') as f:
        for x in sorted(set(values)):f.write(x.to_bytes(16,'little'))


def match(left,right,k,modes):
    results=[]
    for mode in modes:
        proc=subprocess.run([BIN/'pairs',str(mode),str(k),left,right],text=True,check=True,
                            stdout=subprocess.PIPE,timeout=2100)
        *stats,seconds=proc.stdout.split()
        record=list(map(int,stats))+[float(seconds)]
        if results:assert results[0][:4]==record[:4]
        results.append(record)
    return results


def validate():
    paths=[BIN/f'pos{p}.bin' for p in (4,5)]
    tests=[]
    for i in range(24):
        packet,_,table,starts,bank=plant(i)
        rng=seed('pairs',i)
        for p,path in zip([4,5],paths):
            x=reduce_rows(scan(packet[p],table,starts[p])[0])[0]
            vals=[x]
            for j in range(80):
                vals.append(sum(1<<j for j in rng.sample(bank,len(bank)-rng.randrange(4))))
                vals.append(sum(1<<j for j in rng.sample(range(83),len(bank)-rng.randrange(4))))
            write(path,vals)
        trial=match(*paths,len(bank),range(3))
        assert trial[0][1]>0
        tests.append(trial[0][1])
    for n in range(1,7):
        for path in paths:write(path,range(1<<n))
        for k in range(1,n+1):
            trial=match(*paths,k,range(3))
            assert trial[0][1]==sum(math.comb(n,j)*3**j for j in range(k+1))
    for p,path in zip([4,5],paths):write(path,read(p,5))
    test5=match(*paths,30,range(3))
    assert test5[0][1]==0
    return dict(positive=tests,small=21,five=test5)


def real():
    paths=[]
    summaries=[]
    for p in (4,5):
        path=BIN/f'upto6_{p}.bin'
        dest=BIN/f'six_{p}_0.bin'
        refs=json.loads((OUT/f'six_{p}.json').read_text())
        assert len(refs)==2
        write(path,read(p,5))
        digest=hashlib.sha256()
        with path.open('ab') as out,dest.open('rb') as f:
            for buf in iter(lambda:f.read(1024**2),b''):
                digest.update(buf)
                out.write(buf)
        assert all(r['sha256']==digest.hexdigest() for r in refs)
        paths.append(path)
        summaries.append([path.stat().st_size//16,refs[0]['distinct']])
    checks=match(*paths,30,[0,1])
    return dict(input_counts=summaries,checks=checks)


if __name__=='__main__':
    data=validate()
    print(data,flush=True)
    data.update(real())
    print(data['checks'],flush=True)
    (OUT/'pairs.json').write_text(json.dumps(data)+'\n')
