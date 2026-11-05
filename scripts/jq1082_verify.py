"""Independent receipts, coverage and native transcript recount for step1082."""
from jq1082_common import *
import math
def intervals(rows,lo,hi):
 total=0
 for x in rows:
  assert x['begin']==lo and lo<x['end']<=x['requested_end']
  assert x['seed_count']==x['end']-lo==sum(x['depth_histogram'].values())
  assert x['complete']==(x['end']==x['requested_end']);lo=x['end'];total+=x['seed_count']
 assert lo==hi
 return dict(seeds=total,chunks=len(rows),native_seconds=sum(x['seconds']for x in rows))
def census():
 old=read(ROOT/'results/copy_premise_1072_20261105/EYE1072_M69-09.json');mid=read(TP/'EYE1078_M69-09.json');new=read(R/'EYE1082_M69-09.json');receipts=[];cthash=None;hits=[]
 for obj,lo,hi in [(old,0,1739980800),(mid,1739980800,3690266624),(new,3690266624,new['covered_range'][1])]:
  assert sha(ROOT/obj['output']['path'])==obj['output']['sha256'];z=read(ROOT/obj['output']['path']);v=intervals(z['rows'],lo,hi);receipts.append(dict(range=[lo,hi],**v));hits+=z['hits']
  assert cthash is None or cthash==z['input_sha256'];cthash=z['input_sha256']
  assert sum([x['hits']for x in z['rows']],[])==z['hits']
  assert read(ROOT/obj['seal']['path'])['sha256']==obj['output']['sha256']
 assert new['combined_range']==[0,new['covered_range'][1]]and new['legal_keys']==hits
 n=read(ROOT/'results/copy_premise_1072_20261105/NULLS1072_M69-09.json');nt=0
 for row in n['rows']:
  for k in ['input','output']:assert sha(row[k]['path'])==row[k]['sha256']
  z=read(row['output']['path']);assert z['complete']and not z['hits'];nt+=sum(v['seed_count']for v in z['rows'])
  for v in z['rows']:assert v['seed_count']==v['end']-v['begin']==sum(v['depth_histogram'].values())
  ip=read(row['input']['path']);assert ip['ranges']==row['ranges']and ip['seed']==row['seed']
 assert nt==33554432
 write(R/'RECOUNT_CENSUS1082.json',dict(status='PASS',intervals=receipts,joined_range=new['combined_range'],total_seeds=sum(x['seeds']for x in receipts),null_seeds=nt,nulls=4,new_null_calls=0,legal_keys=len(hits),verdict=new['label'],resume_range=new['resume_range'],same_ciphertext=True,no_gap_or_overlap=True))
def quantile(xs,q):
 xs=sorted(xs);p=(len(xs)-1)*q;i=int(p);return xs[i]+(xs[min(i+1,len(xs)-1)]-xs[i])*(p-i)if xs else None
