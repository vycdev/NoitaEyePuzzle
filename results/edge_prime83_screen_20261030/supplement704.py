"""Additional explicit expected-output controls before natural sampling."""
from common704 import *
from counters704 import *
from independent704 import *
from summary704 import summarize,metrics,markdown,nq
from audit_summary704 import equal

def run():
 clock('supplementary_controls_before')
 main=balanced(704200000,256);pilot=balanced(704100000,16)
 save('ALLOCATIONS.json',dict(main=main,main_null=main[:64],main_slow=main[:16],main_seed_replay=main[:8],pilot=pilot,pilot_null=pilot,pilot_seed_replay=pilot[:8],main_book_index_counts=dict(collections.Counter(t%9 for t in main)),null_book_index_counts=dict(collections.Counter(t%9 for t in main[:64])),ordering='Whole source blocks in balanced EN/FI pairs; within block SUM,SUM_NULL,FOLD,FOLD_NULL,K0,K0_NULL when null allocated. No selected replacement.'))
 S=[[0,1]*15];H=[dict(i=0,j=0,start=24,end=28,other_start=24,other_end=28,length=4)]
 z=flatness(S,H);assert [z[x] for x in ('flatness','b','bc')]==[1215,243,81]
 equal({k:z[k] for k in ('flatness','b','bc')},independent_flats(S,H))
 f={0:1,1:0,2:2};g={0:0,1:2,2:1};h={x:g[f[x]] for x in range(3)};S=[[0,1,2],[f[x] for x in range(3)],[g[x] for x in range(3)]]
 H=[dict(i=i,j=j,start=0,end=3,other_start=0,other_end=3,offset=0,length=3,arrows=sorted(m.items())) for i,j,m in ((0,1,f),(0,2,g),(1,2,h))]
 z=structure(S,H);assert (z['passages'],z['extras'],z['closures'],z['noncommuting'],z['triangle_agreements'],z['triangle_conflicts'])==(3,3,1,9,3,0),z
 for k,v in independent_structure(S,H).items():assert z[k]==v
 assert graph(S,H)['R']==9 and graph(S,H)['J']==3 and graph(S,H)['M']==6
 bad=[dict(x) for x in H];bad[-1]['arrows']=[(x,x) for x in range(3)];bz=structure(S,bad);assert bz['triangle_conflicts']==18 and bz['triangle_agreements']==0,bz
 assert structure(S,H,node_cap=0)['closure_status']=='UNKNOWN'
 low=[[0,1,2]+list(range(3,30)),[0,1,4]+[(x+40)%83 for x in range(3,30)]];low[1][7]=low[0][7];assert returns(low)['H']=='INF';assert independent_returns(low)['first_counts'][4]==1
 rs=rows(G/'sensitivity/rows.jsonl');assert metrics(rs)==metrics(rs[::-1]);assert summarize(rs)==summarize(rs[::-1]);assert markdown(summarize(rs))==markdown(summarize(rs[::-1]))
 # A saved-row cap can hide an event either way; allocation stays64.
 base=[dict(r) for r in rs];null=[r for r in base if r['id']=='EDGE_SUM_NULL']
 for i,r in enumerate(null):
  if i<10:r['E']=True;r['Q']=True;r['corner']=True;r['joint']=True
  if 10<=i<15:r['status']='CAP'
 q=summarize(base)['all']['EDGE_SUM_NULL']['events']['E'];assert q['completion_rate_bounds']==[10/64,15/64] and q['allocated']==64
 # Actual faulty grouping implementation drops role labels and pairs next source block.
 from controls704 import plant_row
 paired_rows=[plant_row(t,role,bool(i%2)) for i,t in enumerate(balanced(704020000,256)) for role in ('EDGE_SUM','K0')]
 expected=metrics(paired_rows)['all/EDGE_SUM-minus-K0/R_paired_median'];assert expected==0
 def faulty_pair_order(rows_):
  a=[r for r in rows_ if r['id']=='EDGE_SUM'];b=[r for r in rows_ if r['id']=='K0'];return nq([x['R']-y['R'] for x,y in zip(a,b[1:]+b[:1])],.5)
 assert faulty_pair_order(paired_rows)==-4!=expected
 save('SUPPLEMENTARY_CONTROLS.json',dict(status='PASS',rational_flatness=[1215,243,81],exact_triangle_fixture=dict(passages=3,extras=3,closures=1,noncommuting=9,triangle_agreements=3,conflicts=0,R=9,J=3,M=6),inconsistent_triangle_conflicts=18,explicit_closure_cap='UNKNOWN',infinity_hazard='INF',reverse_storage_rebuild=True,partial_cap_bounds=[10/64,15/64],allocated=64,scope='Explicit separate expected values, not input edits standing in for faulty logic. Wrong pair/order function actually executes; role routing also tested on whole natural pilot packets.'))
 # Positive discovery plus threshold-tie oracles in both own JS implementations.
 script=r"""const fs=require('fs'),P=require('./physical704.cjs'),A=require('./audit704.cjs');let z=[];for(const count of [6,7]){const x=Array.from({length:21},(_,i)=>(i+4)%21).concat([0,1,2]),y=x.map(a=>a<3||(count===7&&a===3)?a:a+30),S=[x,y],fast=P.discover(S),slow=A.literal(S);if(!P.same(fast,slow)||fast.length!==(count===6?1:0))throw Error('discovery tie');if(count===6&&(fast[0].strength!==3||fast[0].literal_equalities!==6))throw Error('tie values');z.push({equalities:count,passages:fast.length});}const S=[Array.from({length:30},(_,i)=>i%6),Array.from({length:30},(_,i)=>6+i%6)];if(P.discover(S).length!==13||!P.same(P.discover(S),A.literal(S)))throw Error('positive discovery');fs.writeFileSync(process.argv[1],JSON.stringify({status:'PASS',ties:z,positive_passages:13})+'\n');"""
 subprocess.run(['node','--single-threaded','--v8-pool-size=1','-e',script,str(D/'DISCOVERY_FIXTURES.json')],cwd=D,check=True,env=env())
 clock('supplementary_controls_checkpoint')
if __name__=='__main__':run()
