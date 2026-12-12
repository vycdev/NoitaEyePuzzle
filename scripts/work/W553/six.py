"""Six-state validation and enumeration. One process per panel."""
from join import read,rows_for,rooted,certificate,plant,w539,OUT,BIN
from main import pop
import hashlib,json,subprocess,sys,time


def run(row,m,rev,dest,limit=30,cap=0):
    r=subprocess.run([BIN/'six',str(m),str(rev),str(limit),'0',str(cap),dest],
                     input=' '.join(map(str,[len(row)]+list(row))),text=True,
                     stdout=subprocess.PIPE,timeout=2100,check=True)
    t,n,ok,distinct,a,b,k,win,dt=r.stdout.split()
    assert int(t)==(cap or rooted(m)) and int(n)==int(t)*4**m
    if win!='-':assert certificate(rows_for(row,win))['complete']==int(b)
    else:assert int(distinct)==0
    digest=hashlib.sha256()
    with dest.open('rb') as f:
        for buf in iter(lambda:f.read(1024**2),b''):digest.update(buf)
    assert dest.stat().st_size==16*int(distinct)
    return dict(transitions=int(t),rooted=int(n),passes_return=int(ok),distinct=int(distinct),
                forced=int(a),complete=int(b),passes27=int(k),win=win,seconds=float(dt),
                sha256=digest.hexdigest())


def controls():
    dest=BIN/'check.bin'
    for i in range(24):
        row=plant(i)[0][i%9]
        v=[run(row,3,j,dest) for j in range(2)]
        assert v[0]['sha256']==v[1]['sha256'] and v[0]['passes27']>0
    for p in (4,5):
        row=w539.eyes()[p]
        prev=json.loads((OUT/f'cat_{p}_5.json').read_text())
        ref=b''.join(x.to_bytes(16,'little') for x in sorted(
            int(s.split()[0]) for s in (BIN/f'masks_{p}_5.txt').read_text().splitlines()))
        for j in (0,1):
            v=run(row,5,j,dest)
            assert dest.read_bytes()==ref and v['complete']==prev['complete']
            assert v['passes27']==prev['passes'][0] and v['forced']==prev['returns']
            assert v['passes_return']==sum(c for a,b,c in prev['hist'] if a<=30)
            print(p,j,v,flush=True)
        for mask in read(p,4):
            assert pop(mask)<=30
    print('validated',flush=True)


def panel(p):
    row=w539.eyes()[p]
    checks=[]
    for rev in (0,1):
        dest=BIN/f'six_{p}_{rev}.bin'
        v=run(row,6,rev,dest)
        print(p,rev,v,flush=True)
        checks.append(v)
        (OUT/f'six_{p}.json').write_text(json.dumps(checks)+'\n')
        if rev:
            assert all(v[k]==checks[0][k] for k in v if k not in ('seconds','win'))
            dest.unlink()


if __name__=='__main__':
    if len(sys.argv)==1:controls()
    else:panel(int(sys.argv[1]))