def menu():
 import jq1056_runner as m
 work=G/'production1021';jobs=m.production_plan();rows=[];groups={};times={};names=set()
 starts_by_index=collections.defaultdict(list)
 for sp in (work/'attempts').glob('*.start.json'):starts_by_index[int(sp.name[:6])].append(sp)
 for p in sorted((work/'calls').glob('*.json')):
  i=int(p.stem);j=jobs[i];x=read(p);assert x['name']==j['name']and x['name']not in names;names.add(x['name']);rows.append(x)
  assert sha(work/x['output_path'])==x['output_sha256'];raw=[json.loads(s)for s in (work/x['output_path']).read_text().splitlines()];out=raw[-1]
  assert out['summary']and out['hits']==x['hits']==sum('q'in v for v in raw);assert x['exhaustive']==out['exhaustive']and x['status']==out['status']
  if out['exhaustive']and not out['hits']:assert out['status']=='EMPTY'and out['words']==729 and out['last_keyword']==[26,26,0,0]
  assert hashlib.sha256(j['raw_input'].encode()).hexdigest()==x['input_sha256'];assert m.digest(m.semantic_output(raw))==x['semantic_output_sha256']
  starts=sorted(starts_by_index[i]);assert starts
  completed=0
  for sp in starts:
   a=read(sp);op=work/a['output_path'];pp=m.Runner.parse_output(op)if op.exists()else[]
   completed+=bool(pp and pp[-1].get('summary'))
  assert completed==1,'COMPLETED_CALL_REPEATED'
  k=x['kind'];t=groups.setdefault(k,dict(calls=0,keys=0,surviving_calls=0,caps=0,native_seconds=0.,wall_seconds=0.));t['calls']+=1;t['keys']+=x['hits'];t['surviving_calls']+=x['hits']>0;t['caps']+=not x['exhaustive'];t['native_seconds']+=out.get('seconds',0);t['wall_seconds']+=x['wall_seconds']or 0
  times.setdefault(k,[]).append(x['wall_seconds']if x['wall_seconds']is not None else out.get('seconds',0))
 for k,t in groups.items():
  t.update(median_seconds=quantile(times[k],.5),p90_seconds=quantile(times[k],.9),p99_seconds=quantile(times[k],.99),cap_rate=t['caps']/t['calls'],survivor_rate=t['surviving_calls']/t['calls'])
 unrun=[dict(index=i,name=j['name'],rank=j['rank'],kind=j['kind'])for i,j in enumerate(jobs)if j['name']not in names];write(G/'UNRUN1082.json',unrun)
 completed_indices=sorted(int(p.stem)for p in(work/'calls').glob('*.json'));assert completed_indices==list(range(len(rows))),'NONPREFIX_MENU_COVERAGE'
 real=groups.get('real',{});decoys=[x for k,x in groups.items()if k!='real'];dc=sum(x['calls']for x in decoys);ds=sum(x['surviving_calls']for x in decoys);dr=ds/dc if dc else None
 lead=bool(real.get('surviving_calls',0)and dr is not None and real['survivor_rate']>dr)
 caps=sum(x['caps']for x in groups.values());keys=sum(x['keys']for x in groups.values())
 partial=[]
 for p in sorted((work/'attempts').glob('*_PARTIAL_KEYS.json')):
  z=read(p);assert z['call']in {j['name']for j in jobs};assert z['emitted']
  partial.append(dict(receipt=pin(p),call=z['call'],keys=len(z['emitted'])))
 keys+=sum(x['keys']for x in partial)
 dtimes=sum([v for k,v in times.items()if k!='real'],[])
 combined_decoys=dict(calls=dc,surviving_calls=ds,keys=sum(x['keys']for x in decoys),caps=sum(x['caps']for x in decoys),median_seconds=quantile(dtimes,.5),p90_seconds=quantile(dtimes,.9),p99_seconds=quantile(dtimes,.99),cap_rate=sum(x['caps']for x in decoys)/dc if dc else None,survivor_rate=dr)
 verdict='EYE_CANDIDATE'if keys else'EYE_EMPTY'if len(rows)==len(jobs)and not caps else'UNKNOWN_CAPS'if not unrun else'EYE_PARTIAL'
 write(R/'MENU1082.json',dict(status='PASS',verdict=verdict,calls=len(rows),total=len(jobs),unrun=len(unrun),caps=caps,keys=keys,partial_key_receipts=partial,groups=groups,combined_decoys=combined_decoys,decoy_rate=dr,real_above_decoy_rate=lead,resume=unrun[0]if unrun else None,resume_command=[PY,'-B','scripts/jq1082_launch.py','1021'],unrun_list=pin(G/'UNRUN1082.json'),no_completed_retry=True,frozen_order=True,all_summaries_and_hashes_recounted=True))
