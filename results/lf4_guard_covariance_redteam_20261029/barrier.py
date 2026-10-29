"""Pre-main serialized semantic-fault barrier. Every repair requires full rerun."""
import pathlib,json,copy,sys,itertools,shutil
from pipeline import export,finalize,dump,digest,canonical,lines,verdict
from physical import toy,Deck,make_path,relabel
HERE=pathlib.Path(__file__).resolve().parent

def fixture_jobs():
 k=toy(6,2);jobs=[]
 def add(name,**kw):
  z={'id':f'343000000:{name}','key':k,'mode':'LF4','guard':True,'left':[0,0],'right':[0,1],'suffix':[0,0,0,1,0,1],'control':'fixture','language':'fixture'};z.update(kw);jobs.append(z)
 add('reachable_burn3_conflict',control='ordinary')
 add('conflict_before_burn',suffix=[1,0,0])
 add('conflict_after_burn',suffix=[0,0,0,0])
 add('reset_sentinel_identical',left=[],right=[],suffix=[0,1,0,0,1,1,0,1])
 add('relative_relabel',right_relabel_existing=[1,2,3,4,5,0])
 add('right_censored',left=[],right=[],suffix=[1])
 for mode in ['LF4','K0']:
  for guard in [False,True]:add(f'global_{mode}_{guard}',mode=mode,guard=guard,right=[0,0],right_relabel_left=[2,3,4,5,0,1],control='global_complete_state',suffix=[0,1,1,0,0,1]*4)
 s={'D':list(range(6)),'h':[0,1,0],'last':0};t=relabel(s,[2,3,4,5,0,1]);add('compatible_previous',override_left=s,override_right=t,suffix=[0,0,1,0,1,1])
 t=copy.deepcopy(s);t['last']=1;add('incompatible_previous',override_left=s,override_right=t,suffix=[0,0,1,0,1,1])
 kk=toy(7,3);s={'D':list(range(7)),'h':[],'last':0};t={**s,'last':1};add('unvisited_bank_failure',key=kk,override_left=s,override_right=t,suffix=[1])
 nc=toy(6,2);nc['actions']=[[1,2,0,3,4,5],[0,2,3,1,4,5]];assert [nc['actions'][0][p] for p in nc['actions'][1]]!=[nc['actions'][1][p] for p in nc['actions'][0]]
 add('noncommuting_actions',key=nc,left=[1,0],right=[0,1],suffix=[0,1,0,0,1,1,0,1,1,0])
 # 32 independent report identities, an instrument sensitivity exercise only.
 for i in range(32):
  for typ in ['broken2','broken13','preserving']:
   x=list(range(13))+[0,2,3];y=x.copy()
   if typ=='broken2':x=[0,1,0]+list(range(3,16));y=[1,0,0]+list(range(3,16))
   if typ=='broken13':y[13]=1
   add(f'instrument_{i}_{typ}',kind='nonphysical_time_varying_labels',mode='COUNTER_INSTRUMENT',guard=False,trial=343000000+i,pair=0,left=[],right=[],suffix=[0]*len(x),left_cipher=x,right_cipher=y,control=typ)
 return jobs

