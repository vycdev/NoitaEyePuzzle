"""Independent exact decoder-table sums and finite seed replay."""
from sj1042_common import *
import numpy as np,subprocess
def main():
    clock('closeout_generator_check_begin');maximum=0.;n=0;replays=[]
    meta=read(ROOT/'results/language_naming_1013_20261104/MODELS1013.json')
    for A in [27,30]:
        m=next(m for m in meta['models'] if m['A']==A);assert sha(m['path'])==m['sha256'];lp=np.memmap(m['path'],dtype='<f4',mode='r');off={k:sum(A**j for j in range(1,k)) for k in range(1,6)}
        rows=[]
        for phase in ['pilot','reference']:rows.extend(map(json.loads,(G/'packets'/f'{phase}_A{A}.jsonl').open()))
        rows=[r for r in rows if r['kind'] in ['S4','S5']]
        for r in rows:
            a=np.array([ABC[A].index(c) for c in r['text']],dtype=np.int64);terms=[]
            for k in range(1,min(4,len(a))+1):
                ix=0
                for v in a[:k]:ix=ix*A+int(v)
                terms.append(float(lp[off[k]+ix]))
            if len(a)>=5:
                code=np.zeros(len(a)-4,dtype=np.int64)
                for j in range(5):code=code*A+a[j:j+len(code)]
                terms.append(float(np.sum(lp[off[5]+code],dtype=np.float64)))
            exact=math.fsum(terms);err=abs(exact-r['decoder_log_score']);maximum=max(maximum,err);assert err<.01,(r['id'],exact,r['decoder_log_score']);n+=1
        chosen=[r for r in rows if r['phase']=='pilot' and r['length']==110 and r['index']<2];requests=[]
        for r in chosen:requests.append(f'{r["id"]} {"sample" if r["kind"]=="S4" else "beam"} {r["length"]} {r["allowed_letters"]} {r["beam"]} {r["seed"]}')
        run=subprocess.run([str(G/'adversary'),str(A),m['path']],input='\n'.join(requests)+'\n',text=True,capture_output=True,check=True)
        expected={r['id']:r for r in chosen}
        for line in run.stdout.splitlines():
            name,val,code=line.split();text=''.join(ABC[A][ord(c)-65] for c in code);assert text==expected[name]['text'];replays.append(name)
    write(R/'GENERATOR_CHECK1042.json',dict(status='PASS',independent_character_scores=n,maximum_log_score_rounding_error=maximum,exact_seed_replays=replays,
       tolerance='.01 covers six-significant-digit C++ printed scores; sums are independently recomputed from pinned Float32 table in Float64.',models=meta['models']))
    clock('closeout_generator_check_complete',scores=n,replays=len(replays))
if __name__=='__main__':main()
