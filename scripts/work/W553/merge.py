"""Cross-check union lists on the post-opening relaxation."""
from pairs import *
from fault import contents


def merge(a,b,mode,out):
    r=subprocess.run([BIN/'merge',str(mode),'30',a,b,out],check=True,text=True,
                     stdout=subprocess.PIPE,timeout=600)
    *v,t=r.stdout.split()
    return dict(counts=list(map(int,v)),seconds=float(t),distinct=out.stat().st_size//16,
                sha256=hashlib.sha256(out.read_bytes()).hexdigest())


def controls(lane):
    a,b,c=[BIN/f'mergetest{lane}_{x}.bin' for x in range(3)]
    for i in range(24):
        rng=seed('merge',i)
        bank=rng.sample(range(83),30)
        for f in (a,b):
            vals=[sum(1<<j for j in rng.sample(bank,rng.randrange(18,31))) for _ in range(24)]
            vals.extend(sum(1<<j for j in rng.sample(range(83),rng.randrange(18,31))) for _ in range(24))
            write(f,vals)
        expected={x|y for x in contents(a) for y in contents(b) if pop(x|y)<=30}
        for mode in (0,1):
            merge(a,b,mode,c)
            assert contents(c)==expected and expected


def run_merge(mode):
    controls(mode)
    a=BIN/'suffix_4.bin'
    steps=[]
    for p in (6,2,5):
        c=BIN/f'union_{mode}_{p}.bin'
        v=merge(a,BIN/f'suffix_{p}.bin',mode,c)
        if p==6:assert v['counts'][:4]==json.loads((OUT/'suffix.json').read_text())['4-6'][0][:4]
        steps.append(v)
        print(mode,p,v,flush=True)
        a=c
        if not v['distinct']:break
    (OUT/f'unions_{mode}.json').write_text(json.dumps(steps)+'\n')


if __name__=='__main__':run_merge(int(sys.argv[1]))
