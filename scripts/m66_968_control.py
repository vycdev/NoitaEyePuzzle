from m66_968_common import *
import m66_968_models as M
from m66_968_source import packet
from m66_968_nulls import null904
from m66_968_verify import certcheck
import m66_968_search as S

def build():
 clock('stage2_before');pushed=subprocess.check_output(['git','show','origin/main:results/marathon66_20261103/PROPOSALS.json']);assert pushed==(R/'PROPOSALS.json').read_bytes()
 t=time.monotonic()
 for out,files in [('engine.dylib',['m66_968_engine.cpp']),('null956.dylib',['m66_968_null_kernel.cpp','m66_968_null_detect.cpp'])]:
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',*['scripts/'+s for s in files],'-o',str(G/out)],check=True)
 charge('build',time.monotonic()-t);clock('stage2_build_checkpoint')

def check():
 rows=[];faults=[];dom=[3]*7
 for j,m in enumerate(M.IDS):
  checks=[]
  for i in range(2):
   k=M.drawkey(968100000+100*j+i,dom);src=packet(m,[20001,20002][i],968110000+100*j+i);ct=M.encode(m,k,src['plaintext']);nn,cert=null904(ct,968120000+100*j+i,src['pairs']);assert nn is not None;certcheck(ct,nn,cert,src['pairs'])
   for kind,c in [('PLANT',ct),('NULL',nn)]:
    a=S.census(m,c,dom);b=S.census(m,c,dom,brute=True)
    assert a['keys']==b['keys']and a['legal']==b['legal'],('FAILED_CONTROL',m,kind,i)
    texts=S.candidates(m,c,a);depth=[]
    for body in range(9):
     z=S.census(m,c,dom,mode=body,capacity=3000);assert z['depths'][body]==b['depths'][body];depth.append(z['depths'][body])
    checks.append(dict(case=i,kind=kind,lazy=a,brute=b,exact_key_and_text_sets=True,per_body_depths=depth,body_depth_checks=True,text_hashes=[r['text_sha256']for r in texts]))
   if i==0:
    for f in range(1,7):
     c=[row[:]for row in ct]
     if f==6:
      for y in range(83):
       c[-1][-1]=y
       if M.decode(m,k,c)is None:break
      oracle=S.census(m,c,dom,brute=True)
     else:oracle=S.census(m,c,dom,brute=True)
     mutant=S.census(m,c,dom,fault=f);caught=mutant['keys']!=oracle['keys'];assert caught,('UNCAUGHT_FAULT',m,f)
     faults.append(dict(machine=m,fault=f,description=['reader residue off by one','wrong body reset offset','naming shift sign','action inverse direction','keyword dependency offset','last-body last-symbol omitted'][f-1],caught=caught,oracle_key_digest=digest(oracle['keys']),mutant_key_digest=digest(mutant['keys'])))
  rows.append(dict(machine=m,label='ENGINE_PASS',reduced_keys=3**7,checks=checks,faults_caught=sum(r['caught']for r in faults if r['machine']==m)))
  write(R/'ENGINE_CHECK.json',dict(rows=rows,faults=faults,total_faults_caught=len(faults),all_agree=True))
  clock('stage2_engine_machine_checkpoint',machine=m,checks=4,faults_caught=6)
 write(R/'ENGINE_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_pilot=True,files={'scripts/'+s:sha(ROOT/'scripts'/s)for s in ['m66_968_engine.cpp','m66_968_search.py','m66_968_models.py','m66_968_source.py','m66_968_nulls.py','m66_968_verify.py','m66_968_null_kernel.cpp','m66_968_null_detect.cpp']},binaries={n:sha(G/n)for n in ['engine.dylib','null956.dylib']},proposals_sha256=sha(R/'PROPOSALS.json'),domain_partition='At each rejected subtree add product of every unbound part domain; at each emitted complete legal key add1. Exhaustive covered sum must equal11249543088. Reduced brute uses full forward decks and all keys; exact sets and independent perbody depths matched.'))
 clock('stage2_engine_checkpoint',machines=len(rows),faults_caught=len(faults))
if __name__=='__main__':stage('stage2_controls',lambda:(build(),check()))
