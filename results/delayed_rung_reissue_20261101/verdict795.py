"""Serialized first-match decisions, renderer/parser and independent recount."""
from common795 import *
import copy,re,statistics
LABELS=['FAILED_CONTROL','CONTROL_ORDER_MISSED','INCOMPLETE','INSTRUMENT_WEAK','ROUTE','WALL','MIDDLE']
def seal(name,value):
 save(name,value);(D/(name+'.sha256')).write_text(objsha(value)+'\n')
def unseal(name):
 x=read(name);assert (D/(name+'.sha256')).read_text().strip()==objsha(x);return x
def rowcheck(r):
 assert r['family'] in ['I','R'] and r['role'] in ['main','null','pilot','rig']
 assert r['cpu_kind']=='inclusive_process' and r['d']==3 and r['source_support']=='753_exact'
 assert not r['answer_access'] and not r['supplied_in_unknown'] and not r['recovery_credit']
 assert r['status'] in ['FOUND','CAP','UNSAT','ERROR','NOT_RUN']
 assert r['collected'] or r['status']=='NOT_RUN'
 if r['status']=='FOUND':assert r['physical_verified'] and r['legal'] and r['source_positive'] and 0<r['event_cpu']<=r['cap_cpu']
 else:assert r['event_cpu'] is None
 if r['status']=='UNSAT':assert r['exhaustive'] and not r['capped']
 if r['capped']:assert r['status']=='CAP' and not r['exhaustive']
def finalize(state_name,rows_name):
 s=unseal(state_name);rows=read(rows_name);assert len({r['tag'] for r in rows})==len(rows)
 for r in rows:rowcheck(r)
 out=dict(families={},recovery_credit=0,family_movement=0,null_qualification=s['null_qualification'])
 for f in ['I','R']:
  rs=[r for r in rows if r['family']==f and r['role']=='main'];rr=[r for r in rs if r['status']!='NOT_RUN'];hits=[r for r in rr if r['status']=='FOUND'];nulls=[r for r in rows if r['family']==f and r['role']=='null']
  label='FAILED_CONTROL' if not s['controls_pass'] else 'CONTROL_ORDER_MISSED' if not s['control_order'] else 'INCOMPLETE' if len(rr)<8 else 'INSTRUMENT_WEAK' if not s['instrument'][f] else 'ROUTE' if len(hits)>=6 else 'WALL' if len(hits)<=1 else 'MIDDLE'
  out['families'][f]=dict(label=label,n=len(rr),found=len(hits),capped=sum(r['status']=='CAP' for r in rr),missing=8-len(rr),plant=sum(r.get('plant_equivalent') is True for r in hits),rival=sum(r.get('plant_equivalent') is False for r in hits),ungraded=sum('plant_equivalent' not in r for r in hits),null_n=sum(r['status']!='NOT_RUN' for r in nulls),null_found=sum(r['status']=='FOUND' for r in nulls),null_capped=sum(r['status']=='CAP' for r in nulls),null_unsat=sum(r['status']=='UNSAT' for r in nulls),inclusive_cpu=sum(r['consumed_cpu'] for r in rr+nulls),event_cpu=[r['event_cpu'] for r in hits],censoring=[dict(tag=r['tag'],right_censored=r['status']=='CAP',endpoint_cpu=r['event_cpu'] if r['status']=='FOUND' else r['cap_cpu'] if r['status']=='CAP' else None) for r in rr])
 return out
def render(x):
 text='|Family|Label|n|Found|Capped|Missing|Plant|Rival|Null n|Null found|Inclusive CPU|\n|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n'
 for f,v in x['families'].items():text+='|'+ '|'.join(map(str,[f,v['label'],v['n'],v['found'],v['capped'],v['missing'],v['plant'],v['rival'],v['null_n'],v['null_found'],f"{v['inclusive_cpu']:.6f}"]))+'|\n'
 return text
def parse_render(text):
 out={}
 for line in text.splitlines()[2:]:
  x=line.split('|')[1:-1];assert len(x)==11;out[x[0]]=dict(label=x[1],n=int(x[2]),found=int(x[3]),capped=int(x[4]),missing=int(x[5]),plant=int(x[6]),rival=int(x[7]),null_n=int(x[8]),null_found=int(x[9]),inclusive_cpu=float(x[10]))
 return out
