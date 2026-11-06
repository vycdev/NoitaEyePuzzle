"""Historical chained-host count-band replay; separate from fresh calibration."""
import json
import random
from rg1146_admin import ROOT,OUT,dump,clock
from rg1146_model import CHAIN,LENGTHS,spec
from rg1146_sat import solve


def run():
    clock('Pre-Eye chained count-band replay')
    rows=json.loads((ROOT/'results/chainkey_1144_20261106/COUNTGATE1144.json').read_text())['reports']
    prior=next(x for x in rows if x['label']=='DENSITY_QUAD__DELAY49_CT_LAST')
    trials=[]
    for item in prior['horizons']:
        r=random.Random(item['seed']);ct=[[r.randrange(83) for _ in range(n)] for n in LENGTHS]
        value=solve(spec(CHAIN),ct,readout=False)['first_death']
        assert value==item['unconditioned'],(item['seed'],value,item['unconditioned'])
        trials.append(dict(seed=item['seed'],old=item['unconditioned'],rebuilt=value,agrees=True))
    dump(OUT/'CHAIN_RANDOM_REPLAY1146.json',dict(agreements=len(trials),disagreements=0,trials=trials,
         law='Original1144 actual nine-body iid uniform framing; deterministic previous ciphertext-last carry.'))
    print('CHAIN OLD RANDOM',len(trials),'agree',flush=True)


if __name__=='__main__':run()
