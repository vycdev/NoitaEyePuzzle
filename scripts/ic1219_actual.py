"""One frozen gated Eye call per pass; exact legality tail separately authorized."""
from ic1219_campaign import *
from ic1219_root import load_packets

def location(o):
 return dict(status=o['status'],seconds=o['seconds'],deepest_visited_prefix=o.get('max_depth'),branches=o.get('branches'),orientations_tested=o.get('orientations_tested'),key_depths=o.get('key_depths'),where=o.get('where') or ('ROOT_PROPAGATION'if o['status']=='UNSAT'and o.get('max_depth',0)==0 else'EXACT_CHRONOLOGICAL_DFS'if o['status']=='UNSAT'else'NONE'if o['status']=='SAT'else'UNKNOWN_CAPPED'),first_rejecting_cell=None,telemetry_limit='Visited depth is not a certified longest legal prefix; key_depths are cumulative maxima through each visited orientation. This native port does not compute exact first-death cells; root is identified only with zero chronological depth.')
def sat_alert(d,o,ct,tag,gate):
 if o['status']!='SAT':return None
 verify(o,d,ct,SK);features=score(o['plaintext']);text='\n'.join(''.join(ABC[a]for a in row)for row in o['plaintext']);record=dict(name=d['name'],status='LEGAL_EYE_KEY',gated=gate,tag=tag,all1027_independently_reencrypted=True,exact_text=text,features=features,readable=bool(features['accepted_v3']),output=pin(G/f'outputs/{tag}.json'),solution_claim=False)
 dump('ALERT_EYE1219_'+d['name'],record);print('SAT EYE '+d['name']+' VERBATIM\n'+text,flush=True)
 if record['readable']:
  note=ROOT/'notes/ISOCOPY_20261109.md';note.write_text('**READABLE EYE CANDIDATE: '+d['name']+'**\n\n'+text+'\n\n'+note.read_text());checkpoint('readable Eye candidate exact re-encryption stop');raise SystemExit('READABLE_EYE_STOP')
 return record

def eye():
 clock('stage4_eye');gs=read(R/'GATES1219.json')['rows'];ds=read(R/'ISOCOPY1219.json')['hosts'];rows=[];passed=[g for g in gs if g['status']=='PASS']
 freeze=dict(name='FREEZE1219',utc=utc(),hybrids=[g['name']for g in passed],gates=[pin(R/('GATE1219_'+g['name']+'.json'))for g in passed],host_freeze=pin(R/'ISOCOPY1219.json'),pilot_decoder=pin(R/'PILOT_FREEZE1219.json'),binary=pin(G/'solver'),actual_runner=pin(ROOT/'scripts/ic1219_actual.py'),independent=pin(G/'replay'),independent_cpp=pin(ROOT/'scripts/ic1219_replay.cpp'),serializer=pin(ROOT/'scripts/ic1219_engine.py'),independent_code=pin(ROOT/'scripts/ic1219_models.py'),skeleton=pin(ROOT/'results/skelr_1205_20261108/SKELETON1205.json'),Eye=read(ROOT/'results/skelr3_1208_20261108/DECODER_FREEZE1208.json')['Eye'],cap_seconds=3600,parents='First four sealed1209PFXWORD7parents; equal3600s caps',contrasts='Four task-local known-legal packets per hybrid; unknown complete-key search at equal3600s caps',R='No literal letter crib. Same S2 equality hypotheses retained exactly as cg1212; finite atlas orientation loop replaces AF menu.',one_Eye_call_per_PASS=True,prior_exposure='All-nine geometry and Stage2 root design selection disclosed. No held-out evidence.',Eye_recovery_calls_before_this_freeze=0)
 dump('FREEZE1219',freeze);checkpoint('stage4 push gated Eye and equal-cap parent contrast freeze')
 assert subprocess.check_output(['git','show','origin/main:results/isocopy_1219_20261109/FREEZE1219.json'])==(R/'FREEZE1219.json').read_bytes()
 if not passed:dump('EYE1219',dict(rows=[],status='NO_GATE_PASS'));return
 packets=load_packets();eye_ct=packets[0][1];parents=packets[1:5]
 for gate in passed:
  d=next(d for d in ds if d['name']==gate['name']);controls=read(R/('CONTROLS1219_'+d['name']+'.json'));entries=[('Eye_'+d['name'],dict(host=d,ct=eye_ct,ties=SK),3600)]+[(f'parent_{d["name"]}_{j}',dict(host=d,ct=ct,ties=SK),3600)for j,(_,ct)in enumerate(parents)]
  for j,c in enumerate(controls['contrasts']):entries.append((f'contrast_{d["name"]}_{j}',read(ROOT/c['packet']['path']),3600))
  oo=wave(entries[:1],'Eye_'+d['name']);sat_alert(d,oo['Eye_'+d['name']],eye_ct,'Eye_'+d['name'],True);oo.update(wave(entries[1:],'Eye_comparisons_'+d['name']));dump('EYE_OUTPUT_SEAL1219_'+d['name'],dict(utc=utc(),outputs=[pin(G/f'outputs/{tag}.json')for tag in oo if(G/f'outputs/{tag}.json').exists()],all_before_parent_readability=True))
  o=oo['Eye_'+d['name']];alert=sat_alert(d,o,eye_ct,'Eye_'+d['name'],True);rr=dict(name=d['name'],Eye=location(o),parents=[],contrasts=[],readable=False if alert is None else alert['readable'])
  if alert:rr['exact_text']=alert['exact_text']
  for j,(n,ct)in enumerate(parents):
   p=oo[f'parent_{d["name"]}_{j}'];verify(p,d,ct,SK);rr['parents'].append(dict(packet=n,**location(p)))
  for j,c in enumerate(controls['contrasts']):
   p=oo[f'contrast_{d["name"]}_{j}'];cc=read(ROOT/c['packet']['path'])['ct'];verify(p,d,cc,SK)
   if p['status']=='UNSAT':rr['FAILED_CONTROL']=True;rr['invalidates_Eye_verdict']=True
   rr['contrasts'].append(dict(contrast=j,**location(p)))
  rows.append(rr);dump('EYE1219',dict(rows=rows));print('EYE',d['name'],rr,flush=True);checkpoint('stage4 Eye '+d['name']+' '+o['status']+' paired parents and legal contrasts')
 dump('STAGE4_1219',dict(status='COMPLETE',gates=len(gs),PASS=len(passed),Eye_calls=len(rows),utc=utc()));checkpoint('stage4 gated Eye comparisons complete')

