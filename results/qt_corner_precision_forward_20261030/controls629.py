import json,pathlib
from measure629 import returns,graph,predicates,score
from counters_reference629 import returns as oldreturns,structure as oldgraph
from slow_reference629 import recount
from inverse_reference629 import codec
from stat629 import consume
D=pathlib.Path(__file__).resolve().parent
read=lambda p:[json.loads(x) for x in open(p) if x.strip()]
p=json.loads((D/'generated/physical_controls.json').read_text()); plant=p.pop('plant')
assert p['status']=='PASS' and p['archive_packets']==32
arc=read('/Users/vycdev/code/NoitaEyePuzzle-lane7/results/qt_locked_cells_independent_replication_20261030/generated/archive_packets.jsonl')
n=0
for q in arc:
 if q['id'] not in ('K0','QT_TC6_3'):continue
 r=returns(q['S']);g=graph(q['S'],q['H']);assert r==oldreturns(q['S']);old=oldgraph(q['S'],q['H'])
 for k,v in g.items():assert old[k]==v,(q['trial'],k,v,old[k])
 for a,b in zip(q['pt'],q['S']):assert codec(q['key'],a)[0]==b and codec(q['key'],b,True)[0]==a
 n+=1
# Recurrent return and right-censoring; actual wrong reducers must disagree.
x=[0]+list(range(1,70));y=[0]+list(range(100,169))
for lag in (4,5,8,64):y[1+lag]=x[1+lag]
r=returns([x,y]);assert r['S2']==3 and sum(r['first_counts'][:32])==1 and [r['lag_counts'][i-1] for i in (4,5,8,64)]==[1]*4
assert sum(r['first_counts'][:32])!=r['S2']
def faulty(a,b,kind):
 d=0
 while d<min(len(a),len(b)) and a[d]==b[d]: d+=1
 hits=[0]*64;found=False
 for lag in range(1,min(65,min(len(a),len(b))-d)):
  if a[d+lag]==b[d+lag] and (kind!='first' or not found):
   hits[lag if kind=='off_by_one' and lag<64 else lag-1]+=1;found=True
 return hits
assert faulty(x,y,'off_by_one')!=r['lag_counts'] and faulty(x,y,'first')!=r['lag_counts']
z=returns([[0,1,2,3],[0,9,8,7]]);assert z['S2']==0 and z['E8'] is None and z['opportunities'][:3]==[1,1,0]
# Test every exact cutoff and unknown/contradiction directly.
base={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25,'triangle_failures':0,'S2':45,'lag_counts':[0]*64,'opportunities':[0]*64}
base['lag_counts'][4]=8;base['opportunities'][0]=144;base['opportunities'][4]=144
assert predicates(base,0)[2]
for k in ('passages','extras','closures','noncommuting','triangle_agreements'):
 q=dict(base);q[k]-=1;assert not predicates(q,0)[1]
q=dict(base,closures=None);assert not predicates(q,0)[1]
q=dict(base,triangle_failures=1);assert not predicates(q,0)[1]
q=dict(base,S2=96);assert not predicates(q,0)[2]
q=dict(base,opportunities=[0]*64);assert not predicates(q,0)[2]
assert not predicates(base,1)[2]
rows=[score(q) for q in plant]; assert rows[0]['S2']!=rows[1]['S2'] or rows[0]['lag_counts']!=rows[1]['lag_counts']
for q,r in zip(plant,rows):
 slow=recount(q['S'],q['H'])
 for k,v in slow.items():assert r[k]==v,(k,r[k],v)
 # traverse the real verdict consumer from observed C
 consume([int(not r['C']),0,0,int(r['C'])])
p.update(status='PASS',archive_recount=n,lag_boundaries='PASS',structure_predicate_boundaries='PASS',first_return_fault='detected',lag_off_by_one_fault='detected',packet_plant={'S2':[x['S2'] for x in rows],'early_hits':[sum(x['lag_counts'][:8]) for x in rows],'C':[x['C'] for x in rows],'spans':[x['passages'] for x in rows],'pipeline':'canonical discovery, independent raw counts, graph, C, JSON/Markdown consumer'})
(D/'CONTROLS.json').write_text(json.dumps(p,indent=2)+'\n');print(json.dumps(p,indent=2))
