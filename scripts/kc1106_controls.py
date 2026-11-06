from kc1106_solver import *
def main():
    clock('stage1_controls_before');rows=[]
    for i in range(12):
        K=2+i%2;n=5 if i<6 else 7;A=2 if n==5 else 3;m=recipe(NAMES[i%5],K,n,A)
        rng=random.Random(1106100000+i);sig=list(range(n));rng.shuffle(sig);h=[rng.randrange(K) for _ in range(A)]
        text=[[rng.randrange(A) for _ in range(14+b)] for b in range(3)];ct=literal_encode(m,text,sig,h)
        if i in [4,9]:ct[1][-1]=ct[1][-2]
        expected,maps,keys=exhaustive(m,ct)
        out,call=solve(m,ct,f'reduced{i}',cap=60,enumerate_text=True)
        got={tuple(map(tuple,w['text'])) for w in out['witnesses']}
        assert out['status']=='COMPLETE' and got==expected,(i,out['status'],len(got),len(expected))
        dest=G/f'controls/reduced{i}.json';write(dest,dict(model=m,seed=1106100000+i,ciphertext=ct,expected=sorted(expected),legal_maps=sorted(maps),physical_keys=keys))
        rows.append(dict(case=i,n=n,A=A,K=K,all_namings=math.factorial(n),all_h=K**A,classes=len(expected),maps=len(maps),physical_keys=keys,artifact=pin(dest),call=call))
    full=[];balanced=[];faults=[];mutants=[]
    for i in range(4):
        clock('stage1_full_control_before',case=i);m=recipe(NAMES[i],2);rng=random.Random(1106110000+i);sig=list(range(83));rng.shuffle(sig)
        h=[rng.randrange(2) for _ in range(27)];a=i;h[a]=0
        # Complete lengths/reset interface, deliberately simple structural controls.
        # Random balanced prose is reserved for the ciphertext-only power pilot.
        text=[[a]*n for n in L];ct=literal_encode(m,text,sig,h)
        out,call=solve(m,ct,f'full_hidden{i}',cap=60)
        assert out['status']=='SAT',('ciphertext-only full-size hidden-map control',i,out['status'])
        compatible,cc=solve(m,ct,f'full_trueh{i}',cap=30,fixed_h=h)
        assert compatible['status']=='SAT' and inverse(m,ct,sig,h)==text
        full.append(dict(case=i,seed=1106110000+i,call=call,true_h_compatible=cc,scope='h and naming hidden in first call; one letter used, other26h entries intentionally unidentifiable. Structural control, not recovery/power credit.'))
        # Every letter occurs, naming supplied but all27class bits hidden.
        randomtext=[[rng.randrange(27) for _ in range(n)] for n in L];rct=literal_encode(m,randomtext,sig,h)
        out,bc=solve(m,rct,f'full_balanced{i}',cap=60,supplied=sig)
        assert out['status']=='SAT' and literal_encode(m,randomtext,sig,h)==rct
        fixed,fc=solve(m,rct,f'full_fixed_mutant{i}',cap=30,supplied=sig,fixed_h=h)
        assert fixed['status']=='SAT' and fixed['witnesses'][0]['text']==randomtext
        balanced.append(dict(case=i,call=bc,all_letters_used=len(set(sum(randomtext,[])))==27));mutants.append(fc)
        bad=copy.deepcopy(rct);bad[0][1]=bad[0][0]
        negative,nc=solve(m,bad,f'onecell_fault{i}',cap=30)
        assert negative['status']=='UNSAT'
        cert=negative['certificate'];assert bad[0][0]==bad[0][1]
        # Independent direct pair enumeration across every action and bank pair.
        assert all(x!=U[y] for U in m['actions'] for x in m['bank'] for y in m['bank'])
        faults.append(dict(case=i,changes=1,call=nc,certificate=cert,independent_all_pairs=True))
        write(G/f'controls/full{i}.json',dict(model=m,seed=1106110000+i,naming=sig,h=h,plaintext=randomtext,ciphertext=rct))
    from kc1106_sources import replay1086
    replay=replay1086()
    # Fixed-map mutant class sets also checked against a separate literal oracle.
    small=[]
    for i in range(4):
        x=read(G/f'controls/reduced{i}.json');m=x['model'];ct=x['ciphertext'];h=[a%m['K'] for a in range(m['A'])]
        expected={tuple(map(tuple,pt)) for sig in itertools.permutations(range(m['n'])) if (pt:=inverse(m,ct,sig,h)) is not None}
        out,call=solve(m,ct,f'fixed_small{i}',cap=30,fixed_h=h,enumerate_text=True)
        assert out['status']=='COMPLETE' and {tuple(map(tuple,w['text'])) for w in out['witnesses']}==expected
        small.append(dict(call=call,classes=len(expected)))
    write(R/'CONTROLS1106.json',dict(status='PASS',reduced=rows,full_hidden=full,balanced_hidden_map_supplied_naming=balanced,one_cell_faults=faults,h_fixed_full=mutants,h_fixed_reduced=small,fixed_parity_replay=pin(R/'FIXED_PARITY1086_REPLAY1106.json'),limitations='Constant-letter ciphertext-only full controls are structural checks only; balanced controls supply names but not h. Stage2 fresh prose plants hide both. No control or historical replay earns gate credit.'))
    clock('stage1_controls_complete',reduced=len(rows),full_hidden=len(full),balanced=len(balanced),faults=len(faults))
    checkpoint('stage1 exact hidden-map controls and fixed-parity development replay pass')
if __name__=='__main__':main()
