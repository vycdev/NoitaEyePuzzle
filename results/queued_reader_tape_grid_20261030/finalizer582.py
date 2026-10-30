"""Serialized group-row rehearsal through aggregation, tests, verdict, weights."""
from common582 import *
import copy,sys
import study582 as T
def row(base,name,t,joint,corner=False,lowshape=False,double=False):
    r=copy.deepcopy(base);r.update(id=name,trial=582900000+t,language='en' if t%2==0 else 'fi',doubles=int(double),closure_status='AT_LEAST',triangle_failures=0)
    for f,n in T.FLOORS.items():r[f]=n+1
    if not joint:r['triangle_agreements']=24
    r['hits']={f:r[f]>=n for f,n in T.FLOORS.items()};r['joint']=joint
    counts=[4,11,17,34,17] if lowshape or corner else [12,12,24,24,34]
    if lowshape and not corner:counts=[4,7,17,34,17]
    lag=[0]*64
    for total,(a,b) in zip(counts,T.S.C.EDGES):
        for i in range(total):lag[a+i%(b-a)]+=1
    r['lag_counts']=lag;r['S2']=sum(lag[:32]);r['E8']=sum(lag[:8])/r['S2'];r['counts']=counts
    for s,(a,b) in zip(T.BINS,T.S.C.EDGES):r['occupancy_'+s]=sum(lag[a:b])/sum(r['opportunities'][a:b])
    r['group_corner']=T.S.corner(r);r['shape_distance']=T.shape(r);r['late_9_64']=sum(lag[8:])/sum(r['opportunities'][8:]);r['rise_ratio']=r['occupancy_5_8']/r['occupancy_1_4']
    assert r['group_corner']==bool(joint and corner)
    T.S.validate(r);return r
def main():
    clock('stage2_full_finalizer_before');qs=T.rows(G/'physical'/'packets.jsonl');base=T.score(qs[0]);receipts=[];g=G/'full_finalizer';g.mkdir(exist_ok=True)
    for c in T.CELLS:
        for branch in ('DOUBLES_KILL','FLOOR_KILL','NULL_REACHES','CANDIDATE','PARTIAL_shape','PARTIAL_corner','NONE'):
            j=0 if branch=='FLOOR_KILL' else 20 if branch=='NONE' else 40
            cs=12 if branch=='CANDIDATE' else 1 if branch.startswith('PARTIAL') or branch=='NONE' else 0
            ks=2 if branch in ('PARTIAL_shape','NONE') else 0;rs=[]
            for t in range(64):
                rs.extend([row(base,c,t,t<j,t<cs,branch=='PARTIAL_shape',branch=='DOUBLES_KILL' and t==0),row(base,'K0',t,t<40,t<ks),row(base,c+'_NULL',t,t<40,False)])
            p=g/f'{c}_{branch}.json';p.write_text(json.dumps(rs,separators=(',',':')));reload=json.loads(p.read_text())
            z=T.aggregate(reload,64);v=T.finish(reload,z,[c]);expected=branch.split('_shape')[0].split('_corner')[0];assert v['verdict']==expected,(c,branch,v)
            # Re-render exactly the real summary table from serialized aggregates.
            txt=T.table(z);assert c in txt and '64' in txt
            receipts.append(dict(cell=c,case=branch,verdict=v['verdict'],weights=v['weights'],paired_tests=v['cells'][c]['tests']))
    assert T.finish(reload,z,[c],True)['verdict']=='NONE_REAL_TAPE'
    save('FULL_FINALIZER_FIXTURES.json',dict(status='PASS',serialized_group_row_fixtures=len(receipts),rows_per_fixture=192,receipts=receipts,none_real_tape_branch=True,scope='Arithmetic group rows derived from a physical schema; not physical messages or power evidence. Every row passes the real internal validations; independent construction-backed carrier/null controls are separate.'))
    clock('stage2_full_finalizer_checkpoint');seal('FREEZE.json')
if __name__=='__main__':main()