def longjob(base):
 rows=[];machines={};fr=read(OLD/'FREEZE989.json')
 frozen_ranges=definitions(ROOT/'scripts/m69c_989_engine.py',{'ranges'})['ranges']
 for id in ['M69-03','M69-10','M69-04']:
  if not(base/id/'INPUTS.json').exists():continue
  inp=read(base/id/'INPUTS.json');q=next(x for x in fr['proposals']if x['id']==id);assert inp['proposal']==q
  jq=next(x for x in read(TP/'JOBQUEUE1078.json')['items']if x['id']==id)
  assert [x['seed']for x in inp['nulls']]==jq['nulls']['seeds']and q['W']==jq['nulls']['window']
  for p in inp['nulls']:assert p['ranges']==frozen_ranges(q,random.Random(p['seed']).randrange(*q['domain']),q['W'],0)
  stats=dict(eye_seeds=0,eye_seconds=0.,null_seeds=0,null_seconds=0.,keys=0,eye_ranges=[])
  for kind in [f'null{i}'for i in range(4)]+['eye0','eye1']:
   rr=[read(p)for p in sorted((base/id/kind).glob('chunk_*.json'))]
   if kind.startswith('null'):
    item=inp['nulls'][int(kind[4:])];assert item['independent']['label']=='NULL_CERTIFIED';ranges=item['ranges'];ct=item['ciphertext']
   else:ranges=[[0,2**31]]if kind=='eye0'else[[2**31,2**32]];ct=inp['eye']
   for lo,hi in ranges:
    part=[x for x in rr if lo<=x['begin']<hi]
    if not part:continue
    actual=part[-1]['end'];v=intervals(part,lo,actual)
    assert actual<=hi
    if kind.startswith('null'):assert actual==hi
    else:stats['eye_ranges'].append([lo,actual])
    for x in part:assert x['input_sha256']==digest(ct)and x['machine']==id and x['kind']==kind
    prefix='null'if kind.startswith('null')else'eye';stats[prefix+'_seeds']+=v['seeds'];stats[prefix+'_seconds']+=v['native_seconds'];stats['keys']+=sum(len(x['hits'])for x in part)
   rows+=rr
  assert stats['null_seeds']==4*q['W'];machines[id]=stats
  seal=read(base/id/'NULL_SEAL.json');assert seal['before_eye']and seal['input']['sha256']==sha(base/id/'INPUTS.json')
  for x in seal['chunks']:
   rel=Path(x['path']);assert sha(base/id/rel.parts[-2]/rel.name)==x['sha256']
 write(R/'RECOUNT_LONGJOB1082.json',dict(status='PASS',machines=machines,chunks=len(rows),keys=sum(x['keys']for x in machines.values()),exact_native_histograms=True,no_gap_or_overlap=True,base=str(base.relative_to(ROOT))))
def manifest():
 files=[]
 for base in [G,ROOT/'results/m69_queue_1082/generated']:
  if base.exists():files += [pin(p)for p in sorted(base.rglob('*'))if p.is_file()and p.name!='GENERATED_MANIFEST_FULL1082.json']
 full=G/'GENERATED_MANIFEST_FULL1082.json';write(full,dict(files=files,self_excluded=True))
 write(R/'GENERATED_MANIFEST1082.json',dict(status='SEALED',files=len(files),bytes=sum(x['bytes']for x in files),full_manifest=pin(full),dependencies='Python3.12 stdlib/numpy; frozen989dylib and1056native1021package; no install or download.',seeds='No new random plants: inherited989900040-051null windows, deterministic real prefixes and historical1021control seeds.',unused_new_seed_namespace='1082xxxxxx',reproduction='Read-only recount: python -B scripts/jq1082_verify.py census/menu/longjob/manifest. Never rerun completed Eye seeds or calls. Remaining menu resume uses jq1082_launch.py 1021; future M69 uses REQUEST_DRAFT_1082_READY.',protected1009_touched=False))
if __name__=='__main__':
 action=sys.argv[1]
 if action=='longjob':longjob(Path(sys.argv[2])if len(sys.argv)>2 else G/'m69_test')
 else:globals()[action]()
