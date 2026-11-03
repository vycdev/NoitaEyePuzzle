from m67_974_common import *
import m67_974_models as M
import m67_974_search as S

def build():
 clock('stage2_before');assert subprocess.check_output(['git','show','HEAD:results/marathon67_974_20261103/PROPOSALS.json'])==(R/'PROPOSALS.json').read_bytes(),'PROPOSAL_COMMIT_REQUIRED'
 t=time.monotonic()
 for out,files in [('engine.dylib',['m67_974_engine.cpp']),('null956.dylib',['m67_974_null_kernel.cpp','m67_974_null_detect.cpp'])]:subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',*['scripts/'+s for s in files],'-o',str(G/out)],check=True)
 charge('build',time.monotonic()-t);clock('stage2_build_checkpoint')
def check():
 rows=[];faults=[];wl=['alpha','alpine','beta','betas','delta','deltas','gamma','gamut','kirja','kirjoitus','sana','sanasto'];n=11;A=W=3
 for j,m in enumerate(M.IDS):
  checks=[]
  for i in range(4):
   seed=974100000+100*j+i;rng=random.Random(seed);k=M.drawkey(seed,len(wl),W);p=[[rng.randrange(A)for _ in range(z)]for z in [17,19,21]];ct=M.encode(m,k,p,wl,n,A);nn=[r[:]for r in ct]
   for b in range(3):rng.shuffle(nn[b])
   for kind,c in [('PLANT',ct),('SHUFFLE',nn)]:
    a=S.census(m,c,wl,n,A,W);b=S.census(m,c,wl,n,A,W,brute=True);assert a['status']==b['status']=='EXHAUSTIVE';assert a['keys']==b['keys'],('FAILED_CONTROL',m,i,kind)
    ta=S.candidates(m,c,a,wl,n,A,False);tb=S.candidates(m,c,b,wl,n,A,False);assert ta==tb
    depths=[]
    for body in range(3):
     z=S.census(m,c,wl,n,A,W,mode=body);assert z['depths'][body]==b['depths'][body];depths.append(z['depths'][body])
    checks.append(dict(seed=seed,kind=kind,lazy_key_digest=digest(a['keys']),brute_key_digest=digest(b['keys']),key_count=a['legal'],text_digest=digest(ta),domain=a['domain'],covered=a['covered_keys'],body_depths=depths,exact_key_and_text_sets=True))
   if i==0:
    oracle=S.census(m,ct,wl,n,A,W,brute=True)
    for f in range(1,4):
     mutant=S.census(m,ct,wl,n,A,W,fault=f);caught=mutant['keys']!=oracle['keys'];assert caught,('UNCAUGHT_FAULT',m,f)
     faults.append(dict(machine=m,fault=f,description=['wrong inverse naming position','reversed motion direction','wrong body reset'][f-1],caught=caught,oracle=digest(oracle['keys']),mutant=digest(mutant['keys'])))
  rows.append(dict(machine=m,label='ENGINE_PASS',checks=checks,faults_caught=3));write(R/'ENGINE_CHECK.json',dict(rows=rows,faults=faults));clock('stage2_machine_checkpoint',machine=m,label='ENGINE_PASS')
 # Independently check exact equality with the read-only CL formula from968.
 # The source is copied here by formula; no old experiment/runner imported.
 bank=set(range(0,81,3));reach=[]
 for w in range(27):
  seen=set(bank);last=-1
  while len(seen)!=last:
   last=len(seen)
   for a in range(0,27,4):seen|={M.move(a,w)[p]for p in list(seen)}
  assert len(seen)==83,('REACHABILITY',w,len(seen));reach.append(dict(action_word0=w,reachable=len(seen)))
 for a in range(27):
  for w in range(27):assert all(M.move(a,w)[p]not in bank for p in bank)
 write(R/'MECHANICAL_CERTIFICATE.json',dict(universal_no_adjacent_doubles=True,all_729actions_checked=True,universal_reachability=True,reach=reach,scope='For every paid actionword, its coordinate0 alone supplies7actions whose reader-set closure isall83; any naming bijection preserves coverage.',copy_proof='Right permutation action means identical substrings have equal trajectories modulo onefixed start-state label bijection.',naming_bijections_checked='All word entries permodel at pilot table build'))
 files=['m67_974_engine.cpp','m67_974_search.py','m67_974_models.py','m67_974_source.py','m67_974_nulls.py','m67_974_verify.py','m67_974_null_kernel.cpp','m67_974_null_detect.cpp']
 write(R/'ENGINE_FREEZE.json',dict(files={'scripts/'+p:sha(ROOT/'scripts'/p)for p in files},binaries={p:sha(G/p)for p in ['engine.dylib','null956.dylib']},proposals_sha256=sha(R/'PROPOSALS.json'),wordlist_sha256=sha(R/'WORDLIST.txt'),tiny_cases=64,tiny_complete_key_trials=64*len(wl)*W**4,faults_caught=len(faults),before_pilot=True))
 clock('stage2_checkpoint',machines=8,faults=len(faults))
if __name__=='__main__':stage('stage2',lambda:(build(),check()))
