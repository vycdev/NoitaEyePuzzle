"""Reconcile the two arbitrary-carry searches and verify witnesses."""
from draws import *
import subprocess
import itertools


def run(tags):
    data = ''.join(' '.join(map(str,[i,j,len(t),*t]))+'\n' for i,j,t in tags)
    result=[]
    for name in ['fragment','fragment_back']:
        out=subprocess.check_output([str(BULK/name)],input=data,text=True).splitlines()
        assert len(out)==5
        result.append(dict(cpu=float(out[-1]),rows=[list(map(int,t.split())) for t in out[:4]]))
    for f,r in zip(result[0]['rows'],result[1]['rows']):
        assert f[3:]==r[3:],(f,r)
        print(f,r,flush=True)
    return result


def main():
    books=samples.load_books()
    tags=[(i,j,books[l][j]) for i,(l,band) in enumerate(itertools.product(('EN','FI'),DEVELOPMENT))
          for j in band]
    # Positive controls at both parities with a zero-state ambiguity.
    fixtures=[(i,i,bytes([27]*i+[0]*(40+2*i)+[18,12,28])) for i in range(4)]
    controls=run(fixtures)
    assert all(r[3]>=20+i for i,r in enumerate(controls[0]['rows']))
    results=run(tags)
    for i,rec in enumerate(results[0]['rows']):
        if rec[3]==19:
            continue
        n,j,t,a,b,c,e,u,v=rec[3:]
        assert (a,b)!=(c,e)
        text=next(x for k,l,x in tags if k==i and j==l)[t:t+2*n]
        assert len(text)==2*n
        z=running.mix(text,(a,b),(u,v))
        alt=running.restore(z,(c,e),(u,v))
        assert max(alt)<29
        assert audit.scan(alt,c,e,False,(u,v))==audit.scan(text,a,b,False,(u,v))==z
    write(OUT/'fragment.json',dict(controls=controls,results=results))


if __name__=='__main__':
    main()
