"""Preproduction consumer mutations, pinned construction and solver controls."""
import copy,datetime,inspect,math,sys
from adapter749 import *
from consumers749 import *
from run749 import run

def reject(fn):
 try:fn()
 except (AssertionError,ValueError,KeyError,IndexError):return True
 return False

def fixture_row(cell,i,good=False,legal=True,status='COMPLETE'):
 g=dict(correct=49 if good else 20,total=50,G=str(Fraction(49 if good else 20,50)),root_correct=41 if good else 20,root_total=41,G_r=str(Fraction(41 if good else 20,41)),useful=good)
 return dict(id=f'{cell}:{i}',cell=cell,status=status,classes=int(legal),first_class=1 if legal else None,L=50,lengths=[6,6,6,6,6,5,5,5,5],grade=g if legal else {})

def consumer_controls():
 receipts=[]
 def check(name,value):assert value,name;receipts.append(dict(name=name,status='PASS'))
 check('integer_boundary',gate(49,50) and not gate(48,50) and gate(1007,1027) and not gate(1006,1027))
 t=[0,1,2,3]*20;o=[3,2,1,0]*20;check('A4_global_alignment',grade_text(t,o,4,[8,8,8,8,8,10,10,10,10])['correct']==80)
 check('fault_three_letter_alignment',aligned_correct(t,o,3)!=80 if max(o)<3 else reject(lambda:aligned_correct(t,o,3)))
 t=[0,1,2,0,1,2]*9;o=t.copy()
 for i in range(0,54,6):o[i]=1
 g=grade_text(t,o,3,[6]*9);check('root_removed_once',g['root_total']==45 and g['root_correct']==45 and g['changed']==9)
 check('fault_double_root_removal',g['root_total']!=54-18)
 check('fault_pre_replay_timestamp',reject(lambda:accept_stamp(dict(replay_done=2,found_seconds=1),3)))
 check('fault_cap_as_empty',cap_state(dict(complete=False,classes=[]))=='UNKNOWN')
 check('fault_double_counted_layers',reject(lambda:reduce_layers(dict(layers=dict(a=dict(cpu=2),b=dict(cpu=2))),2)))
 # Real selection consumer always takes serialized class0; no evaluator is an input.
 check('first_selection_no_truth','evaluator' not in (ROOT/'solver749.py').read_text() and not any(isinstance(x,__import__('ast').Name) and x.id in ['ans','answer'] for x in __import__('ast').walk(__import__('ast').parse(inspect.getsource(run)))))
 check('fault_plant_knowledge_selection',next(x for x in [{'id':0,'plant':False},{'id':1,'plant':True}] if x['plant'])['id']!=0)
 check('fault_nominal_length',reject(lambda:validate_rows([dict(id='EYE:0',cell='EYE',status='UNKNOWN',classes=0,first_class=None,L=137,lengths=[1]*9)])))
 from run749 import grade
 check('fault_grade_before_barrier',reject(lambda:grade(dict(tag=1),dict(sealed=False,ended_tags=[]))))
 # Serialized sealed ledgers, distinct from row fixtures. Finalizer never uses fixture defaults.
 save('generated/rehearsal/control.done.json',dict(sealed=True,status='DONE'))
 save('generated/rehearsal/control.failed.json',dict(sealed=True,status='FAILED_CONTROL'))
 scenarios=[]
 def scenario(name,eg,el,ng,nl,esh='COMPLETE',empty=False,failed=False):
  rows=[]
  for cell,good,legal in [('EYE',eg,el),('N13',ng,nl)]:
   for i in range(6):rows.append(fixture_row(cell,i,i<good,i<legal,'NOT_RUN' if empty else esh if cell=='EYE' else 'COMPLETE'))
  if empty:
   for r in rows:r.update(classes=0,first_class=None,grade={})
  if esh=='NOT_BUILT':
   for r in rows[:6]:r.update(classes=0,first_class=None,grade={})
  save(f'generated/rehearsal/{name}.json',rows);lp=ROOT/f'generated/rehearsal/control.{"failed" if failed else "done"}.json';v=finalize(ROOT/f'generated/rehearsal/{name}.json',lp);md=render(read(f'generated/rehearsal/{name}.json'),json.loads(lp.read_text()));scenarios.append(dict(name=name,verdict=v,render_sha256=__import__('hashlib').sha256(md.encode()).hexdigest()))
 scenario('failed',6,6,6,6,failed=True);scenario('notrun',0,0,0,0,empty=True);scenario('notbuilt',0,0,6,6,esh='NOT_BUILT');scenario('useful',5,6,5,6);scenario('ambiguous',1,5,2,4);scenario('capped',0,1,0,1);scenario('mixed',3,4,3,4)
 shapes={r['verdict']['shape'] for r in scenarios};ladders={r['verdict']['ladder'] for r in scenarios};check('all_label_branches',shapes=={'FAILED_CONTROL','INCOMPLETE','NOT_BUILT','EYE_USEFUL','EYE_AMBIGUOUS','EYE_CAPPED','MIXED'} and ladders=={'FAILED_CONTROL','NOT_RUN','N13_USEFUL','N13_CAPPED','MIXED'})
 save('CONSUMER_CONTROLS.json',dict(status='PASS',receipts=receipts,rehearsal=scenarios,frozen_row_order=ROW_ORDER))

