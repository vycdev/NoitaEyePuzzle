"""Independent small puzzle enumerator and paid-bank solver controls."""
from pb1147_model import *
def enumerate_keys(d,rung,ct,n,A):
    public=list(bank(d['bank_recipe'],n,A));banks=[public] if rung=='R0' else itertools.permutations(public) if rung=='R1' else itertools.permutations(range(n),A);accepted=[]
    for B in banks:
        inverse={v:a for a,v in enumerate(B)}
        for K in itertools.product(range(n),repeat=d['period']):
            pt=[];good=True
            for b,row in enumerate(ct):
                letters=[];post=[]
                for t,g in enumerate(row):
                    if t<d.get('opening',49):p=t%d['period'];z=g
                    else:
                        C=list(chart(b,n));z=C.index(g)
                        if len(post)<2:p=0
                        elif d['mode']==1:p=(post[-1]+2*post[-2])%d['period']
                        else:p=(post[-1]^post[-2])%d['period']
                    # Literal rotate inverse: find g on a rotated wheel at a
                    # bank site, independently of the production constraints.
                    wheel=list(range(n));wheel=wheel[K[p]:]+wheel[:K[p]]
                    matches=[a for a,x in enumerate(B) if wheel[x]==z]
                    if not matches:good=False;break
                    a=matches[0];letters.append(a)
                    if t>=d.get('opening',49):post.append(a)
                if not good:break
                pt.append(letters)
            if good:
                key=dict(bank=list(B),dials=list(K));assert literal(d,key,pt,n,A)==ct;accepted.append(key)
    return sorted(accepted,key=lambda k:(k['bank'],k['dials']))

def main():
    clock('stage2_controls_before');rows=[];faults=[];full=[]
    for d0 in DESIGNS:
        d=d0|dict(period=2,opening=2)
        for ri,rung in enumerate(['R0','R1','R2']):
            for i in range(6):
                seed=1147290000+1000*d0['index']+100*ri+i;rr=random.Random(seed);pt=[[rr.randrange(2) for _ in range(5)] for _ in range(2)];key=draw(d,rung,seed,5,2);ct=literal(d,key,pt,5,2)
                if i%2:ct[1][-1]=(ct[1][-1]+1)%5
                expected=enumerate_keys(d,rung,ct,5,2);o=solve(d,rung,ct,5,2,seconds=20,all_keys=True);actual=[] if o['status']=='UNSAT' else o.get('keys');assert o['status'] in ['SAT','UNSAT'] and (o['status']=='UNSAT' or o['enumeration_complete']) and actual==expected,(d['id'],rung,i,o['status'])
                rows.append(dict(host=d0['id'],rung=rung,case=i,seed=seed,every_bank_and_key=True,total_raw_keys=(1 if rung=='R0' else 2 if rung=='R1' else 20)*25,accepted=len(expected),exact_set_matches=True,seconds=o['seconds']))
        # Two proved software faults: omit a body, or give each body its own
        # opening dial. Three distinct same-clock emissions cannot fit A=2.
        B=list(bank(d['bank_recipe'],5,2));outside=next(v for v in range(5) if v not in B);bad=[[B[0]],[B[1]],[outside]];prod=solve(d,'R0',bad,5,2);assert prod['status']=='UNSAT'
        omitted=solve(d,'R0',bad[:2],5,2);perbody=[solve(d,'R0',[row],5,2) for row in bad];assert omitted['status']=='SAT' and all(o['status']=='SAT' for o in perbody)
        faults.append(dict(host=d0['id'],packet=bad,production='UNSAT',omit_third_body='SAT',independent_key_per_body=[o['status'] for o in perbody],proof='Three distinct emissionsatthesameopeningclockneedthreebanksites;A=2.'))
        for rung in ['R0','R1','R2']:
            seed=1147295000+100*d0['index']+int(rung[1]);key=draw(d0,rung,seed);rr=random.Random(seed);pt=[[rr.randrange(27) for _ in range(n)] for n in L];ct=encode(d0,key,pt);assert literal(d0,key,pt)==ct
            o=solve(d0,rung,ct,seconds=20,fixed_key=key,fixed_pt=pt);assert o['status']=='SAT' and o['plaintext']==pt and o['key']==key
            p=G/f'outputs/fullkey_{d0["id"]}_{rung}.json';write(p,dict(seed=seed,key=key,plaintext=pt,ciphertext=ct,solver=o));full.append(dict(host=d0['id'],rung=rung,seed=seed,characters=1027,pass_=True,seconds=o['seconds'],packet=pin(p)))
    # An injectivity mutant can map the two distinct named source ranks to
    # one site. Supplied different source letters at one fixed opening clock
    # then emit the same glyph; an injective production bank cannot do so.
    d=DESIGNS[0]|dict(period=1,opening=2);ct=[[0],[0]];pt=[[0],[1]]
    prod=solve(d,'R2',ct,5,2,fixed_pt=pt);mutant=solve(d,'R2',ct,5,2,fixed_pt=pt,injective=False);assert prod['status']=='UNSAT' and mutant['status']=='SAT' and mutant['key']['bank'][0]==mutant['key']['bank'][1]
    write(R/'CONTROLS1147.json',dict(status='PASS',exhaustive=rows,proved_faults=faults,injectivity_mutant=dict(production=prod['status'],mutant=mutant['status'],key=mutant['key'],plaintext=pt,ciphertext=ct,proof='Differentrankscannotoccupythesamesiteunderinjectivebank;mutantadmitsit.'),fullsize_supplied_key=full))
    clock('stage2_controls_complete',exhaustive_packets=len(rows),proved_faults=2*len(faults),fullsize=len(full))
if __name__=='__main__':main()
