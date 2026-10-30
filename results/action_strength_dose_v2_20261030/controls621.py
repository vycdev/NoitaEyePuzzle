from study621 import *
from second599 import verify,codec
import copy,collections

def row(base,c,t,joint=False,corner=False,double=False,S2=66):
 r=copy.deepcopy(base);r.update(id=c,trial=t,language='en' if t%2==0 else 'fi',book='fixture',stage='fixture',control=c.endswith('_NULL'),doubles=int(double))
 for f,v in T.FLOORS.items():r[f]=v if joint else 0
 r['closure_status']='AT_LEAST' if joint else 'EXACT';r['triangle_failures']=0;r['hits']={f:joint for f in T.FLOORS};r['joint']=joint;r['six_joint']=joint and r['max_offsets']>=4
 # Enough late occupancy for a corner, while total S2 stays exactly66.
 r['lag_counts']=[0]*64
 for i in range(4,8):r['lag_counts'][i]=2 if corner else 0
 left=S2-sum(r['lag_counts'])
 for j in range(left):r['lag_counts'][8+j%24]+=1
 r['S2']=S2;r['E8']=sum(r['lag_counts'][:8])/S2
 for b,(a,z) in zip(T.BINS,T.S.C.EDGES):r['occupancy_'+b]=sum(r['lag_counts'][a:z])/sum(r['opportunities'][a:z])
 r['group_corner']=T.corner(r);r['shape_distance']=T.shape(r);r['rise_ratio']=None
 T.validate(r);return r

def finalizer(base):
 out=[];g=G/'finalizer';g.mkdir(exist_ok=True)
 for c in CELLS:
  for branch in ['FAILED_CONTROL','UNPOWERED','SELECTION_ONLY','NO_ELIGIBLE_CELL','NULL_REACHES','CANDIDATE','PARTIAL','FLOORS_KEPT_NO_ONSET','NONE','ZERO_TIE']:
   rs=[];n=256
   for t in range(n):
    oc=t<40 if branch=='CANDIDATE' else t<12 if branch=='PARTIAL' else t<2 if branch=='NULL_REACHES' else False
    nc=t<2 if branch=='NULL_REACHES' else False
    j=t<160 if branch!='NONE' else t<8
    rs.extend([row(base,c,t,j,oc),row(base,'K0',t,t<160,False),row(base,c+'_NULL',t,t<160,nc)])
   p=g/(c+'_'+branch+'.json');p.write_text(json.dumps(rs,sort_keys=True));rs=json.loads(p.read_text());z=T.aggregate(rs,n)
   v=finish(rs,z,c,branch if branch in ('FAILED_CONTROL','UNPOWERED','SELECTION_ONLY','NO_ELIGIBLE_CELL') else None)
   expected='FLOORS_KEPT_NO_ONSET' if branch=='ZERO_TIE' else branch
   assert v['verdict']==expected,(c,branch,v)
   md=table(z);assert table(json.loads(json.dumps(z,sort_keys=True)))==md;assert table(dict(reversed(list(z.items()))))==md
   p.with_suffix('.summary.json').write_text(json.dumps(dict(summary=z,verdict=v,table=md),sort_keys=True))
   out.append(dict(cell=c,branch=branch,verdict=v['verdict']))
 save('FINALIZER_FIXTURES.json',dict(status='PASS',fixtures=out,rows_from_frozen_list=ORDER,zero_tie_not_null_reaches=True,summary_then_placement=True))

def main():
 clock('stage1_controls_before');node('controls621.cjs',timeout=clock('stage1_mechanical'))
 specs=json.loads((G/'codec_specs.json').read_text());chars=0
 for p in specs:chars+=verify(p)
 # Wrong queue and update-before-emission are rejected against the independently
 # implemented inverse-location codec, using fixed explicit mutation carriers.
 k=specs[1]['key'];seq=specs[1]['pt'][0];good=codec(k,seq)['out']
 def wrong_queue():
  # Same action FIFO, but read bank incorrectly ignores its sum.
  pos=k['deck'][:];q=[-1]*k['d'];out=[]
  for a in seq:
   out.append(pos[2*a]);old=q.pop(0);u=k['S'] if old<0 else k['actions'][old];pos=[pos[p] for p in u];q.append(a)
  return out
 assert wrong_queue()!=good
 k0=specs[0]['key'];good0=codec(k0,seq)['out'];D0=k0['deck'][:];wrong=[]
 for a in seq:
  D0=[D0[p] for p in k0['actions'][a]];wrong.append(D0[2*a])
 assert wrong!=good0
 mech=json.loads((D/'MECHANICAL_CONTROLS.json').read_text());mech['mutations']+=['unshifted queue rejected by independent codec','update before emission rejected by independent codec'];mech.update(status='PASS',independent_roundtrip_characters=chars);save('MECHANICAL_CONTROLS.json',mech)
 # Full-size original+own-null packets for every declared dose and reader family.
 qs,ss,elapsed=generate('physical',2,632000000,CELLS)
 by={(p['id'],p['trial']):p for p in qs};physicalchars=0
 for p in qs:
  if p['control']:T.S.null_verify(p,by[p['parent_id'],p['trial']])
  else:physicalchars+=verify(p)
 assert all(r['doubles']==0 for r in ss)
 finalizer(ss[0])
 save('CONTROLS.json',dict(status='PASS',logic_numerical_repairs=0,formatting_repairs=0,physical_packets=len(qs),full_group_every_cell=True,independent_roundtrip_characters=physicalchars,detectors='both on every original and protected-block null',mutations=mech['mutations'],finalizer_fixtures=31*10,expected_written_before='THEORY.md'))
 freeze('FREEZE.json');clock('stage1_complete')
if __name__=='__main__':main()
