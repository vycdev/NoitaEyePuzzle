import json, pathlib, random, time
from scipy.stats import binom
from reducer646 import exact_p, reduce_pairs
P = pathlib.Path(__file__).resolve().parent
G = P / 'generated'

def run():
    t = time.monotonic()
    critical = [[exact_p(k, n-k) <= .05 for k in range(n+1)] for n in range(257)]
    def exact(p, q):
        return sum(binom.pmf(n,256,p+q)*sum(binom.pmf(k,n,p/(p+q)) for k in range(n+1) if critical[n][k]) for n in range(257))
    rng=random.Random(646000777); N=10000; counts=[0,0]
    with (G/'power_cohorts.jsonl').open('w') as f:
        for law,(p,q,both) in enumerate(((.12,.03,.03),(.075,.075,.03))):
            for cohort in range(N):
                u=[rng.random() for _ in range(256)]
                pairs=[(1,0) if x<p else (0,1) if x<p+q else (1,1) if x<p+q+both else (0,0) for x in u]
                f.write(json.dumps({'law':law,'cohort':cohort,'pairs':pairs},separators=(',',':'))+'\n')
    with (G/'power_cohorts.jsonl').open() as f:
        for line in f:
            row=json.loads(line); counts[row['law']]+=reduce_pairs(row['pairs'])['verdict']=='CONTRAST_REPLICATES'
    out={'n':256,'cohorts_per_law':N,'seed':646000777,'exact_power':exact(.12,.03),'exact_size':exact(.075,.075),'simulated_power':counts[0]/N,'simulated_size':counts[1]/N,'seconds':time.monotonic()-t,'scope':'paired endpoint reducer only; full production report/runner not yet implemented'}
    (P/'POWER_PARTIAL.json').write_text(json.dumps(out,indent=2)+'\n'); print(out,flush=True)
if __name__=='__main__':run()
