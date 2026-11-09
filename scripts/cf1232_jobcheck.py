"""Independent table/scalar replay controls for later read-only job collection."""
from cf1232_common import *
from cf1232_job import replay
import functools
DESIGNS={'PROUHET13':13,'BEATTY17':17,'COSTAS19':19,'STERN17':17}
defs(ROOT/'scripts/m101_1175_models.py',{'permutation','fractions'},globals())
defs(ROOT/'scripts/m97_1149_models.py',{'chart'},globals())
def main():
    clock('job_collection_replay_controls');cfg=read(ROOT/'results/letterphase_1180_20261107/DECODER_FREEZE1180.json')['model'];rows=[]
    for i in range(20):
        rng=random.Random(6123380000+i);key={k:rng.choice(cfg[v]) for k,v in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]};key['offsets']=[rng.choice(v)for v in cfg['body_offsets']]
        tau=[rng.randrange(6)for _ in range(27)];sig=rng.sample(range(83),83);pt=[[rng.randrange(27)for _ in range(n)]for n in L];ct=[]
        for b,row in enumerate(pt):
            rr=[]
            for t,a in enumerate(row):
                base=t if t<49 else t-[54,57,60,50,52,54,56,58,60][b]+key['offsets'][b]
                h=(base+(tau[row[t-1]]if t else 0))%key['period']+key['period']*key['rank'];p=permutation('PROUHET13',h%13,h//13)
                raw=(key['multiplier']*pow(a+1,key['power'],83)+key['shift'])%83;z=p[raw]
                if t>=49:z=chart(b)[z]
                rr.append(sig[z])
            ct.append(rr)
        assert replay(dict(key=key,tau=tau,sigma=sig,plaintext=pt))==ct
        rows.append(dict(seed=6123380000+i,cells=1027,table_scalar_equal=True))
    from cf1232_readability import score
    s=(G/'books/TRAIN11.txt').read_text();off=list(itertools.accumulate([0]+L))[:-1];pt=[[ABC.index(c)for c in s[1000+o:1000+o+n]]for o,n in zip(off,L)];sf=score(pt)
    old=read(ROOT/'results/marathon84_1073_20261105/SCORER1073.json')['control'];assert all(abs(sf[k]-old[k])<1e-7 for k in sf)
    dump('JOBCOLLECT_REPLAY_CONTROLS1232',dict(utc=utc(),status='PASS',random_keys=20,cells=20540,rows=rows,unchanged_A27_control=sf,Eye_job_outputs_read=0,gate_credit=False))
    checkpoint('stage4 independent scalar replay20540 synthetic cells and pinned A27 control')
if __name__=='__main__':main()
