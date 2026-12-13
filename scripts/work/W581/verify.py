"""Cross-check compact W581 tables and record deterministic ignored inputs."""
import csv, json, hashlib
from pathlib import Path
from inputs import D,O,prior

def verify():
    receipt={}
    for p in [D/'queries']+[D/f'b{i}' for i in range(40)]:
        data=p.read_bytes()
        receipt[p.name]={'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
    info=json.loads((O/'inputs.json').read_text())
    lengths=info['lengths']
    seqs=[]
    with (D/'queries').open() as f:
        for i in range(1000):
            for j,k in enumerate(lengths):
                n,*x=map(int,f.readline().split())
                assert n==len(x)==k and prior.legal(x,info['head'])
                if i==0:seqs.append(x)
                assert sorted(x)==sorted(seqs[j])
        for _,r,p,n,action in info['controls']:
            a,b,k,*row=map(int,f.readline().split())
            assert (a+1,b,k)==(r,p,n)
            y,z=row[:k],row[k:]
            assert all(prior.legal(v,info['head']) for v in (y,z))
            assert sum(i!=j for i,j in zip(y,z))==1
            assert any((y[t]==y[u])==(action=='split') and (z[t]==z[u])!=(action=='split')
                       for t in range(k) for u in range(t))
        assert not f.read()
    starts=[sum(n-k+1 for n in info['runo_lengths']) for k in lengths]
    with (O/'screen.tsv').open() as f:
        rows=list(csv.DictReader(f,delimiter='\t'))
    assert len(rows)==200
    for i,row in enumerate(rows):
        rep,m=divmod(i,5)
        assert int(row['book'])==rep and int(row['mode'])==m
        assert int(row['starts'])==sum(starts)
        assert list(map(int,row['Ecounts'][:-1].split(',')))==[0]*9
        assert int(row['N1hits'])==(-1 if rep else 0)
        assert int(row['plants'])==(0 if rep else 24) and int(row['broken'])==0
        z=list(map(int,row['maxDistinct'][:-1].split(',')))
        assert len(z)==9 and all(a<b for a,b in zip(z,info['distinct']))
    def entries(name,label):
        return [s.split() for s in (O/name).read_text().splitlines() if s.startswith(label)]
    order=entries('orders.txt','')[1:10]
    hits=entries('exact.txt','panel ')
    assert len(hits)==9
    for i,(r,h) in enumerate(zip(order,hits)):
        assert int(r[1])==starts[i] and r[0]==h[1] and r[2]==h[2] and h[3]=='0'
    assert sum(int(x[2]) for x in hits)==8
    results={}
    for name in ['joint','dual','prices','charges','linesA','linesB']:
        for row in entries(name+'.txt',''):
            if not row:continue
            if row[0]=='minimum':k,v=row[1:3]
            elif name in ['joint','dual'] and row[0].isdigit():k,v=row[:2]
            else:continue
            vals=results.setdefault(k,{})
            vals[name]=int(v)
            assert len(set(vals.values()))==1
    print(results)
    (O/'manifest.json').write_text(json.dumps(receipt,indent=1)+'\n')
    sizes=[p.stat().st_size for p in O.iterdir() if p.is_file()]
    print('result bytes',sum(sizes),'largest',max(sizes))
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
if __name__=='__main__':verify()
