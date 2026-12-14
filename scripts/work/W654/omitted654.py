from common654 import data, allmoves, save, cpu, digest
from screen654 import compare, b
from functools import lru_cache

def run():
    start=cpu()
    grids=[]
    for i,(p,r) in enumerate(data(),1):
        moves,status=allmoves(i,r)
        runs=[]
        for j,m in enumerate(moves,1):
            if j<=len(r['offers']): continue
            c,a,t=compare(p,m,27,30)
            runs.append([j,bool(c),sorted(a),t])
            if c or a: print('rival',i,j,len(a),flush=True)
            if j%100==0: print(i,j,cpu()-start,flush=True)
        grids.append(dict(pair=i,status=status,moves=len(moves),moveHash=digest(moves),runs=runs))
        save('omitted.json',dict(cpu=cpu()-start,grids=grids))
    print(sum(len(x['runs']) for x in grids),cpu()-start)

if __name__=='__main__':
    b.tables=lru_cache(maxsize=1)(b.tables)
    run()
