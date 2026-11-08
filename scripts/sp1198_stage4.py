"""One frozen packet import and a no-beam census with matched parent controls."""
from sp1198_tree import *
def summary(c):
 totals={};per=[]
 for part in c['parts']:
  o=read(ROOT/part['output']['path']);p=profile(o|dict(events=part['events'],output=part['output'],seal=part['seal'],monitor=part['monitor']))
  for l in p['levels']:
   d=l['depth'];q=totals.setdefault(d,dict(depth=d,nodes=0,fixed_point=0,nogood=0,bounded_search=0,open=0,seconds=0.,complete=False));
   # Counts come from committed node events: a cap inside minimisation may leave
   # a diagnostic native counter for an unfinished node, which is not committed.
   events=[json.loads(t) for t in (ROOT/part['events']['path']).read_text().splitlines()];events=[e for e in events if e['depth']==d]
   for e in events:q['nodes']+=1;q[e['reason']]+=1;q['seconds']+=e['seconds']
   q['complete'] |= o['completed_depth']>=d
 prior=1
 for d,q in sorted(totals.items()):
  q['expanded']=27*prior;q['unrun']=max(0,q['expanded']-q['nodes']);q['RESOLVED']=q['complete'] and q['unrun']==0 and q['open']==0;q['legal_prefix_bounds']=[0,q['open']+q['unrun']];prior=q['open'];per.append(q)
 return dict(tag=c['tag'],seconds=c['seconds'],levels=per,parts=len(c['parts']))

def save_census(cases,group):
 ss=[summary(c) for c in cases];excluded=any(l['RESOLVED'] and l['open']==0 for l in ss[0]['levels']);nullkeep=all(any(l['open'] for l in c['levels']) and not any(l['RESOLVED'] and not l['open'] for l in c['levels']) for c in ss[1:]);out=dict(group=group,cases=ss,beam=False,label='LP_OPENING_EXCLUDED1198' if excluded and nullkeep else 'INDETERMINATE',readable=False,scope='Only the frozen binary LP host and framing. Open means not proved dead, not a SAT witness. A work-complete level with open nodes is not RESOLVED.',null_open_prefixes_have_SAT_witness=False)
 write(R/f'CENSUS_{group}_1198.json',out);return out

def census(group,depth,cap_each,tag):
 path=G/f'outputs/census_{group}_state.json';cases=read(path)['cases'];order=read(G/'inputs/branch_order.json')
 for i,c in enumerate(cases):
  clock('census_case_before',group=group,tag=c['tag'],depth=depth,cap=cap_each)
  spec=dict(model=host('LP'),ct=c['ct'],depth=depth,B=0,mode=0,F_MAX=0,group=[0,3] if group=='E1' else [6,9],**order)
  if c['parts']:
   prev=read(ROOT/c['parts'][-1]['output']['path']);spec.update(start_depth=prev['completed_depth'],frontier=prev['frontier'],cursor=prev['cursor'],pending=prev['pending'],nogoods=prev['nogoods'])
   if prev['completed_depth']>=depth:continue
  o=treecall(spec,cap_each,f'{tag}_{group}_{c["tag"]}_d{depth}');assert o['output'] is not None and o['monitor']['reason']=='EXIT','Census continuation needs its sealed native checkpoint'
  c['parts'].append({k:o[k] for k in ('output','events','seal','monitor')});c['seconds']+=o['monitor']['seconds'];write(path,dict(cases=cases));save_census(cases,group)
 checkpoint(f'census {group} depth{depth} equal{cap_each}s per packet continuation checkpoint');return save_census(cases,group)

def parents(ip,op):
 from sp1198_null import parent_null
 x=read(ip);nn=[]
 for i in range(4):
  a=parent_null(x['parent'],1198300000+i);b=parent_null(x['parent'],1198300000+i);assert a==b and a['status']=='PASS';nn.append(a)
 write(op,dict(nulls=nn,seed_replayed=True))