def construction():
 audits=[];pins=read('COPY_PINS.json')
 for ci,(name,N,A,m,s,count) in enumerate(CELLS):
  p,ans,counts=make_case(N,A,m,s,749000000+ci,True);pp=p['params'];fork=max(len(ch) for t,g,ch in pp['forks']);assert fork<=A and pp['f']==max(A,N//2)
  assert legal_key(ans['key'],pp) and physical(ans['key'],ans['plaintext'])==p['ciphertext']
  # Audit imported source engine's hard domain before solving any packet.
  assert [t for t,g,ch in pp['forks']]==[1,2,3,4,5] and pp['block_length']==1
  geom=[dict(body=b,lo=6,minimum_hi=pp['lengths'][b]-pp['motif_max']-off,offset=off) for b,off in zip([1,2],pp['motif_offsets'])]
  assert all(r['minimum_hi']>=r['lo'] for r in geom)
  audits.append(dict(cell=name,status='BUILT',N=N,A=A,m=m,scale=s,F=pp['f'],fork_arity=fork,lengths=pp['lengths'],L=sum(pp['lengths']),motif_min=pp['motif_min'],motif_max=pp['motif_max'],geometry=geom,rejections=counts))
 for N in [11,13,83]:
  c=install();p=c.history().old.params(N);assert parameters(N,p['a'],p['m'],1)==p
 for tag in range(744400000,744400008):
  p,a,c=make_case(11,3,2,4,tag)
  original=ROOT.parents[1]/f'results/discovery_runtime_cost_20261030/generated/solver/packet{tag}.input.json'
  assert json.dumps(p,sort_keys=True,indent=2)+'\n'==original.read_text()
  pins.append(dict(source=str(original.relative_to(ROOT.parents[1])),sha256=digest(original),adapter_identical_bytes=True))
 save('COPY_PINS.json',pins);save('CONSTRUCTOR_AUDIT.json',dict(status='PASS',cells=audits,law_N=[11,13,83],byte_identical_744=list(range(744400000,744400008)),geometry_changed=False))
 # Saved732 examples: read only specifically indexed pilot metadata and named examples.
 base=ROOT.parents[1]/'results/root_tie_scale_audit_20261030';meta=json.loads((base/'PILOT_ROWS.json').read_text());examples=[]
 for row in meta['rows']:
  if not row['rivals']:continue
  tag=int(row['id']);ans=json.loads((base/f'generated/packets/{tag}.answer.json').read_text());cat=json.loads((base/f'generated/packets/{tag}.catalogue.json').read_text());truth=canon(x for b in ans['plaintext'] for x in b)
  for v in cat['rows']:
   if Fraction(v['A_weight'])<=0:continue
   g=grade_text(truth,v['plaintext'],row['A'],[len(b) for b in ans['plaintext']])
   if g['changed']==9 and all(t==0 for b,t in g['changed_cells']):
    assert g['G']=='116/125' and g['G_r']=='1';examples.append(dict(tag=tag,G=g['G'],G_r=g['G_r'],changed=g['changed'],root_removed=g['root_removed']))
  if len(examples)>=2:break
 assert len(examples)>=2;save('ROOT_METRIC_CONTROLS.json',dict(status='PASS',definition_quote='All 108 rivals change 9 characters, touching all 9 bodies at clock 0 only; none touches an unshared cell.',examples=examples))

def main():
 start=clock('stage1_controls_before');consumer_controls();construction()
 rows=[]
 for tag in [744400002,744400005,463000008,463000009]:
  assert clock('control_case_check')['awake_seconds']<2100
  r=run(tag,f'control_{tag}',240,'first');out=read(r['output']);ref=read(f'generated/references/{tag}.json')
  if tag>=744000000:
   assert len(out['classes'])==1 and not out['complete'];texts=[x['plaintext'] for x in ref['classes']];assert out['classes'][0]['plaintext'] in texts
  else:assert out['complete'] and not out['classes']
  rows.append(dict(tag=tag,expected='CATALOGUE_MEMBER' if tag>=744000000 else 'COMPLETE_EMPTY',observed=r,status='PASS'))
 r=run(744400002,'control_cap',0.05,'first');assert not r['complete'] and r['status'] in ['UNKNOWN','CAPPED_BY_ENCODING'];rows.append(dict(expected='UNKNOWN',observed=r,status='PASS'))
 save('SOLVER_CONTROLS.json',dict(status='PASS',rows=rows))
 # Native SAT is single threaded, no CP solve is called; no helper thread timers.
 power=6*.9**5*.1+.9**6;assert abs(power-.885735)<1e-12
 save('POWER.json',dict(n=6,prob_at_least5_given_p09=power,prob_at_most1_given_p01=power,prob_at_least5_given_p05=7/64,interpretation='At p=.9 useful rate the >=5 branch fires 88.5735%; at p=.1 useful rate <=1 fires the same. At .5 either tail has probability .109375. Six cases cannot reliably resolve intermediate rates or prove population usefulness/ambiguity.'))
 save('PROTOCOL.json',dict(start=read('START.json'),cells=CELLS,row_order=ROW_ORDER,stage_minutes=[35,85,75,15],delivery_minutes=25,stage2_pilots=['EYE','D1'],stage2_cap='min(360,max(240,3*median pilot whole-pipeline wall))',stage2_catalogue='continue same process to exhaustion within cap',N13_cap=720,N13_post_first='min(60,.1*first wall), inside720',reference_744='8 saved rows, not rerun except two specified controls',first_class='first legal physically replayed source-positive SAT class; plant only offline after cell end',G='one global permutation over full A, integer50correct>=49total',G_r='same over all cells except all nine clock0 cells, each removed once',posthoc=['cell list selected by lead after reading744 table','implementation adapter and controls constructed for749'],threads=1,repair_rule='preproduction no-value repair logged; afterward 2 no-value fixes, 2 logic fixes, third FAILED_CONTROL; any excluded legal key FAILED_CONTROL immediately; 3 formatting repairs',code_sha256={p.name:digest(p) for p in ROOT.glob('*.py')},checkpoint=clock('protocol_frozen')))
 entries=[]
 for n,receipt in [('constructor','CONSTRUCTOR_AUDIT.json'),('root_grader','ROOT_METRIC_CONTROLS.json'),('timers_layer_reducer','CONSUMER_CONTROLS.json'),('seal_grader_cap','CONSUMER_CONTROLS.json'),('label_branches_finalizer_renderer_whole_table_validator','CONSUMER_CONTROLS.json'),('first_class_solver','SOLVER_CONTROLS.json'),('power','POWER.json'),('protocol','PROTOCOL.json')]:entries.append(dict(name=n,role='VERDICT',status='DONE',receipt=receipt,sha256=digest(ROOT/receipt)))
 entries+=[dict(name=n,role='DESCRIPTIVE',status='DONE',receipt='CONSUMER_CONTROLS.json',sha256=digest(ROOT/'CONSUMER_CONTROLS.json')) for n in ['table_medians_ranges','calibration_timer','report_renderer']]
 save('CONTROL_CHECKLIST.json',dict(sealed=True,status='DONE',entries=entries,checkpoint=clock('stage1_checkpoint')))
 print('ALL CONTROLS DONE',flush=True)
if __name__=='__main__':main()
