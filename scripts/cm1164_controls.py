"""Reduced exhaustive oracle, independently proved faults and mechanism-off."""
from cm1164_z83 import *
def brute(ct,n,A):
    out=set();B=bank(n,A)
    for reset in itertools.permutations(range(n)):
        inv={g:s for s,g in enumerate(reset)}
        for shifts in itertools.product(*(shift_options(a,n,A) for a in range(A))):
            legal=True
            for row in ct:
                s=0
                for g in row:
                    site=(inv[g]-s)%n
                    if site not in B:legal=False;break
                    a=B.index(site);s=(s+shifts[a])%n
                if not legal:break
            if legal:out.add((tuple(inv[g] for g in range(n)),tuple(shifts)))
    return out
def main():
    clock('controls_before');rows=[]
    for case in range(6):
        n=5;A=2;r=random.Random(1164010000+case);k=draw(1164010000+case,n,A);pt=[[r.randrange(A) for _ in range(6)],[r.randrange(A) for _ in range(5)]];ct=emit(k,pt);assert ct==independent_emit(k,pt)
        expected=brute(ct,n,A);o=solve(ct,100,n,A,enumerate_keys=True);actual={(tuple(c),tuple(d)) for c,d in o['keys']}
        assert o['status']=='COMPLETE' and actual==expected,(case,o['status'],len(actual),len(expected))
        rows.append(dict(case=case,n=n,A=A,key_count=len(actual),complete_key_set_equal=True,seconds=o['seconds']))
    key=draw(1164020000);r=random.Random(1164020000);pt=[[r.randrange(27) for _ in range(n)] for n in L];ct=emit(key,pt);verify(key,pt,ct)
    # Identical reset and same first named letter necessarily emit one glyph.
    faults=[];a=pt[0][0];g=ct[0][0];bad=[[(g+1)%83],[g]];crib=[[a],[a]]
    o=solve(bad,20,crib=crib);assert o['status']=='UNSAT';faults.append(dict(premise='Same known first letter under common reset has one first glyph',first_glyphs=[bad[0][0],bad[1][0]],independently_proved=bad[0][0]!=bad[1][0],status=o['status']))
    # A supplied naming gives a first-letter bank with exactly27 glyphs.
    outside=next(x for x in range(83) if x not in {key['reset'][b] for b in bank()})
    o=solve([[outside]],20,supplied_naming=key['reset']);assert o['status']=='UNSAT';faults.append(dict(premise='First glyph outside supplied reset reader bank',outside=outside,independently_proved=True,status=o['status']))
    assert len(set(sum(ct,[])))>27
    o=solve(ct,30,mutant=True);assert o['status']=='UNSAT'
    # Full supplied-key exact controls are mathematical puzzle consumers too.
    full=[]
    for case in range(2):
        k=draw(1164030000+case);text=[[r.randrange(27) for _ in range(n)] for n in L];cy=emit(k,text);assert cy==independent_emit(k,text)
        z=solve(cy,30,supplied_naming=k['reset'],supplied_shifts=k['shifts']);assert z['status']=='SAT' and z['plaintext']==text
        full.append(dict(case=case,correct=1027,seconds=z['seconds']))
    write(R/'CONTROLS1164.json',dict(status='PASS',reduced=rows,faults=faults,mechanism_off=dict(status=o['status'],proof='Zero shifts make a fixed27-glyph alphabet for every naming; this packet has more than27distinct glyphs.',labels=len(set(sum(ct,[])))),full_key=full,solver=pin(ROOT/'scripts/cm1164_z83.py')))
    clock('controls_complete',reduced_cases=len(rows))
if __name__=='__main__':main()
