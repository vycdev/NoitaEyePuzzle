"""Run batch 47's X4 with the W778 sampling rule restricted to W794 readers."""
import time
from base import np, X, W, DK, rng, dump, CELLS, SPEC, READ, selected, A

if __name__ == '__main__':
    t = time.perf_counter()
    trial = selected('W778/forks.py',('outputs','encode','trial'),
                     dict(np=np,L=X.L,W=W,DK=DK,rng=rng,SPEC=SPEC,READ=READ))['trial']
    cells = {}
    for lang,m in CELLS:
        for k in range(1,5):
            row = trial('Hb'+str(m),lang+str(A[lang]),k)
            assert all(row['D.'+k] == row['D9.'+k] for k in ['SD','U0','U1'])
            cells[f'{lang}{m}/{k}'] = row
        print(lang,m,time.perf_counter()-t,flush=True)
    dump('forks',dict(n=2000,fields=['median','le4','censored'],cells=cells,
                      seconds=time.perf_counter()-t))
