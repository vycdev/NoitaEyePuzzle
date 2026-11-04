"""Offline seeded source/null reconstruction; never invokes an Eye search."""
from wm1021_common import *
from wm1021_designs import *
import ctypes as C
def strong(parent,seed):
    from wm1021_nulls import independent_blocks,masks,arr,library
    hits=independent_blocks(parent);mask,fixed=masks(parent,hits,PAIRS)
    for b in [0,1]:fixed[OFF[b]:OFF[b]+L[b]]=[1]*L[b]
    out=arr([0]*1027);perm=arr([0]*83);info=arr([0]*11)
    assert library().null759(arr(sum(parent,[])),arr(mask),arr(fixed),arr(OFF),arr(L),seed,out,perm,info)==0
    null=[list(out[o:o+n])for o,n in zip(OFF,L)]
    assert null[:2]==parent[:2]
    assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(parent,null))
    assert all(a!=b for row in null for a,b in zip(row,row[1:]))
    assert all(pattern(null[b][s:s+n])==pattern(null[c][t:t+n])for b,s,c,t,n in PAIRS)
    validate_framing(null)
    return null
def main():
    assert (R/'PILOT_OUTPUT_SEAL1021.json').exists(),'Wait until outputs seal'
    clock('stage5_regeneration_before')
    from wm1021_plants import make
    destination=G/('regeneration_'+datetime.datetime.now(datetime.timezone.utc).strftime('%H%M%S'))
    destination.mkdir();records=[]
    for item in read(R/'PILOT_INPUT_SEAL1021.json')['plants']:
        p=read(G/'inputs'/(item['tag']+'.json'));saved=read(G/'answers'/(item['tag']+'.json'))
        book=next(b for b in read(R/'SOURCES1021.json')['books']if b['book']==p['book'])
        source=(ROOT/book['path']).read_text();ans,ct=make(source,p['A'],p['seed'],spec=p['spec'])
        ans['book']=book
        def scientific(z):return {k:v for k,v in z.items()if not k.endswith('_seconds')}
        assert digest(scientific(ans))==digest(scientific(saved)),item['tag']
        assert ct==p['ciphertext']
        original=ans['original'];crib=[row[:n]for row,n in zip(original,SHAPE)];rng=random.Random(p['seed']+20000);A=p['A']
        for row in crib:
            old=row[-1]
            groups=['vw','ck']+(['aäå','oö']if A==30 else[])
            choices=[a for a in range(A)if a!=old and not any(ABC[A][a]in g and ABC[A][old]in g for g in groups)]
            row[-1]=rng.choice(choices)
        assert crib==p['front_crib']and known([r+[-1]*(n-len(r))for r,n in zip(crib,L)],SHAPE,p['spec'])==p['mapped_crib']
        j=read(R/'DESIGNS1021.json')['selected_pilots'].index(item['design']);i=int(item['tag'][-1])
        null=strong(ct,1021200000+1000*j+i)
        assert null==read(G/'inputs'/(item['tag']+'_null.json'))['ciphertext']
        write(destination/(item['tag']+'.json'),dict(ciphertext=ct,answer=ans,null=null))
        records.append(dict(tag=item['tag'],source_key_plaintext_ciphertext_equal=True,crib_equal=True,strong_null_equal=True,
            record_sha256=sha(destination/(item['tag']+'.json'))))
    write(R/'REGENERATION1021.json',dict(passed=True,plants=16,strong_nulls=16,records=records,
        directory=str(destination.relative_to(ROOT)),comparison='Every non-clock source/key/plaintext/ciphertext/seed field, exact crib and null arrays. No native search is repeated.'))
    clock('stage5_regeneration_checkpoint',plants=16,nulls=16)
if __name__=='__main__':main()
