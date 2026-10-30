"""Delivery regression of the complete frozen consumer on explicit boundary rows."""
from common704 import *
from counters704 import events
from controls704 import plant_row
import summary704 as C
from audit_summary704 import rebuild,independent_metrics,equal

def run():
 clock('full_consumer_boundary_before');trials=balanced(704030000,256);rs=[]
 for i,t in enumerate(trials):
  for a in ARMS:
   r=plant_row(t,a,a=='EDGE_SUM' and i<40)
   if a=='EDGE_SUM' and i<39:
    base=plant_row(t,a,False)
    for f in ('R','J','M','component_histogram'):r[f]=base[f]
    r.update(events(r))
   rs.append(r)
   if i<64:rs.append(plant_row(t,a+'_NULL',False))
 base=G/'C40_E1_full_consumer';base.mkdir(exist_ok=False);jsonlines(base/'rows.jsonl',rs);z=C.run(rs,base,False);rebuild(rows(base/'rows.jsonl'),base,False);m=C.metrics(rs)
 assert z['all']['EDGE_SUM']['events']['corner']['count']==40 and z['all']['EDGE_SUM']['events']['E']['count']==1
 assert [m['all/EDGE_SUM/corner_'+f+'_q975'] for f in TARGET]==[361,110,251]
 # All graph threshold tuples obey M=R-J.
 template=plant_row(trials[0],'EDGE_SUM',True)
 for coords,expected in (((363,111,252),True),((362,111,251),False),((363,110,253),False),((362,110,252),False)):
  r=dict(template,**dict(zip(('R','J','M'),coords)));assert r['M']==r['R']-r['J'];assert events(r)['Q']==expected
 # A coherent36-pair event table yields exact occupancy ties and neighbouring failures.
 for early,late,expected in ((6,8,True),(7,8,False),(6,7,False)):
  flags=[[False]*64 for _ in range(36)]
  for i in range(early):flags[i][0]=True
  for i in range(6,6+late):flags[i][4]=True
  for i in range(45-early-late):flags[i][8]=True
  lc=[sum(v[k] for v in flags) for k in range(64)];r=dict(template,lag_counts=lc,S2=sum(lc[:32]),occupancy=[sum(lc[a:b])/(36*(b-a)) for a,b in BINS]);assert r['S2']==45;assert events(r)['corner']==expected
 caps=[dict(r,status='CAP') if r['id']=='EDGE_SUM_NULL' else dict(r) for r in rs];capbase=G/'allcap_full_consumer';capbase.mkdir(exist_ok=False);jsonlines(capbase/'rows.jsonl',caps);cz=C.run(caps,capbase,False);rebuild(rows(capbase/'rows.jsonl'),capbase,False)
 assert cz['all']['EDGE_SUM_NULL']['allocated']==64 and cz['all']['EDGE_SUM_NULL']['events']['E']['completion_rate_bounds']==[0,1]
 equal(C.metrics(caps),independent_metrics(caps));assert C.metrics(caps)['all/EDGE_SUM_NULL/E'] is None
 save('FULL_CONSUMER_BOUNDARIES.json',dict(status='PASS',phase='delivery regression on the unchanged frozen consumer; direct nearest-rank boundaries and n256 effect sensitivity already passed before pilot',allocation=dict(originals=768,nulls=192,blocks=256),C40_E1=dict(corners=40,E=1,nearest_rank_q975=[361,110,251],target=[363,111,252],favourable=False),Q_tuples='All tested tuples satisfy M=R-J; exact target tie passes, each threshold-neighbour fails',occupancy_ties=dict(S2=45,early6_late8=True,early7_late8=False,early6_late7=False),all_capped_null=dict(allocated=64,E_bounds=[0,1],point_rate=None),independent_JSON_and_Markdown_rebuild=True,scientific_settings_changed=False))
 clock('full_consumer_boundary_checkpoint')
if __name__=='__main__':run()
