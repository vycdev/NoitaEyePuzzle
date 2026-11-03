"""Final independent verifier delivery; no production search/settings changes."""
from m66_968_common import *
import m66_968_models as M
import m66_968_independent as I
import ctypes as C

def setup():
 I.LIB=C.CDLL(str(G/'recount_lazyforward.dylib'));I.LIB.recount968.argtypes=[C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_double,C.c_void_p,C.c_void_p]

def main():
 clock('stage2_final_verifier_before');t=time.monotonic();subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib','scripts/m66_968_recount_lazyforward.cpp','-o',str(G/'recount_lazyforward.dylib')],check=True);charge('lazy_forward_build',time.monotonic()-t);setup();rows=[]
 from m66_968_source import packet
 from m66_968_nulls import null904
 controls=[];old=read(R/'ENGINE_CHECK.json')['rows']
 for j,m in enumerate(M.IDS):
  for i in range(2):
   k=M.drawkey(968100000+100*j+i,[3]*7);src=packet(m,[20001,20002][i],968110000+100*j+i);ct=M.encode(m,k,src['plaintext']);nn,c=null904(ct,968120000+100*j+i,src['pairs']);assert nn is not None
   for kind,c in [('PLANT',ct),('NULL',nn)]:
    b=I.recount(m,c,dom=[3]*7);expected=old[j]['checks'][2*i+(kind=='NULL')]['brute']['keys'];assert b['status']=='EXHAUSTIVE'and b['keys']==expected;controls.append(dict(machine=m,case=i,kind=kind,domain=3**7,all_keys_equal=True))
 for seal in read(R/'PILOT_OUTPUT_SEAL.json')['rows']:
  name=seal['name'];inp=read(G/'inputs'/f'{name}.json');a=read(G/'outputs'/f'{name}.json');b=I.recount(inp['machine'],inp['ciphertext']);assert b['status']=='EXHAUSTIVE'and b['keys']==[c['key']for c in a['candidates']];write(G/'outputs'/f'{name}_LAZY_FORWARD_RECOUNT.json',b);rows.append(dict(name=name,legal=b['legal'],domain=b['domain'],covered=b['covered'],seconds=b['seconds'],key_set_sha256=digest(b['keys'])));write(R/'LAZY_FORWARD_CHECK.json',dict(rows=rows,reduced=controls,all_agree=True,implementation='Symbolic forward decks of83initial sites; lazy names and keyword parts, reverse body order. No repeated-label cache or inverse-action trajectory recurrence. Entire tree partition must equal paid domain.'));clock('lazy_forward_check_checkpoint',name=name,seconds=b['seconds'])
 files=['m66_968_common.py','m66_968_gate_driver.py','m66_968_campaign.py','m66_968_depth_engine.cpp','m66_968_depth.py','m66_968_depth_fast.cpp','m66_968_depth_fastcheck.py','m66_968_recount_engine.cpp','m66_968_recount_lazyforward.cpp','m66_968_verify_delivery.py','m66_968_independent.py']
 write(R/'AUXILIARY_FINAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_gate_generation=True,files={'scripts/'+p:sha(ROOT/'scripts'/p)for p in files},binaries={p:sha(G/p)for p in ['recount_lazyforward.dylib','depth_fast.dylib']},supersedes_for_delivery_only='AUXILIARY_FREEZE.json, retained unchanged. The eager-naming recount and its attempted body-order optimization independently matched all32pilot fibres but remained slower. New forward-deck representation changes only binding schedule, not legal keys, ranking, model, framing or caps.',active_depth_check_sha256=sha(R/'ACTIVE_DEPTH_CHECK.json'),lazy_forward_check_sha256=sha(R/'LAZY_FORWARD_CHECK.json')))
 clock('stage2_final_checkpoint',full_width=len(rows),reduced=len(controls))
if __name__=='__main__':stage('stage2_final_verifier',main)