def independent_validate(out,state_name,rows_name,rendered):
 state=unseal(state_name);rs=read(rows_name);parsed=parse_render(rendered)
 for family in ('I','R'):
  main=[r for r in rs if r['role']=='main' and r['family']==family and r['status']!='NOT_RUN'];hits=[r for r in main if r['event_cpu'] is not None];v=out['families'][family]
  assert len(main)==v['n'] and len(hits)==v['found'] and v['missing']==8-len(main)
  assert v['plant']==sum(r.get('plant_equivalent') is True for r in hits) and v['rival']==sum(r.get('plant_equivalent') is False for r in hits)
  assert v['capped']==sum(r['capped'] for r in main)
  expected=LABELS[0] if not state['controls_pass'] else LABELS[1] if not state['control_order'] else LABELS[2] if len(main)<8 else LABELS[3] if not state['instrument'][family] else LABELS[4] if len(hits)>5 else LABELS[5] if len(hits)<2 else LABELS[6]
  assert expected==v['label'];assert all(parsed[family][k]==v[k] for k in parsed[family] if k!='inclusive_cpu');assert abs(parsed[family]['inclusive_cpu']-v['inclusive_cpu'])<.000001
 assert out['recovery_credit']==out['family_movement']==0;return True
def fixture_row(tag,f,status='CAP',role='main'):
 hit=status=='FOUND';return dict(tag=tag,family=f,role=role,status=status,cpu_kind='inclusive_process',d=3,source_support='753_exact',answer_access=False,supplied_in_unknown=False,recovery_credit=0,collected=True,physical_verified=hit,legal=hit,source_positive=hit,event_cpu=1.25 if hit else None,cap_cpu=180,consumed_cpu=1.3 if hit else 180.01,exhaustive=status=='UNSAT',capped=status=='CAP',plant_equivalent=False)
def controls():
 receipts=[]
 for label in LABELS:
  s=dict(controls_pass=label!='FAILED_CONTROL',control_order=label!='CONTROL_ORDER_MISSED',instrument={f:label!='INSTRUMENT_WEAK' for f in ['I','R']},null_qualification='BUILT')
  count=6 if label=='ROUTE' else 2 if label=='MIDDLE' else 0;rows=[fixture_row(795990000+j+fidx*100,f,'FOUND' if j<count else 'CAP') for fidx,f in enumerate(['I','R']) for j in range(7 if label=='INCOMPLETE' else 8)]
  seal('generated/controls/state.json',s);save('generated/controls/rows.json',rows);out=finalize('generated/controls/state.json','generated/controls/rows.json');rendered=render(out);independent_validate(out,'generated/controls/state.json','generated/controls/rows.json',rendered);assert all(x['label']==label for x in out['families'].values());receipts.append(dict(label=label,serialized=True,renderer_parser_validator=True))
 faults=[]
 base=fixture_row(795999000,'I','FOUND')
 for name,patch in [('wrong_delay',dict(d=0)),('source_relaxed',dict(source_support='relaxed')),('oracle_leak',dict(supplied_in_unknown=True)),('answer_access',dict(answer_access=True)),('cap_as_unsat',dict(status='UNSAT',capped=True,exhaustive=False,event_cpu=None)),('first_class_as_recovery',dict(recovery_credit=1))]:
  rejected=False
  try:rowcheck({**base,**patch})
  except AssertionError:rejected=True
  assert rejected;faults.append(dict(fault=name,rejected=True))
 # A legal rival must count. Corrupt a real result and use the independent validator.
 s=dict(controls_pass=True,control_order=True,instrument=dict(I=True,R=True),null_qualification='BUILT');seal('generated/controls/state.json',s);rows=[fixture_row(795998000+j+fi*100,f,'FOUND' if j<6 else 'CAP') for fi,f in enumerate(['I','R']) for j in range(8)];save('generated/controls/rows.json',rows);x=finalize('generated/controls/state.json','generated/controls/rows.json');assert x['families']['I']['found']==6 and x['families']['I']['rival']==6
 bad=copy.deepcopy(x);bad['families']['I']['found']=0
 try:independent_validate(bad,'generated/controls/state.json','generated/controls/rows.json',render(bad));raise RuntimeError('rival discarded')
 except AssertionError:pass
 faults.append(dict(fault='rival_as_failure',rejected=True));save('FINALIZER_CONTROLS.json',dict(labels=receipts,faults=faults))
