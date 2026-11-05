"""Final receipt and artifact verification; no puzzle search is launched."""
from sa1060_common import *
from sa1060_campaign import checkpins
from sa1060_physical import encrypt,decode
from sa1060_controls import canonical

def verify_pin(p):assert sha(p['path'])==p['sha256'],p['path']
def main():
 clock('final_verify_before');checkpins()
 for p in read(R/'PINS1060.json')['files']:verify_pin(p)
 for p in read(R/'CONTEXT_PINS1060.json')['files']:verify_pin(p)
 inp=read(R/'REACH_INPUT_SEAL1060.json');out=read(R/'REACH_OUTPUT_SEAL1060.json');grades=read(R/'REACH1060.json');certs=[]
 for c in inp['cases']:
  verify_pin(c['input']);verify_pin(c['answer'])
  for p in c['perturbed']:verify_pin(p['input'])
 for call in out['outputs']:
  for k in ['input','output','stderr']:verify_pin(call[k])
 for row in grades['rows']:
  verify_pin(row['input']);verify_pin(row['output']);verify_pin(row['anatomy']['truth_call']['input']);verify_pin(row['anatomy']['truth_call']['output'])
  if not row['owner_pass']:continue
  c=next(c for c in inp['cases']if c['rule']==row['rule']and c['case']==row['case']);answer=read(c['answer']['path']);p=read(c['input']['path']);witness=next(json.loads(s)for s in Path(row['output']['path']).read_text().splitlines()if json.loads(s)['type']=='witness')
  assert all(0<=x<d for x,d in zip(witness['w'],canonical(row['rule'])));assert sorted(witness['q'])==list(range(83));assert encrypt(answer['text'],answer['w'],answer['q'],row['rule'],27)==p['ct'];assert encrypt(witness['text'],witness['w'],witness['q'],row['rule'],27)==p['ct'];assert decode(p['ct'],witness['w'],witness['q'],row['rule'],27)==witness['text']
  residual=[dict(body=j,position=t)for j,(a,b)in enumerate(zip(answer['text'],witness['text']))for t,(x,y)in enumerate(zip(a,b))if x!=y];assert not residual and row['correct']==1027
  certs.append(dict(rule=row['rule'],case=row['case'],k=row['k'],answer=c['answer'],input=c['input'],output=row['output'],correct=1027,total=1027,residual_positions=residual,canonical_legal_key=True,independent_both_witness_reencryptions_exact=True,plaintext_exact=True,scope='Supplied perturbed-key power diagnostic only; no unknown-key or owner-gate credit.'))
 assert len(certs)==5
 write(R/'EQUIVALENCE1060.json',dict(status='PASS',certificates=certs,all_credited_plaintexts_exact=True))
 # Recount stdout has closed now. Hash only quiescent owned generated files.
 manifest=dict(files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()],regeneration='See notes/SHORT_ANNEAL2_20261105.md and FREEZE1060.json; final manifest written by sa1060_verify.py after all generated logs close.',dependencies='Python3.12.15,numpy,clang++C++17; existingvenv; no installation',seeds='1060xxxxxx new plants; original1055 control replay streams')
 write(R/'GENERATED_MANIFEST1060.json',manifest);recount=read(R/'RECOUNT1060.json');recount['generated_manifest']=pin(R/'GENERATED_MANIFEST1060.json');write(R/'RECOUNT1060.json',recount)
 for p in manifest['files']:verify_pin(p)
 allowed=[]
 for p in [*ROOT.glob('scripts/sa1060_*.py'),ROOT/'scripts/sa1060_engine.cpp',ROOT/'scripts/sa1060_rules.cpp']:
  if p.suffix=='.py':compile(p.read_text(),str(p),'exec')
  allowed.append(pin(p))
 write(R/'CHECKS1060.json',dict(status='PASS',implementation_pins=allowed,reused_pins_unchanged=True,all_input_output_and_truth_score_hashes_match=True,all_generated_hashes_match_after_logs_close=True,owner_pass_certificates=pin(R/'EQUIVALENCE1060.json'),stage_status=pin(R/'STAGE_STATUS1060.json'),no_search_replay=True,Eye_calls=0,all_own_numerical_helpers_finished=True))
 clock('final_verify_complete',exact_power_certificates=5,generated_files=len(manifest['files']))
if __name__=='__main__':main()