def run(dest):
 jobs=fixture_jobs();assert not dest.exists();out=export(dest,jobs)
 records=[x['record'] for x in lines(dest/'traces.jsonl')];by={r['id'].split(':',1)[1]:r for r in records}
 assert by['reachable_burn3_conflict']['measure']['3']['visited']['first_conflict']==2
 assert by['conflict_before_burn']['measure']['0']['visited']['first_conflict']==2
 assert by['conflict_after_burn']['measure']['0']['visited']['first_conflict']==3
 u=by['unvisited_bank_failure'];assert u['measure']['0']['raw_bank_failure']==0 and u['measure']['0']['visited']['censored']
 # Active bank guard that leaves the selected emission unchanged.
 assert any(z['guard_bank_activation'] and not z['selected_emission_change'] for r in records if not r.get('nonphysical') for arm in ['suffix_trace_left','suffix_trace_right'] for z in r[arm])
 active=next((i,t) for i,r in enumerate(records) if not r.get('nonphysical') for t,z in enumerate(r['suffix_trace_left']) if z['guard_bank_activation'])
 pi=next(i for i,r in enumerate(records) if not r.get('nonphysical') and r['id'].endswith('noncommuting_actions'))
 rejections={};root=dest.parent/(dest.name+'_faults');root.mkdir()
 faults=['previous_face','persistent_update_timing','guard_restoration','map_direction','guard_activation','missing_path','duplicate_path']
 for fault in faults:
  d=root/fault;d.mkdir();shutil.copyfile(dest/'jobs.jsonl',d/'jobs.jsonl');rr=copy.deepcopy(records)
  if fault=='previous_face':rr[0]['suffix_trace_left'][0]['before']['last']=(rr[0]['suffix_trace_left'][0]['before']['last']+1)%6
  if fault=='persistent_update_timing':rr[pi]['suffix_trace_left'][0]['after']['D']=rr[pi]['suffix_trace_left'][0]['before']['D'].copy()
  if fault=='guard_restoration':
   i,t=active;z=rr[i]['suffix_trace_left'][t];pos=z['before']['D'].index(z['before']['last']);tmp=z['before']['D'].copy();spare=next(p for p in range(len(tmp)) if p not in rr[i]['job']['key']['read']);tmp[pos],tmp[spare]=tmp[spare],tmp[pos];a=z['input'];z['after']['D']=[tmp[p] for p in rr[i]['job']['key']['actions'][a]]
  if fault=='map_direction':
   inv=lambda p:[p.index(i) for i in range(len(p))];idx=next(i for i,r in enumerate(rr) if not r.get('nonphysical') and r['measure']['0']['raw_map']!=inv(r['measure']['0']['raw_map']));rr[idx]['measure']['0']['raw_map']=inv(rr[idx]['measure']['0']['raw_map'])
  if fault=='guard_activation':
   i,t=active;rr[i]['suffix_trace_left'][t]['guard_bank_activation']=False
  if fault=='missing_path':rr.pop()
  if fault=='duplicate_path':rr.append(copy.deepcopy(rr[0]))
  with (d/'traces.jsonl').open('w') as f:
   for r in rr:f.write(canonical({'record':r,'sha256':digest(r)})+'\n')
  try:finalize(d)
  except (AssertionError,ValueError,KeyError) as e:rejections[fault]={'rejected':True,'reason':str(e)}
  else:raise AssertionError('accepted semantic fault '+fault)
 # Empty-directory reconstruction through exporter, physical reload, counters, report.
 rebuild=dest.parent/(dest.name+'_empty_rebuild');assert not rebuild.exists();export(rebuild,jobs)
 equal={s:(dest/s).read_bytes()==(rebuild/s).read_bytes() for s in ['jobs.jsonl','traces.jsonl','SUMMARY.json','TABLES.csv','REPORT.md']};assert all(equal.values())
 assert verdict(False,True,True)=='IMPLEMENTATION_DISCREPANCY';assert verdict(True,False,True)=='INCOMPLETE';assert verdict(True,True,False)=='CONDITIONAL_GUARANTEE_CONFIRMED';assert verdict(True,True,True)=='GUARANTEE_COUNTEREXAMPLE'
 # Mixed numeric histogram keys 2/13 coexist with censored after actual JSON reload.
 mixed={}
 for x in out['tables']:
  if x['burn']==0 and x['mode']=='COUNTER_INSTRUMENT':mixed.update(x['first_conflict_hist'])
 assert {'2','13','censored'}<=set(mixed)
 receipt={'status':'PASS','paths':len(jobs),'rejections':rejections,'empty_directory_byte_identity':equal,'mixed_histogram_keys':mixed,'report_sensitivity':'32/32 broken at tick2, 32/32 broken at tick13, 32/32 preserving; explicitly nonphysical carriers','reachable_witness':by['reachable_burn3_conflict'],'verdict_branches':4}
 dump(dest/'BARRIER.json',receipt);return receipt
if __name__=='__main__':run(pathlib.Path(sys.argv[1]))
