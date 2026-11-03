"""Only recount body order changes; compare complete sets before future gates."""
from m66_968_common import *
import m66_968_models as M
import m66_968_search as S
import m66_968_independent as I
import ctypes as C

def setup():
 I.LIB=C.CDLL(str(G/'recount_fast.dylib'));I.LIB.recount968.argtypes=[C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_double,C.c_void_p,C.c_void_p]

def main():
 clock('stage2_fast_recount_before');old=(ROOT/'scripts/m66_968_recount_engine.cpp').read_text();new=(ROOT/'scripts/m66_968_recount_fast.cpp').read_text();assert new==old.replace('for(int b=8;b>=0;b--){','const int bodies[9]={4,8,7,6,5,3,2,1,0};\n  for(int ib=0;ib<9;ib++){int b=bodies[ib];')
 t=time.monotonic();subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib','scripts/m66_968_recount_fast.cpp','-o',str(G/'recount_fast.dylib')],check=True);charge('fast_recount_build',time.monotonic()-t);setup();rows=[]
 for seal in read(R/'PILOT_OUTPUT_SEAL.json')['rows']:
  name=seal['name'];inp=read(G/'inputs'/f'{name}.json');a=read(G/'outputs'/f'{name}.json');b=I.recount(inp['machine'],inp['ciphertext']);assert b['status']=='EXHAUSTIVE'and b['keys']==[c['key']for c in a['candidates']];write(G/'outputs'/f'{name}_FAST_RECOUNT.json',b);rows.append(dict(name=name,legal=b['legal'],domain=b['domain'],covered=b['covered'],seconds=b['seconds'],key_set_sha256=digest(b['keys']),file_sha256=sha(G/'outputs'/f'{name}_FAST_RECOUNT.json')));write(R/'FAST_RECOUNT_CHECK.json',dict(rows=rows,only_change='Fixed recount body order8..0 becomes4,8,7,6,5,3,2,1,0; naming-first, forward decks and key domain unchanged. Production engine is untouched.',matches_original_recount=True));clock('fast_recount_checkpoint',name=name,seconds=b['seconds'])
 prices=[]
 for m in M.IDS:
  counts=[]
  for part in range(4):
   sigs={digest([M.action(m,a,w)for a in range(part,27,4)])for w in range(27)};counts.append(len(sigs))
  assert counts==[27]*4,('EFFECTIVE_KEY_PRICE',m,counts)
  prices.append(dict(machine=m,distinct_action_word_symbols_by_coordinate=counts,distinct_naming_maps=28*28*27,effective_encoder_tuples=28*28*27*math.prod(counts),bits=math.log2(DOMAIN),all7parts_paid_and_injective=True))
 write(R/'KEY_PRICE_CHECK.json',dict(rows=prices,proof='Naming shifts produce distinct initial decks. For each keyword coordinate, all27values give distinct tables on its disjoint subset of letter actions. Thus the product mapping from7keyparts to(deck,27actions)is injective.'))
 write(R/'AUXILIARY_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_gate_generation=True,files={'scripts/'+p:sha(ROOT/'scripts'/p)for p in ['m66_968_common.py','m66_968_gate_driver.py','m66_968_campaign.py','m66_968_depth_engine.cpp','m66_968_depth.py','m66_968_depth_fast.cpp','m66_968_depth_fastcheck.py','m66_968_recount_fast.cpp','m66_968_independent.py','m66_968_fastcheck.py']},binaries={p:sha(G/p)for p in ['recount_fast.dylib','depth.dylib','depth_fast.dylib']},depth_engine_check_sha256=sha(R/'DEPTH_ENGINE_CHECK.json'),fast_recount_check_sha256=sha(R/'FAST_RECOUNT_CHECK.json')))
 clock('stage2_fast_recount_checkpoint',cases=len(rows))
if __name__=='__main__':stage('stage2_fast_recount',main)
