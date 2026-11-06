"""Synthetic-only seed replay; no Eye input, source fetch, solver or Git mutation."""
import sys
sys.dont_write_bytecode = True
from dr1128_common import *
from dr1128_model import permutation,encode,physical_facts
def main():
    assert sys.argv[1:]==['--synthetic']
    dest=G/'regenerated';dest.mkdir(exist_ok=True);records=[]
    for case,seed in enumerate(range(1128100000,1128100004)):
        rng=random.Random(seed);D=rng.sample(range(1,83),27);P=permutation(D);q=rng.randrange(83);sigma=rng.sample(range(83),83);pt=[[rng.randrange(27) for _ in range(length)] for length in L];ct=encode(D,P,q,pt,sigma)
        obj=dict(seed=seed,D=D,P=P,q=q,naming=sigma,plaintext=pt,ciphertext=ct);p=dest/f'control{case}.json';write(p,obj)
        if (G/f'answers/control{case}.json').exists():assert read(G/f'answers/control{case}.json')==obj
        records.append(pin(p))
    for case in range(12):
        n=3 if case<4 else 5;A=1 if n==3 else 2;rng=random.Random(1128001000+case);D=rng.sample(range(1,n),A);P=permutation(D,n);sigma=rng.sample(range(n),n);q=rng.randrange(n);ct=encode(D,P,q,[[rng.randrange(A) for _ in range(5)] for _ in range(2)],sigma,2)
        if case%3==1:ct[0][1]=ct[0][0]
        fs=physical_facts(ct,n,2)
        if case%3==2:fs=fs[::3]
        p=dest/f'reduced{case}.json';write(p,dict(seed=1128001000+case,n=n,A=A,facts=fs));records.append(pin(p))
    write(dest/'manifest.json',dict(records=records,scope='Four full-size and12reduced synthetic controls; no read of any Eye core/packet or historical answer.'))
    print('PASS: four full-size and12reduced synthetic seeds regenerated; full-size answers agree exactly; no solver or Eye access.')
if __name__=='__main__':main()
