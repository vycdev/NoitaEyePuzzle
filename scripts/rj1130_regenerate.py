"""Synthetic-only seed regenerator; never opens an Eye packet or historical truth."""
from rj1130_sources import *
from rj1130_rejoin import ACTIVE

def main():
    assert sys.argv[1:]==['--synthetic-only']
    target=G/'regenerated';target.mkdir(exist_ok=True);rows=[]
    for m in ACTIVE:
        for c in range(4):
            p=plant(m,c,1130100000+c);old=read(G/f'answers/control_{m}_{c}.json');out=target/f'control_{m}_{c}.json';write(out,p);assert out.read_bytes()==(G/f'answers/control_{m}_{c}.json').read_bytes()
            nc,prov=strict_null(p['ciphertext'],1130150000+c);prior=read(G/f'inputs/control_null_{m}_{c}.json');assert prior==json.loads(json.dumps(dict(ciphertext=nc,provenance=prov)))
            rows.append(dict(model=m,case=c,seed=p['seed'],exact_replay=True,output=pin(out)))
    for m in read(R/'PILOT_FREEZE1130.json')['selected']:
        for c in range(2):
            p=plant(m,c,1130200000+100*MODELS.index(m)+c,free=True);out=target/f'free_pilot_{m}_{c}.json';write(out,p);assert out.read_bytes()==(G/f'answers/free_pilot_{m}_{c}.json').read_bytes();rows.append(dict(model=m,case=c,seed=p['seed'],exact_replay=True,output=pin(out)))
    write(G/'synthetic_regeneration.json',dict(status='PASS',rows=rows,Eye_accesses=0));print('PASS synthetic-only46plant replays;44strict null replays;Eye accesses0')
if __name__=='__main__':main()
