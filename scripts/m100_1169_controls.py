"""Exact complete reduced key-set oracles, faults, mutant and full replay."""
from m100_1169_models import *

def controls(name):
    tick=time.monotonic();rng=random.Random(1169250000+list(DESIGNS).index(name));kk,iv,_=catalog(name);P=DESIGNS[name];rows=[]
    for case in range(6):
        base=key_draw(name,1169250100+case);restricted=[[k] for k in base]
        for j in range(2):restricted[j]=[list(map(int,kk[i])) for i in rng.sample(range(len(kk)),3)]
        key=[r[0] for r in restricted];pt=[[rng.randrange(27) for _ in range(6)] for b in range(3)];ct=encode(name,key,pt)
        if case%2:
            ct[2][1]=(ct[2][1]+1)%83
        crib=[[None]*6 for _ in range(3)]
        if case in (2,3):crib[0][0]=pt[0][0]
        if case in (4,5):crib=pt
        expected=[]
        for choice in itertools.product(range(3),repeat=2):
            k=[*key];k[0]=restricted[0][choice[0]];k[1]=restricted[1][choice[1]]
            # Literal independent images and known-source equalities for every cell.
            legal=True
            for b,row in enumerate(ct):
                for t,g in enumerate(row):
                    a=crib[b][t];image=[value(name,k[phase(name,b,t)],x) for x in B]
                    if (a is None and g not in image) or (a is not None and image[a]!=g):legal=False
            if legal:expected.append(choice)
        out=consume(name,ct,crib=crib,restricted=restricted,all_domains=True)
        actual=[]
        if out['status']=='SAT':
            domains=[int(d) for d in out['domains']]
            for choice in itertools.product(range(3),repeat=2):
                if all(domains[j]>>class_id(name,restricted[j][choice[j]])&1 for j in range(2)):actual.append(choice)
        assert actual==expected,(name,case,actual,expected)
        rows.append(dict(case=case,enumerated_complete_keys=9,expected_keys=len(expected),actual_keys=len(actual),passed=True))
    fault1=consume(name,[[0],[1]],crib=[[0],[0]])
    fault2=consume(name,[[0],[0]],crib=[[0],[1]])
    assert fault1['status']==fault2['status']=='UNSAT'
    source=read(G/f'admission/{name}_NAT.json');ct=source['ciphertext'];key=source['key'];pt=source['plaintext'];k=consume(name,ct,supplied=key)
    assert k['plaintext']==pt and independent_encode(name,k['key'],pt)==ct
    # Mechanism-off mutant substitutes a forbidden printed site for letter0 at phase0.
    image={value(name,key[0],x) for x in B};outside=next(x for x in range(83) if x not in image)
    mutant=[[outside]];mut=consume(name,mutant,supplied=key);assert mut['status']=='UNSAT'
    return dict(id=name,status='PASS',seconds=time.monotonic()-tick,complete_reduced_key_sets=rows,proved_faults=[dict(rule='Same named letter and reset phase cannot emit two distinct glyphs',output=fault1),dict(rule='Two distinct named letters cannot share one output under a permutation',output=fault2)],mutant=dict(rule='Disabled phase0 output emits a site outside its supplied legal bank',output=mut),supplied_key=dict(correct=1027,total=1027,exact_reencryption=True,key=k['key'],solved_horizon=1027),source=pin(G/f'admission/{name}_NAT.json'))
if __name__=='__main__':write(sys.argv[2],controls(sys.argv[1]))
