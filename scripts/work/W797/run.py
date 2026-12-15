"""One paired run over just the unexamined interval. The parent owns the cap."""
from common import *

def route(which):
    t0=time.monotonic()
    cpu=time.process_time()
    name=ROUTES[which]
    scanner=Scanner(which)
    eyes=f.inputs()
    yy=pair_ranks(eyes,f.DECKS,which)
    scanner.load(yy)
    result=dict(route=name,block=BLOCK[which],inputs=signature(b''.join(map(f.flat,yy))),
                cells=CELLS,order=ORDER,chunks=[])
    folder=TMP/name
    folder.mkdir(exist_ok=True)
    for k in (range(len(CHUNKS)) if which==0 else reversed(range(len(CHUNKS)))):
        a,b=CHUNKS[k]
        counts,hits=scanner.scan(a,b,t0+3898)
        (folder/f'{k}.bin').write_bytes(hits)
        result['chunks'].append(dict(index=k,left=a,right=b,counts=counts,
                                     bytes=len(hits),sha256=signature(hits)))
        result.update(cpu=time.process_time()-cpu,wall=time.monotonic()-t0)
        dump(name,result)
        if len(result['chunks'])%10==0 or len(result['chunks'])==len(CHUNKS):
            print(name,len(result['chunks']),round(result['wall'],2),flush=True)

def launch():
    checks=read('controls')
    assert len(checks['practice'])==48 and len(checks['nulls'])==16
    assert checks['old']['interval']==[0,L]
    assert not any((OUT/(k+'.json')).exists() for k in ROUTES)
    start=utc()
    t0=time.monotonic()
    jobs=[subprocess.Popen([sys.executable,'-B',__file__,k]) for k in ROUTES]
    try:
        for j in jobs:
            assert j.wait(timeout=max(0,3900-(time.monotonic()-t0)))==0
    finally:
        for j in jobs:
            if j.poll() is None:
                j.kill()
            j.wait()
        elapsed=time.monotonic()-t0
        dump('paired',dict(start=start,end=utc(),elapsed=elapsed,cap=3900,
                           codes=[j.returncode for j in jobs]))
    assert elapsed<=3900

if __name__=='__main__':
    if len(sys.argv)==1:
        launch()
    else:
        route(ROUTES.index(sys.argv[1]))
