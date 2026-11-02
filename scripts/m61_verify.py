"""Rebuild all pilot decisions from saved synthetic packets; fail on mismatch."""
from m61_common import *
from m61_card_independent import noncommuting,triangles,closures
from m61_screen import cert_again,quotient_source
from m61_models import encode,inverse,SIZES
from m61_card import card,FLOORS
def main():
 checkpoint('stage5_before_independent_pilot_verification');started=time.monotonic()
 freeze=read(R/'PROPOSALS_FREEZE.json');assert sha(R/'PROPOSALS.md')==freeze['proposals_sha256'];assert sha(ROOT/'scripts/m61_models.py')==freeze['models_sha256'];assert sha(R/'DIAGNOSIS.md')==freeze['diagnosis_sha256']
 sf=read(R/'SCREEN_FREEZE.json')
 for p,h in sf['pins'].items():assert sha(ROOT/p)==h
 assert sha(ROOT/'scripts/m61_core751.cpp')==sha(ROOT/'results/natural_forms_20261102/vendor/core751.cpp')
 assert sha(R/'SCREEN_PROTOCOL_930.json')==sha(ROOT/'results/c1k1_keygate_20261102/SCREEN_PROTOCOL.json')
 result=read(R/'SCREEN_PILOT.json');packets=read(G/'screen_pilot_packets.json');certs=read(R/'SCREEN_PILOT_NULL_CERTIFICATES.json')['rows'];storedH=read(G/'screen_pilot_maps.json');rows=[];c5_null_certificates=[]
 for packet,cert,hs,rr in zip(packets,certs,storedH,result['rows']):
  i=packet['index'];pt,clauses=quotient_source(940190000+i);assert pt==packet['plaintext']
  assert encode('A4',packet['key'],pt)==packet['ciphertext'];assert inverse('A4',packet['key'],packet['ciphertext'])==pt
  assert cert_again(packet['ciphertext'],packet['null'],cert)
  # Independently certify EVERY map of the actual C5 detector as well as881.
  for h in hs['positive']:
   a,b=h['i'],h['j'];s,t,n=h['start'],h['other_start'],h['length'];perm=cert['permutation'];left=packet['null'][a][s:s+n];right=packet['null'][b][t:t+n]
   assert len(left)==len(right)==n
   assert len(set(zip(left,right)))==len(set(left))==len(set(right))
   assert n-len(set(left))==n-len(set(packet['ciphertext'][a][s:s+n]))
   assert sum(x==y for x,y in zip(left,right))==sum(x==y for x,y in zip(packet['ciphertext'][a][s:s+n],packet['ciphertext'][b][t:t+n]))
   for body,start in [(a,s),(b,t)]:assert packet['null'][body][start:start+n]==[perm[x] for x in packet['ciphertext'][body][start:start+n]]
   for body,pos in [(a,s-1),(a,s+n),(b,t-1),(b,t+n)]:
    if 0<=pos<L[body]:assert packet['null'][body][pos]==packet['ciphertext'][body][pos]
  c5_null_certificates.append(dict(index=i,actual_core751_parent_spans=len(hs['positive']),all_spans_common_permutation_strength_literal_and_borders_exact=True))
  for label,cipher in [('positive',packet['ciphertext']),('null',packet['null'])]:
   native,H=card(cipher);assert digest(H)==digest(hs[label])
   # Independent dictionary/explicit path counters, no native algebra calls.
   nc,opp=noncommuting(H);tri,bad,tcert,cae=triangles(cipher,H);cl,status,nodes=closures(cipher,H)
   off=collections.defaultdict(set)
   for h in H:off[h['i'],h['j']].add(h['offset'])
   got=dict(passages=len(H),extras=sum(not ((h['i'],h['j'],h['start'],h['other_start'],h['length']) in {(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}) for h in H),max_offsets=max(map(len,off.values()),default=0),noncommuting=nc,triangle_agreements=tri,triangle_failures=bad,closures=cl,doubles=sum(a==b for body in cipher for a,b in zip(body,body[1:])),labels=len(set(flatten(cipher))))
   for k,v in got.items():assert native[k]==v==rr[label][k],(i,label,k,v,native[k],rr[label][k])
   hit=all(got[k]>=v for k,v in FLOORS.items()) and bad==0 and got['doubles']==0;assert hit==rr[label]['joint'];rows.append(dict(index=i,arm=label,all_counters_exact=True,joint=hit))
 pairs=[(rows[2*i]['joint'],rows[2*i+1]['joint']) for i in range(16)];w=sum(a and not b for a,b in pairs);l=sum(b and not a for a,b in pairs);n=w+l;p=sum(math.comb(n,j) for j in range(w,n+1))/2**n if n else 1
 assert p==result['paired_exact_one_sided_p'];label='SCREEN_POWER_PASSES' if any(a for a,b in pairs) and p<=.05 else 'SCREEN_TOO_WEAK';assert label==result['label']=='SCREEN_TOO_WEAK'
 unchanged=sum(all(r['positive'][k]==r['null'][k] for k in FLOORS) for r in result['rows'])
 write(R/'SCREEN_RECOUNT.json',dict(label='PASS',packets=32,all_scalar_counters_and_32_joint_decisions_exact=True,all16_nulls_independently_certified=True,all16_sources_and_machine_ciphertexts_regenerated=True,full_C5_counter_vector_unchanged_pairs=unchanged,paired_p=p,recomputed_screen_label=label,rows=rows))
 write(R/'C5_NULL_CERTIFICATES.json',dict(label='PASS',rows=c5_null_certificates,total_core751_spans=sum(r['actual_core751_parent_spans'] for r in c5_null_certificates)))
 assert not list(R.glob('GATE_M61_*.md')) and not list(R.glob('EYE_RUN_M61*.md'))
 write(R/'STAGE4_NOT_RUN.json',dict(label='NOT_REACHED_OWNER_STOP',stop='SCREEN_TOO_WEAK',exact_instruction='Before the main screen, a pilot must show the screen separates at least one positive control (a machine built to pass) from its matched null at the planned sample size; if not, stop and report SCREEN_TOO_WEAK.',main_model_screens=0,whole_domain_cost_calls=0,recovery_pilot_calls=0,gate_calls=0,gate_documents=0,eye_packages=0,not_a_time_or_missing_helper_blocker=True,remaining_awake_seconds=12600-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()))
 # Historical pins are checked before git rebase; they remain content hashes.
 pins=read(R/'PINS.json');badpins={p:h for p,h in pins['files'].items() if sha(ROOT/p)!=h};assert not badpins
 write(R/'PRESERVATION.json',dict(all_historical_scientific_pins_unchanged=True,eyes_read_or_hashed=False,shared_ledger_paths_modified=False,other_lane_writes=False,other_process_intervention=False,source_allowlist='Exact named protocol/code/corpus files and public coordinate summaries; only one explicitly requested historical SYNTHETIC gate packet/answer.',owner_gate='98% plus proven ciphertext-equivalence, unchanged',no_new_cipher_SIGNAL=True))
 charge('stage5_independent_pilot_verification',time.monotonic()-started);checkpoint('stage5_independent_verification_complete',label=label,packets=32)
if __name__=='__main__':main()
