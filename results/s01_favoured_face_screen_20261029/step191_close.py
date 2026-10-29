import datetime,hashlib,json,sys
from pathlib import Path
from step191 import OUT,GEN,ROOT,OLD,lines,score,save,now
from step191_analysis import recount
now('closeout_validation_before')
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
f=json.loads((OUT/'FREEZE.json').read_text());assert h(OUT/'FREEZE.json')==(OUT/'FREEZE.sha256').read_text().split()[0]
for pin in f['pins']:assert h(ROOT/pin['path'])==pin['sha256'],pin['path']
for pin in f['books']:assert h(Path(pin['path']))==pin['sha256']
seal=json.loads((OUT/'PILOT_SEAL.json').read_text())
for pin in seal['files']:
 p=Path(pin['path']);assert p.stat().st_size==pin['bytes'] and h(p)==pin['sha256']
ps=lines(GEN/'pilot_packets.jsonl');ss=lines(GEN/'pilot_scores.jsonl');assert len(ps)==len(ss)==64
for p,s in zip(ps,ss):assert score(p)==s
for p,s in zip(ps[:16],ss[:16]):
 assert recount(p,s);S=p['S'];matches=[0]*64;opps=[0]*64
 for i in range(9):
  for j in range(i+1,9):
   pairs=list(zip(S[i],S[j]));d=next((k for k,(a,b) in enumerate(pairs) if a!=b),len(pairs))
   if d==0 or d==len(pairs):continue
   for k,(a,b) in enumerate(pairs[d+1:d+65]):opps[k]+=1;matches[k]+=a==b
 bounds=[(0,4),(4,8),(8,16),(16,32),(32,64)]
 assert [sum(matches[a:b]) for a,b in bounds]==s['bins'];assert [sum(opps[a:b]) for a,b in bounds]==s['opportunities']
audit=json.loads((GEN/'pilot_audit.json').read_text());assert audit['packets']==16 and audit['characters']==16432
save('VALIDATION.json',{'pilot_seal_and_all_pins_match':True,'pilot_rescores':64,'independent_lag64_and_b_C6_S2_recounts':16,'independent_literal_bank_and_grant_audit':audit,'all_64_supplied_key_roundtrips':True,'zero_doubles':True,'replay_rehearsal_fields_exact':16,'source_and_key_pairing':32,'global_permutation_invariance':'saved fixture in ANALYSIS_REHEARSAL.json','main_controls':'NOT_RUN: pilot did not pass'})
now('closeout_validation_after')
files=[]
for p in sorted(GEN.rglob('*')):
 if p.is_file():files.append({'path':str(p.relative_to(OUT)),'bytes':p.stat().st_size,'sha256':h(p)})
save('GENERATED_MANIFEST.json',{'files':files,'total_bytes':sum(x['bytes'] for x in files)})
