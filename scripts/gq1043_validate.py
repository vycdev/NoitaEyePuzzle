"""Independent delivery checks over sealed synthetic streams; no search calls."""
from gq1043_common import *
def main():
 clock('final_validation_start');controls=read(R/'SCORE_CONTROLS1043.json');grades=read(R/'GRADES1043.json');seal=read(R/'REPLAY_OUTPUT_SEAL1043.json');recount=read(R/'RECOUNT1043.json');rows=[]
 assert controls['status']=='PASS'and recount['status']=='PASS'and grades['status']=='SAME_WALL'
 assert recount['growth_calls']==16 and recount['replay_calls']==12 and recount['stage1_calls']==4
 for g in grades['grades']:
  c=next(c for c in seal['calls']if c['name']==g['name']);check(c['call']['output']);data=read(c['path']);truth=None
  if g['variant']=='plant':
   path=read(P40/'PLANTS1040.json')['cases'][g['case']]['answer']['path']if g['source']=='1040'else P25/f'generated/answers/pilot_{g["case"]}.json'
   truth=read(path)['text']
  body_lengths=[0]*9;last_true_lengths=[0]*9;true_code='';deepest=0;last_rank=None;first_loss=None;checkpoints={};frontiers=0
  for row in map(json.loads,Path(c['call']['output']['path']).read_text().splitlines()):
   if row['type']=='summary':continue
   frontiers+=1
   # Check the published schedule directly from ciphertext prefix equality.
   rep=row['bodies'][0];expected=[j for j,ct in enumerate(data['ct'])if ct[:row['position']+1]==data['ct'][rep][:row['position']+1]];assert expected==row['bodies']
   for j in row['bodies']:body_lengths[j]+=1
   assert min(body_lengths)==row['complete_depth']
   rank=None
   if truth is not None:
    letters={truth[j][row['position']]for j in row['bodies']};assert len(letters)==1;true_code+=chr(97+letters.pop());rank=next((i+1 for i,p in enumerate(row['prefixes'])if p[0]==true_code),None)
    if rank is not None:deepest=frontiers;last_true_lengths=body_lengths[:];last_rank=rank
    elif first_loss is None:first_loss=frontiers
   if len(set(body_lengths))==1:checkpoints[body_lengths[0]]=rank
  if truth is not None:
   assert g['true_events']==deepest and g['true_body_depths']==last_true_lengths and g['true_uniform_depth']==min(last_true_lengths)and g['last_true_rank']==last_rank and g['first_loss_event']==first_loss
   for depth in [8,12,16,20]:
    target=g['at_depths'][str(depth)];assert target['censored']==(depth not in checkpoints)
    if depth in checkpoints:assert target['completed_wave']['true_rank']==checkpoints[depth]and target['completed_wave']['body_depths']==[depth]*9
  assert frontiers==g['summary']['steps']and min(body_lengths)==g['summary']['complete_depth']
  rows.append(dict(name=g['name'],independent_true_events=deepest if truth else None,independent_body_depths=last_true_lengths if truth else None,all_depth_checkpoints_agree=True))
 assert all(not a['loss_at_disclosed_join']for a in read(R/'ANATOMY1043.json')['rows']if a['source']=='1040')
 native=sum(c['summary']['seconds']for c in recount['calls']);assert all(c['summary']['seconds']<240 for c in recount['calls']if not c['name'].startswith('control_'))
 assert recount['physical_failures']==0 and recount['all_initial_pins_unchanged']
 for d in controls['distribution_checks']:assert d['max_abs_difference']<1e-9 and d['max_normalization_error']<1e-9
 assert all(c['exact_frontiers']and c['exact_summary_except_clock']for c in controls['replays'])and controls['fault']['ranking_changed']
 clockrows=[json.loads(s)for s in(R/'CLOCK1043.jsonl').read_text().splitlines()];first_call=next(r for r in clockrows if r['stage']=='before_call'and r['name']=='natural_order5_0');grading=next(r for r in clockrows if r['stage']=='stage2_grading_start')
 assert read(R/'PROTOCOL_PUSHED1043.json')['utc']<first_call['utc']and seal['utc']<grading['utc']
 scripts=list((ROOT/'scripts').glob('gq1043_*.py'))
 for p in scripts:ast.parse(p.read_text())
 note=ROOT/'notes/GROW_REPLAY_20261105.md';links=re.findall(r'\]\(([^)]+)\)',note.read_text());assert all((note.parent/link).is_file()for link in links)
 manifest=read(R/'GENERATED_MANIFEST1043.json');assert all(Path(z['path']).stat().st_size==z['bytes']for z in manifest['files'])
 write(R/'CHECKS1043.json',dict(status='PASS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),syntax_files=[pin(p)for p in scripts],independent_true_rank_replay=rows,score_controls=True,protocol_pushed_before_calls=True,all_outputs_sealed_before_grading=True,natural_losses_before_joins=True,all_replay_native_calls_under240seconds=True,native_growth_seconds=native,physical_reencryptions=recount['distinct_prefix_keyword_reencryptions'],physical_failures=0,all_initial_pins_unchanged=True,generated_manifest_size_checks=len(manifest['files']),note_links_valid=len(links),artifact_budget='Run on staged changes immediately before final commit.',gate_calls=0,eye_calls=0))
 clock('final_validation_complete')
if __name__=='__main__':main()
