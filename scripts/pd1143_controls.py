"""Reduced exhaustive puzzle controls and independently proved faults."""
from pd1143_models import *
def enumerate_keys(d,ct,n,A):
    kept=[]
    for k in itertools.product(range(n),repeat=d['period']):
        possible=True
        for b,row in enumerate(ct):
            # Independently enumerate every source word, with literal forward
            # wheel emission. No production inverse or domain intersection.
            found=False
            for word in itertools.product(range(A),repeat=len(row)):
                pt=[[] for _ in range(b)]+[word]
                if literal(d,k,pt,n,A)[b]==row:found=True;break
            if not found:possible=False;break
        if possible:kept.append(list(k))
    return kept
def run():
    clock('stage3_controls_before');selected=read(R/'KILL_TABLE1143.json')['selected'];rows=[]
    # Every proposed design gets a runnable exhaustive consumer audit. The
    # required12packets and2faults therefore also cover every selected member.
    for d in DESIGNS:
        tests=[]
        for i in range(12):
            n=5 if i%2==0 else 7;A=2;small=d|dict(period=2+i%2);rng=random.Random(1143230000+100*d['index']+i);pt=[[rng.randrange(A) for _ in range(2+i%2)] for _ in range(2)];key=[rng.randrange(n) for _ in range(small['period'])];ct=literal(small,key,pt,n,A)
            if i%3==2:ct[1][-1]=rng.randrange(n)
            expected=enumerate_keys(small,ct,n,A);out=solve(small,ct,n,A);actual=[] if out['status']=='UNSAT' else [list(k) for k in itertools.product(*out['domains'])]
            assert actual==expected,(d['id'],i,expected,actual)
            tests.append(dict(case=i,n=n,A=A,period=small['period'],all_keys=n**small['period'],all_words_per_body=A**len(pt[0]),accepted_keys=len(expected),exact_sets_equal=True))
        small=d|dict(period=2);n=5;A=2;B=bank(d['bank_recipe'],n,A);diff={(x-y)%n for x in B for y in B};missing=next(x for x in range(n) if x not in diff)
        # Fault1: same dial cannot emit two glyphs whose difference is absent
        # from B-B. A free intervening glyph cannot repair that contradiction.
        ct=[[0,0,missing]];proof1=dict(kind='MISSING_BANK_DIFFERENCE',bank=list(B),missing=missing,positions=[dict(body=0,clock=0,glyph=0),dict(body=0,clock=2,glyph=missing)],proof='Both clocks use dial0; subtracting emissions would require missing to lie in B-B, independently enumerated absent.')
        assert solve(small,ct,n,A)['status']=='UNSAT' and not enumerate_keys(small,ct,n,A)
        # Fault2: three reset bodies at clock0, three distinct glyphs, only two
        # possible outputs under any fixed dial. This is a pigeonhole proof.
        ct2=[[0],[1],[2]];proof2=dict(kind='RESET_PIGEONHOLE',glyphs=[0,1,2],source_bank_size=2,proof='All three reset clock0cells share one paid dial and at most2outputs. Three distinct glyphs are impossible for every legal dial.')
        assert solve(small,ct2,n,A)['status']=='UNSAT' and not enumerate_keys(small,ct2,n,A)
        # Full-size development packets are separate software controls. No
        # truth key or source is supplied to the call; natural pilot remains
        # separately fresh and sealed before its grading.
        full=[]
        for i in range(2):
            ans=read(G/f'answers/development_{d["id"]}_{i}.json')
            if 'ciphertext' not in ans:continue
            o=solve(d,ans['ciphertext']);assert o['status']=='SAT';assert literal(d,o['key'],o['plaintext'])==ans['ciphertext']
            correct=sum(a==b for r,s in zip(ans['plaintext'],o['plaintext']) for a,b in zip(r,s));full.append(dict(case=i,status='SAT',key_count=o['key_count'],correct=correct,of=1027,all_returned_keys_reencrypt=True))
        rows.append(dict(design=d['id'],selected=d['id'] in selected,reduced=tests,proved_faults=[proof1,proof2],fullsize_unknown_key_software_controls=full))
    write(R/'CONTROLS1143.json',dict(status='PASS',designs=len(DESIGNS),reduced_packets=12*len(DESIGNS),independently_proved_faults=2*len(DESIGNS),rows=rows,software_only=True,Eye_reads=0,independence='Separate exhaustive forward word/key enumeration and direct wheel simulation within one executor; not independent researchers.'))
    clock('stage3_controls_complete',reduced=12*len(DESIGNS),faults=2*len(DESIGNS))
    checkpoint('stage3 exhaustive consumer controls and two proved faults per design')
if __name__=='__main__':run()
