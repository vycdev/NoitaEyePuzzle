from verify import build
import random
import time
import subprocess
from inputs import TMP,SEED,cells,books,save,OUT
from checks import encode,planted_key
import json


def plants():
    rng = random.Random(SEED)
    for lang,book,starts,_ in books():
        with (TMP/('frontier.'+lang)).open('wb') as f:
            for cell in cells():
                key = planted_key(rng,max(book)+1)
                n = 2 if cell.frame==1 else 0
                i,j = next((i,j) for i in starts[:512] for j in starts[:512]
                           if book[i:i+n]==book[j:j+n] and book[i+n]!=book[j+n])
                x,y = [encode(cell,book[t:t+64],key) for t in (i,j)]
                assert x[:n]==y[:n] and x[n]!=y[n]
                f.write(x+y)


if __name__=='__main__':
    exe = build('frontier')
    start = time.perf_counter()
    plants()
    res = {}
    primary = json.loads((OUT/'full.json').read_text())['eyes']
    proc = subprocess.Popen([exe],cwd=TMP,stdout=subprocess.PIPE,text=True)
    for line in proc.stdout:
        l,c,cap,visits,joins,queries,joint,fixed,*counts = map(int,line.split())
        name = list(cells())[c].name+'-'+('EN','FI')[l]
        assert len(counts)==45
        if not cap:
            assert counts[0]==primary[name]['local'][1]['hits']
        print(name,cap,visits,joins,queries,joint,fixed,counts[:6],flush=True)
        res[name] = dict(cap=cap,visits=visits,joins=joins,queries=queries,joint=joint,
                         E1_with_20=fixed,E4_paths_20_64=counts)
    assert proc.wait()==0 and len(res)==24
    save('frontier',dict(cells=res,plants=24,seconds=time.perf_counter()-start))
