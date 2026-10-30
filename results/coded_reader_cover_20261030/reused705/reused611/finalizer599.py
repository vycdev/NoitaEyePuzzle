"""Pre-pilot serialized full-row rehearsal of actual finalizer and report."""
from common599 import *
import copy
import study599 as T

def row(base,name,t,joint,corner=False,lowshape=False,double=False):
 r=copy.deepcopy(base);r.update(id=name,trial=611900000+t,language='en' if t%2==0 else 'fi',doubles=int(double),closure_status='AT_LEAST',triangle_failures=0)
 for f,n in T.SIX_FLOORS.items():r[f]=n+1
 if not joint:r['triangle_agreements']=24
 r['hits']={f:r[f]>=n for f,n in T.FLOORS.items()};r['six_hits']={f:r[f]>=n for f,n in T.SIX_FLOORS.items()};r['joint']=joint;r['six_joint']=joint
 counts=[4,11,17,34,17] if lowshape or corner else [12,12,24,24,34]
 if lowshape and not corner:counts=[4,7,17,34,17]
 lag=[0]*64
 for total,(a,b) in zip(counts,T.S.C.EDGES):
  for i in range(total):lag[a+i%(b-a)]+=1
 r['lag_counts']=lag;r['S2']=sum(lag[:32]);r['E8']=sum(lag[:8])/r['S2'];r['counts']=counts
 for s,(a,b) in zip(T.BINS,T.S.C.EDGES):r['occupancy_'+s]=sum(lag[a:b])/sum(r['opportunities'][a:b])
 r['group_corner']=T.corner(r);r['shape_distance']=T.shape(r);r['late_9_64']=sum(lag[8:])/sum(r['opportunities'][8:]);r['rise_ratio']=r['occupancy_5_8']/r['occupancy_1_4']
 assert r['group_corner']==bool(joint and corner);T.validate(r);return r

def main():
 clock('stage1_finalizer_before');base=T.score(T.rows(G/'physical'/'packets.jsonl')[0]);g=G/'finalizer';g.mkdir(exist_ok=True);receipts=[]
 for c in T.CELLS:
  for branch in ('DOUBLES_KILL','FLOOR_KILL','NULL_REACHES','CANDIDATE','PARTIAL_shape','PARTIAL_corner','FLOOR_TRADEOFF','NONE','NONE_nonsignificant_corner'):
   joint=0 if branch=='FLOOR_KILL' else 20 if branch=='FLOOR_TRADEOFF' else 40
   cs=12 if branch=='CANDIDATE' else 6 if branch=='PARTIAL_corner' else 1 if branch in ('PARTIAL_shape','FLOOR_TRADEOFF','NONE','NONE_nonsignificant_corner') else 0
   ks=2 if branch in ('PARTIAL_shape','FLOOR_TRADEOFF','NONE') else 0
   rs=[]
   for t in range(64):
    rs.extend([row(base,c,t,t<joint,t<cs,branch in ('PARTIAL_shape','FLOOR_TRADEOFF'),branch=='DOUBLES_KILL' and t==0),row(base,'K0',t,t<40,t<ks),row(base,c+'_NULL',t,t<40,False)])
   p=g/f'{c}_{branch}.json';p.write_text(json.dumps(rs,separators=(',',':')));reload=json.loads(p.read_text());z=T.aggregate(reload,64);v=T.finish(reload,z,[c]);expected=branch.split('_shape')[0].split('_corner')[0].replace('NONE_nonsignificant','NONE')
   assert v['verdict']==expected,(c,branch,v);report=T.table(z);assert c in report and '64' in report
   # Serialize summary/verdict/report and independently reload the bytes consumed by delivery.
   summary=dict(aggregate=z,verdict=v,table=report);p.with_suffix('.summary.json').write_text(json.dumps(summary,sort_keys=True));s=json.loads(p.with_suffix('.summary.json').read_text());assert s['table']==T.table(s['aggregate'])
   receipts.append(dict(cell=c,branch=branch,verdict=v['verdict'],weights=v['weights'],tests=v['cells'][c]['tests']))
 # Offset is report-only: a five-floor corner must remain a corner at max_offsets3.
 r=row(base,T.CELLS[0],0,True,True);r['max_offsets']=3;r['six_joint']=False;r['six_hits']['max_offsets']=False;T.validate(r);assert r['group_corner']
 assert T.exact_binary([True]*6+[False]*58,[False]*64)['one_sided_p']==1/64
 assert T.exact_flip([1]*16,[0]*16)['exact_two_sided_p']==2/65536
 assert T.exact_flip([1]*8+[-1]*8,[0]*16)['exact_two_sided_p']==1
 save('FULL_FINALIZER_FIXTURES.json',dict(status='PASS',serialized_fixtures=len(receipts),rows_each=192,receipts=receipts,offset_report_only_case=True,scope='Arithmetic full rows exercise validation, aggregate, exact paired tests, classification, weights and delivery table. Physical encoders/detectors/null routes are a separate construction-backed control.'))
 save('CONTROLS.json',dict(status='PASS',scientific_mismatches=0,fix_and_rerun_count=0,formatting_repairs=1,receipts=['ENCODER_CONTROLS.json','ISOMORPH_CONTROLS.json','PHYSICAL_CONTROLS.json','FULL_FINALIZER_FIXTURES.json']))
 clock('stage1_checkpoint')
if __name__=='__main__':main()
