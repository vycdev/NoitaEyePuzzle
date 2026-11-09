"""Exact rare-letter puzzle equivalence, not a plaintext-recovery experiment."""
from m111_1233_late_native import *

def freeze():
    setup();clock('rare_fiber_freeze');pushed('LATE_MAIN_FREEZE1233')
    dump('RARE_FIBER_FREEZE1233',dict(utc=utc(),code=pin(Path(__file__)),models=read(R/'LATE_ROOTS1233.json')['retained'],seeds=[1233005500000+j for j in range(8)],law_check='All six action laws, every permutation of x,y,z, all27actions and83sites. alpha A_z alpha^-1 = A_pi(z).',construction='Permute inner letters23,24,25 by pi; transform the common naming by sigma_prime[x]=sigma[alpha_inverse[x]]. Re-render each surface reading; verify full source legality and exact independent re-encryption of every message.',scope='Known-key algebraic identifiability diagnostic. No search, no owner-gate credit, no actual-input read. No posterior probability bound for the finite source sampler.',wait='Run after primary workers have been reaped.'))
    checkpoint('stage5 freeze exact rare-letter equivalence audit')

def main():
    setup();pushed('RARE_FIBER_FREEZE1233');clock('rare_fiber_start');active={}
    for s in(R/'CHILDREN1233.jsonl').read_text().splitlines():
        r=json.loads(s)
        if r['action']=='launch':active[r['pid']]=r
        else:active.pop(r['pid'],None)
    assert not active
    spec=read(R/'RARE_FIBER_FREEZE1233.json');checks=0;rows=[]
    alphas=[]
    for perm in itertools.permutations((23,24,25)):
        alpha=list(range(83))
        for x,y in zip((23,24,25),perm):alpha[x]=y
        inv=[0]*83
        for x,y in enumerate(alpha):inv[y]=x
        alphas.append((alpha,inv))
        for law in range(6):
            aa=bridge_actions(law)
            for z in range(27):
                for x in range(83):
                    assert aa[alpha[z]][1][alpha[x]]==alpha[aa[z][1][x]]
                    checks+=1
    for name in spec['models']:
        d=next(d for d in late_designs()if d['name']==name)
        for j,seed in enumerate(spec['seeds']):
            a=late_source(d,seed+d['index']*1000);ct=bridge_encode(d,a['sigma'],a['latent']);assert source_legal(d,a['latent']);alts=[]
            for alpha,inv in alphas:
                z=[[alpha[x]for x in row]for row in a['latent']];sig=[a['sigma'][inv[x]]for x in range(83)];p=render(d,z)
                assert source_legal(d,z)and late_replay(d,0,sig,p)==ct
                changed=sum(x!=y for r,s in zip(p,a['plaintext'])for x,y in zip(r,s));alts.append(dict(changed=changed,at98=changed<=20,exact_reencryption=True,plaintext=p,sigma=sig,latent=z))
            path=G/'outputs'/('rare_fiber_'+str(d['index'])+'_'+str(j)+'.json');write(path,dict(model=d,seed=seed+d['index']*1000,ct=ct,alternatives=alts));rows.append(dict(name=name,case=j,differences=[v['changed']for v in alts],alternatives_at98=sum(v['at98']for v in alts),distinct_plaintexts=len({json.dumps(v['plaintext'])for v in alts}),certificate=pin(path)))
    dump('RARE_FIBER1233',dict(utc=utc(),conjugacy_cells=checks,cases=len(rows),full_reencryptions=len(rows)*6,rows=rows,owner_gate_credit=0,actual_input_reads=0,interpretation='Six legal ciphertext-equivalent named plaintexts exist when all three rare letters occur. Differences are exactly localized and independently certified; this alone supplies no way to find a candidate from ciphertext. No bound on the conditional source posterior is asserted.'))
    checkpoint('stage5 exact rare-letter equivalence certificates complete');print('RARE_FIBER',checks,len(rows),flush=True)

if __name__=='__main__':globals()[sys.argv[1]]()
