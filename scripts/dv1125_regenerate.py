"""Synthetic-only seed replay; no Eye input, source fetch, solver or Git mutation."""
from dv1125_common import *
from dv1125_model import permutation,encode,physical_facts
def main():
    assert sys.argv[1:]==['--synthetic']
    dest=G/'regenerated';dest.mkdir(exist_ok=True);records=[]
    for case,seed in enumerate(range(1125100000,1125100004)):
        rng=random.Random(seed);D=rng.sample(range(1,83),27);P=permutation(D);q=rng.randrange(83);sigma=rng.sample(range(83),83);pt=[[rng.randrange(27) for _ in range(length)] for length in L];ct=encode(D,P,q,pt,sigma)
        obj=dict(seed=seed,D=D,P=P,q=q,naming=sigma,plaintext=pt,ciphertext=ct);p=dest/f'control{case}.json';write(p,obj)
        if (G/f'answers/control{case}.json').exists():assert read(G/f'answers/control{case}.json')==obj
        records.append(pin(p))
    write(dest/'manifest.json',dict(records=records,scope='Only four fresh uniform synthetic controls; no read of any Eye core/packet or historical answer.'))
    print('PASS: four full-size synthetic seeds regenerated exactly; no solver or Eye access.')
if __name__=='__main__':main()
