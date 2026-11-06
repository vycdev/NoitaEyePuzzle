"""Exact historical count-band seed replay through the rebuilt SAT consumer."""
import json
import random
from rg1146_admin import ROOT,OUT,dump,clock
from rg1146_model import NAMES,spec
from rg1146_sat import solve


def run():
    clock('Pre-Eye Stage1 historical random-method replay')
    old=json.loads((ROOT/'results/marathon96_1141_20261106/COUNTGATE_DESIGNS1141.json').read_text())['reports']
    rows=[]
    for i,name in enumerate(NAMES):
        trials=[]
        for prior in old[i]['horizons']:
            seed=prior['seed'];rng=random.Random(seed)
            result=solve(spec(name),[[rng.randrange(83) for _ in range(1027)]],readout=False)
            actual=result['first_death'];expected=prior['unconditioned']
            assert actual==expected,(name,seed,actual,expected)
            trials.append(dict(seed=seed,old=expected,rebuilt=actual,agrees=True))
        rows.append(dict(design=name,trials=trials));print('OLD RANDOM',name,len(trials),'agree',flush=True)
    dump(OUT/'OLD_RANDOM_REPLAY1146.json',dict(rows=rows,agreements=sum(len(x['trials']) for x in rows),disagreements=0,
         method='Original count helper used a single1027-cell body0 string; Random(seed).randrange83. No original counting/solver function executed. This replay checks its exact values; the fresh actual-nine-body bands remain the frozen Eye comparison.',
         conditioning='No numeric fixed cells, so conditional/unconditional laws identical; no Eye data used.'))
    clock('Pre-Eye historical random-method replay complete')


if __name__=='__main__':run()
