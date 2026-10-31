"""Pinned reference fallback, before fresh generation, under Stage4's old clock."""
from run753 import *
from consumers753 import *
def ensure():
 selection=read('METHOD_SELECTION.json');methods=read('METHODS.json');screen=read('SCREEN_ROWS.json')
 reached=any((r.get('classes') or 0)>0 for r in screen if r['cell']=='EYE');gained=any((m.get('gain_complete_n9') or 0)>1 for m in methods)
 if selection['selected'] is not None and (reached or gained or any(m['family']=='M1' and m['bench']=='PASS' for m in methods)):return
 start=next(json.loads(s) for s in (ROOT/'CLOCK.jsonl').read_text().splitlines() if json.loads(s)['stage']=='stage4_before');deadline=read('START.json')['monotonic']+start['awake_seconds']+1800;set_stage_deadline(max(0,deadline-time.monotonic()))
 save('STAGE4_INITIAL_SELECTION.json',selection);reference=dict(name='baseline',family='M1',bench='REFERENCE',reason='Pinned Glucose4.1 defines all30 complete BENCH catalogues; unedited encoder/replay/grader and deterministic D1 controls. Existing reference, not a new-method pass.')
 if not any(m['name']=='baseline' for m in methods):methods.append(reference)
 rows=[];chosen=read('SCREEN_N9_SELECTION.json')['rows']
 for tag,cell,cap in [(749200000,'EYE',180),(749200001,'EYE',180)]+[(r['tag'],'N9',60) for r in chosen]:
  p=read(f'generated/solver/packet{tag}.input.json');pp=p['params'];meta=dict(tag=tag,cell=cell,N=pp['n'],A=pp['a'],m=pp['m'],L=sum(pp['lengths']),lengths=pp['lengths'])
  if deadline-time.monotonic()<cap+3:r=dict(status='NOT_RUN',first_class=None,classes=None,complete=False,method='baseline',blocker='Original Stage4 limit')
  else:r=run(tag,f'reference_screen_{tag}',cap,'catalogue','baseline')
  rows.append(dict(**r,**{k:v for k,v in meta.items() if k not in r}));save('REFERENCE_SCREEN_UNGRADED.json',rows)
 barrier=dict(sealed=True,ended_tags=[r['tag'] for r in rows]);save('REFERENCE_SCREEN_OUTPUT_SEAL.json',dict(**barrier,outputs=[dict(output=r.get('output'),sha256=r.get('output_sha256')) for r in rows]))
 for r in rows:
  if r.get('output'):grade(r,barrier)
 screen+=rows;save('SCREEN_ROWS.json',screen);save('REFERENCE_SCREEN_ROWS.json',rows);save('METHODS.json',methods);save('BASELINE_REFERENCE.json',reference)
 selection.update(selected='baseline',reference_fallback=True,rule='No admitted new M1 fallback/reach/gain; use the pinned Glucose4.1 reference that defines BENCH. No new-method bench credit.',checkpoint=clock('stage4_reference_checkpoint'));save('METHOD_SELECTION.json',selection)
 state=read('CONTROL_STATE.json');state['methods']=methods;save('CONTROL_STATE.json',state)