def tail():
 clock('stage5_start');ds=read(R/'ISOCOPY1219.json')['hosts'];admitted=read(R/'ADMISSION1219.json')['admitted'];prior=read(R/'EYE1219.json')['rows']if(R/'EYE1219.json').exists()else[];called={r['name']for r in prior if r['Eye']['status']not in('NOT_RUN_TIME_LIMIT',)};retained=set(read(R/'ROOT1219.json')['retained']);wanted=[d for d in ds if d['name']in admitted and d['name']not in retained and d['name']not in called]
 # Unretained finite-state ports receive the same full controls before legality.
 ready=[]
 for d in wanted:
  cp=R/('CONTROLS1219_'+d['name']+'.json');c=read(cp)if cp.exists()else controls(d)
  if c['status']=='PASS':ready.append(d)
 tf=dict(name='TAIL_FREEZE1219',utc=utc(),hosts=[d['name']for d in ready],hybrids=pin(R/'ISOCOPY1219.json'),binary=pin(G/'solver'),actual_runner=pin(ROOT/'scripts/ic1219_actual.py'),independent=pin(G/'replay'),independent_cpp=pin(ROOT/'scripts/ic1219_replay.cpp'),decoder=pin(ROOT/'scripts/ic1219_engine.py'),controls=[pin(R/('CONTROLS1219_'+d['name']+'.json'))for d in ready],cap_seconds=1800,parents='First two sealed1209PFXWORD7parents',skeleton=pin(ROOT/'results/skelr_1205_20261108/SKELETON1205.json'),purpose='Owner explicitly authorized exact legality tail on admitted hybrids lacking any Eye call; no owner recovery gate or readable-fit credit from these ungated calls.',cutoff=(DEADLINE-dt.timedelta(minutes=25)).isoformat(),no_long_job=True)
 dump('TAIL_FREEZE1219',tf);checkpoint('stage5 push exact legality tail freeze and unretained port controls');assert subprocess.check_output(['git','show','origin/main:results/isocopy_1219_20261109/TAIL_FREEZE1219.json'])==(R/'TAIL_FREEZE1219.json').read_bytes()
 packets=load_packets();eye_ct=packets[0][1];parents=packets[1:3];rows=[]
 for d in ready:
  entries=[('tail_Eye_'+d['name'],dict(host=d,ct=eye_ct,ties=SK),1800)]+[(f'tail_parent_{d["name"]}_{j}',dict(host=d,ct=ct,ties=SK),1800)for j,(_,ct)in enumerate(parents)]
  oo=wave(entries[:1],'tail_'+d['name'],DEADLINE-dt.timedelta(minutes=25));sat_alert(d,oo['tail_Eye_'+d['name']],eye_ct,'tail_Eye_'+d['name'],False);oo.update(wave(entries[1:],'tail_parents_'+d['name'],DEADLINE-dt.timedelta(minutes=25)));o=oo['tail_Eye_'+d['name']];alert=sat_alert(d,o,eye_ct,'tail_Eye_'+d['name'],False);rr=dict(name=d['name'],Eye=location(o),parents=[],owner_gate_credit=False,readable=False if alert is None else alert['readable'])
  if alert:rr['exact_text']=alert['exact_text']
  for j,(n,ct)in enumerate(parents):p=oo[f'tail_parent_{d["name"]}_{j}'];verify(p,d,ct,SK);rr['parents'].append(dict(packet=n,**location(p)))
  rows.append(rr);dump('TAIL1219',dict(rows=rows,utc=utc()));print('TAIL',d['name'],rr,flush=True);checkpoint('stage5 exact legality '+d['name']+' '+o['status'])
 if not ready:dump('TAIL1219',dict(rows=[],utc=utc()))
 dump('TAIL_EXHAUSTION1219',dict(utc=utc(),admitted=admitted,already_called=sorted(called),tail_called=[r['name']for r in rows],eligible_roots_all_done=True,remaining_stage5_actions=0,reason='All admitted unretained designs have their single authorized legality call; retained designs follow their separate pilot/gate disposition. No duplicate Eye calls or long jobs.',owner_gate_credit=False));checkpoint('stage5 finite absorbing tail exhausted ')


if __name__=='__main__':{'eye':eye,'tail':tail}[sys.argv[1]]()
