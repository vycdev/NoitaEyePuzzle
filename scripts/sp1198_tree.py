"""Timed, sealed native sibling tree calls and conservative census summaries."""
from sp1198_common import *
def prefix_crib(ct,p,group=(0,3)):
 return [list(p)+[-1]*(len(row)-len(p)) if group[0]<=b<group[1] else [-1]*len(row) for b,row in enumerate(ct)]
def treecall(spec,cap,tag):
 ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';assert not op.exists(),tag
 write(ip,spec|dict(seconds=max(.05,cap-1.5)));mon=child('scripts/sp1198_sdriver.py',[ip,op],cap,tag)
 seal=dict(input=pin(ip),output=pin(op) if op.exists() else None,events=pin(str(op)+'.events.jsonl') if Path(str(op)+'.events.jsonl').exists() else None,monitor=mon,sealed_before_grading=True)
 write(G/f'seals/{tag}.json',seal)
 with (R/'TREE_SEALS1198.jsonl').open('a') as f:f.write(json.dumps(dict(tag=tag,seal=pin(G/f'seals/{tag}.json'),input=seal['input'],output=seal['output'],events=seal['events']))+'\n')
 o=read(op) if op.exists() and mon['reason']=='EXIT' else dict(status='EXTERNAL_CAP',levels=[],nogoods=[],frontier=[],survivors=[])
 return o|dict(seal=pin(G/f'seals/{tag}.json'),monitor=mon,output=seal['output'],events=seal['events'])
def profile(o,true=None):
 rr=[]
 if o['events']:
  rr=[json.loads(l) for l in (ROOT/o['events']['path']).read_text().splitlines()]
 levels=[];ancestor_open=1
 for row in o['levels']:
  if not row['nodes']:continue
  d=row['depth'];xs=[x for x in rr if x['depth']==d];timings=[x['seconds'] for x in xs];resolved_work=d<=o['completed_depth'];unrun=max(0,ancestor_open*27-row['nodes']);pruned=row['fixed_point']+row['nogood']+row['bounded_search']
  levels.append(row|dict(expanded=ancestor_open*27,unrun=unrun,work_complete=resolved_work,RESOLVED=resolved_work and not row['open'],median_seconds=statistics.median(timings) if timings else None,p95_seconds=sorted(timings)[min(len(timings)-1,int(.95*len(timings)))] if timings else None,nodes_per_second=row['nodes']/max(row['seconds'],1e-9),true_not_pruned=None if true is None else not any(x['prefix']==true[:d] and x['reason']!='open' for x in xs),true_examined=None if true is None else any(x['prefix']==true[:d] for x in xs)))
  ancestor_open=row['open']
 return dict(status=o['status'],root_conflict=o.get('root_conflict',False),completed_depth=o.get('completed_depth'),levels=levels,nogoods=len(o['nogoods']),ng_hits=o.get('ng_hits',0),ng_checks=o.get('ng_checks',0),ng_reuse_rate=o.get('ng_hits',0)/max(1,sum(x['nodes'] for x in o['levels'])),bounded_nodes=o.get('bounded_nodes'),naming_steps=o.get('naming_steps'),letter_steps=o.get('letter_steps'),beam=o.get('beam'),seconds=o['monitor']['seconds'],seal=o['seal'],output=o['output'])