def main():
 clock('stage4_start');gate=read(R/'OWNER_GATE1198.json');assert gate['status']!='PENDING';route='GATED_TREE' if gate['status']=='PASS' else 'PREFIX_CENSUS'
 op=G/'outputs/read_prepare_stage4.json';assert child('scripts/sp1198_readability.py',['prepare',op],90,'prepare_stage4')['reason']=='EXIT'
 write(R/'FREEZE1198.json',dict(before_Eye_bytes=True,route=route,gate=pin(R/'OWNER_GATE1198.json'),pilot=pin(R/'PILOT1198.json'),census=dict(engine='S',B=0,F_MAX=0,beam=False,mode=0,order=pin(G/'inputs/branch_order.json'),initial_depth=3,initial_cap_each=300,continuation='Serialize committed child cursor, prior frontier, open child frontier and all learned nogoods. Resume after last emitted node. Extend one depth at a time, round-robin equal per-packet time quotas. No language ranking truncation.',RESOLVED='No open nodes and no unrun nodes; capped/open nodes never count as refutations.',exclusion='Every Eye prefix dead at resolved depth while each of four nulls keeps an open prefix; scope only binary LP host and framing.'),packet_sha256_metadata_only=SHA,readonly_input='generated/m101_1175/inputs/eye_once.json',readability=read(op),known='All-nine published framing/openings/copy geometry were already used. No new held-out-message claim.',unexamined='Whether exact propagation with shared conflicts can refute a complete opening layer beyond the old depth2 census.',code=[pin(ROOT/('scripts/'+n)) for n in ('sp1198_solver.cpp','sp1198_base.hpp','sp1198_chunk_methods.inc','sp1198_sdriver.py','sp1198_driver.py','sp1198_common.py','sp1198_tree.py','sp1198_null.py','sp1198_readability.py','sp1198_anchors.py','sp1198_stage4.py','sp1198_stage5.py')],binary=pin(G/'sp1198_solver')))
 checkpoint('FREEZE1198 committed before one pinned Eye import deeper no-beam legality census')
 raw=(ROOT/'generated/m101_1175/inputs/eye_once.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA;ct=json.loads(raw)['ciphertext'];assert list(map(len,ct))==L;write(G/'inputs/eye1198.json',dict(ct=ct));ip=G/'inputs/parent_build.json';op=G/'outputs/parent_build.json';write(ip,dict(parent=ct));assert child('scripts/sp1198_stage4.py',['parents',ip,op],240,'parents')['reason']=='EXIT';nn=read(op)
 cases=[dict(tag='Eye',ct=ct,seconds=0,parts=[])]+[dict(tag=f'null{i}',ct=n['ciphertext'],seconds=0,parts=[]) for i,n in enumerate(nn['nulls'])]
 for group in ('E1','E4'):write(G/f'outputs/census_{group}_state.json',dict(cases=cases))
 write(R/'EYE_IMPORT1198.json',dict(after_pushed_freeze=True,source_sha256=SHA,packet=pin(G/'inputs/eye1198.json'),nulls=pin(op),certificates=[n['certificate'] for n in nn['nulls']]))
 if route=='GATED_TREE':
  from sp1198_stage3 import ranked
  from sp1198_stage2 import certify
  settings=read(R/'TREE_FREEZE1198.json')['settings'];rows=[]
  for c in cases:
   tick=time.monotonic();o=treecall(dict(model=host('LP'),ct=c['ct'],**{k:v for k,v in settings.items() if k!='per_case_budget'}),.8*settings['per_case_budget'],'eye_tree_'+c['tag']);certs=certify(c['ct'],o,settings['per_case_budget']-(time.monotonic()-tick),'eye_tree_'+c['tag']);rows.append(dict(tag=c['tag'],tree=profile(o),ranked=ranked(c['ct'],certs,'eye_tree_'+c['tag'])))
  write(R/'EYE_TREE1198.json',dict(rows=rows));checkpoint('stage4 one frozen gated Eye tree and four equal-budget nulls')
 else:census('E1',3,300,'stage4')
 clock('stage4_complete')
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='parents':parents(sys.argv[2],sys.argv[3])
 else:main()
