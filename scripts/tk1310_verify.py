"""Independent correctness controls for the optimized necessary-chart test."""
from tk1310_run import *

def run():
    clock('fast_correctness_before');rng=random.Random(1310040000000);tiny=0;full=0;truth=[]
    for case in range(120):
        lens=[rng.randrange(3,8) for _ in range(3)];ct=[[rng.randrange(7) for _ in range(n)] for n in lens]
        ws=[]
        for k in range(rng.randrange(1,10)):
            i,j=sorted(rng.sample(range(3),2));s=rng.randrange(lens[i]);t=rng.randrange(lens[j]);n=rng.randrange(1,min(lens[i]-s,lens[j]-t)+1)
            ws.append(dict(id=k,i=i,s=s,j=j,t=t,n=n))
        inst=Instance(ct,ws,[],n=7)
        for holes in ([],rng.sample(inst.cells,min(1,len(inst.cells))),rng.sample(inst.cells,min(2,len(inst.cells)))):
            fast=inst.fastclose(holes);native=inst.oracle(holes)['close'];slow=independent(ct,ws,[],holes,n=7)['survives']
            assert fast==native==slow,('TINY_DISAGREEMENT',case,holes);tiny+=1;truth.append(fast)
    contracts=read(ROOT/'results/editcells_1267_20261110/REPAIRED_CONTRACT.json')['selections']
    for tag in ('S3','U'):
        br=contracts[tag];inst=Instance(eye(),br['original_windows'],br['background'])
        for holes in br['optimal_edit_sets']:
            assert inst.fastclose(holes);full+=1
        for _ in range(20):
            holes=rng.sample(inst.cells,rng.randrange(4))
            assert inst.fastclose(holes)==inst.oracle(holes)['close']==independent(eye(),br['original_windows'],br['background'],holes)['survives'];full+=1
    corpus=corpora();plants=[]
    for k in range(12):
        law=('L1249','W8','C0nd')[k%3];lang='en' if k<6 else 'fi'
        solver,answer=packet(law,lang,'T' if k%2 else 'P',1310041000000+k,corpus,k%2,q=.5)
        ws=[dict(w,id=j) for j,w in enumerate(solver['detected_windows'])]
        inst=Instance(solver['ciphertext'],ws,geometry()['S3']['fixed_background'])
        for holes in ([],geometry()['S3']['edit_cells'],rng.sample(inst.cells,min(3,len(inst.cells)))):
            assert inst.fastclose(holes)==inst.oracle(holes)['close']==independent(solver['ciphertext'],ws,inst.base,holes)['survives'];full+=1
        plants.append(dict(law=law,language=lang,**roundtrip(solver,answer)))
    dump('FAST_CORRECTNESS',dict(passed=True,tiny_three_way_checks=tiny,tiny_survive=sum(truth),tiny_reject=len(truth)-sum(truth),full_size_checks=full,plants=plants,capacity_change='Proof bitset4096 instead1024; no extraction or closure rule changes.',optimization='Same mode0 closure without provenance or JSON maps for candidates that survive. Invalid candidates use original proof supports. Every saved Eye branch and mixed positive/negative fresh controls replay.'))
    clock('fast_correctness_checkpoint',tiny=tiny,full=full)

if __name__=='__main__':run()
