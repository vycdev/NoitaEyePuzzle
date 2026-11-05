"""Frozen all-root shape20 controls; no Eye census or fitted puzzle decoder."""
from oc1068_common import *
from oc1068_census import Census
definitions(ROOT/'scripts/ac1066_readout.py',{'forced'},globals())
def main():
 clock('stage1_calibration_before');cases=read(R/'PLANTS1068.json')['cases'];pools=read(G/'calibration_source_pool.json')
 truths=[];wrong=[];faults=[];anatomy=[]
 with Census(27) as b:
  for case in cases:
   i=case['case'];p=read(case['packet']['path']);ans=read(case['answer']['path']);root=27*ans['w'][0]+ans['w'][1]
   s=b.call(f'cal_truth_{i}',p,'calibration_truth',i);z=forced(p,root)
   assert z['legal'] and all(row==t[:len(row)] for row,t in zip(z['text'],ans['text']))
   truths.append(dict(case=i,genre=case['genre'],root=root,kept=root in s['survivor_ids'],survivor_ids=s['survivor_ids'],bound_names=sum(v>=0 for v in z['q']),cursors=z['cursors'],forced_outside=z['forced_outside_counts'],all_forced_correct=True,wall_seconds=s['wall_seconds']))
   for j,d in enumerate(pools[i]['wrong']):
    packet=dict(p,cr=d['cr']);s=b.call(f'cal_wrong_{i}_{j}',packet,'calibration_decoy',j)
    wrong.append(dict(case=i,genre=case['genre'],decoy=j,prefix=d['prefix'],survivor_ids=s['survivor_ids'],seconds=s['seconds'],wall_seconds=s['wall_seconds']))
    for r in s['survivor_ids']:
     z=forced(packet,r);assert z['legal'];stops=[]
     for body,t in enumerate(z['cursors']):
      if t<len(p['ct'][body]):
       glyph=p['ct'][body][t];assert z['q'][glyph]<0;stops.append(dict(body=body,position=t,unbound_glyph=glyph))
     anatomy.append(dict(case=i,genre=case['genre'],decoy=j,root=r,bound_names=sum(v>=0 for v in z['q']),cursors=z['cursors'],outside_counts=z['forced_outside_counts'],stops=stops,complete=not stops))
   clock('stage1_plant_calibrated',case=i,truth_kept=truths[-1]['kept'],wrong_dead=sum(not v['survivor_ids'] for v in wrong if v['case']==i))
  p=read(cases[0]['packet']['path']);ans=read(cases[0]['answer']['path']);w=ans['w'];q=ans['q'];text=ans['text'];chart,H,moves=keyspace(83,27,*w[:2])
  base=dict(n=83,a=27,ct=p['ct'],cr=[r[:n] for r,n in zip(text,SHAPE)],q=q,domains=[[w[0]],[w[1]],[0],[0]],cap=60)
  cards=[H[j] for j in q];badct=[]
  for row in text:
   cc=[]
   for letter in row:cc.append(cards.index(H[chart[letter]]));cards=[moves[letter][v] for v in cards]
   badct.append(cc)
  bad=copy.deepcopy(base);bad['ct']=badct
  s=b.call('fault_wrong_reset',bad,'fault');faults.append(dict(fault='wrong_reset',caught=not s['survivor_ids']))
  bad=copy.deepcopy(base);bad['cr']=[r[1:n+1] for r,n in zip(text,SHAPE)]
  s=b.call('fault_crib_off_by_one',bad,'fault');faults.append(dict(fault='off_by_one_crib_position',caught=not s['survivor_ids']))
  badct=[]
  for row in text:
   cards=[H[j] for j in q];cc=[]
   for letter in row:cc.append(cards.index(H[chart[(letter+1)%27]]));cards=[moves[letter][v] for v in cards]
   badct.append(cc)
  bad=copy.deepcopy(base);bad['ct']=badct
  s=b.call('fault_wrong_reader',bad,'fault');faults.append(dict(fault='wrong_reader',caught=not s['survivor_ids']))
 per=[]
 for case in cases:
  rr=[v for v in wrong if v['case']==case['case']]
  per.append(dict(case=case['case'],genre=case['genre'],dead=sum(not v['survivor_ids'] for v in rr),entries=16,min_dead_at_any_root=min(sum(r not in v['survivor_ids'] for v in rr) for r in range(729)),surviving_pairs=sum(len(v['survivor_ids']) for v in rr),mean_seconds=sum(v['wall_seconds'] for v in rr)/16,max_seconds=max(v['wall_seconds'] for v in rr)))
 dead=sum(not v['survivor_ids'] for v in wrong);kept=sum(v['kept'] for v in truths);caught=sum(v['caught'] for v in faults)
 status='PASS' if kept==8 and dead>=122 and min(v['dead'] for v in per)>=12 and caught==3 else 'SHAPE20_WEAK'
 write(G/'calibration_wrong.json',wrong);write(G/'anatomy_wrong.json',anatomy)
 bygenre=[]
 for genre in ['PROSE','LIST']:
  rr=[v for v in wrong if v['genre']==genre]
  bygenre.append(dict(genre=genre,dead=sum(not v['survivor_ids'] for v in rr),entries=len(rr),death_rate=sum(not v['survivor_ids'] for v in rr)/len(rr),min_dead_at_any_root=min(sum(r not in v['survivor_ids'] for v in rr) for r in range(729))))
 receipt=dict(status=status,shape=SHAPE,primary_shape=[0,0,0,0,0,0,20,20,20],truths_kept=kept,truths_required=8,truths=truths,wrong_dead=dead,wrong_entries=128,death_rate=dead/128,per_plant=per,by_genre=bygenre,min_dead_at_any_root=min(sum(r not in v['survivor_ids'] for v in wrong) for r in range(729)),faults_caught=caught,faults=faults,surviving_wrong_pairs=len(anatomy),wrong=pin(G/'calibration_wrong.json'),anatomy=pin(G/'anatomy_wrong.json'),price=dict(mean_wrong_seconds=sum(v['wall_seconds'] for v in wrong)/128,max_wrong_seconds=max(v['wall_seconds'] for v in wrong),native_wrong_seconds=sum(v['seconds'] for v in wrong),mean_true_seconds=sum(v['wall_seconds'] for v in truths)/8),all_draws_retained=True,retries=0,eye_census_calls=0,language_evaluations=0,naming_branches=0,gate_credit=0,rule=read(R/'RESERVATIONS1068.json')['calibration_rule'])
 write(R/'CALIBRATION1068.json',receipt)
 body_summary=[]
 for body in range(9):
  cursors=[v['cursors'][body] for v in anatomy];outside=[v['outside_counts'][body] for v in anatomy]
  body_summary.append(dict(body=body,crib_length=SHAPE[body],cursor_min=min(cursors) if cursors else None,cursor_max=max(cursors) if cursors else None,cursor_counts=dict(collections.Counter(cursors)),outside_min=min(outside) if outside else None,outside_max=max(outside) if outside else None))
 write(R/'ANATOMY1068.json',dict(status='ALL_SURVIVING_WRONG_PAIRS_READ_OUT',surviving_entries=128-dead,surviving_pairs=len(anatomy),by_body=body_summary,complete_pairs=sum(v['complete'] for v in anatomy),pairs=anatomy if len(anatomy)<100 else None,full=pin(G/'anatomy_wrong.json'),reason='Every unfinished body stops on an unbound glyph; propagation survival gives no legal-key completion certificate.',implementation=pin(ROOT/'scripts/ac1066_readout.py')))
 clock('stage1_complete',status=status,truths=kept,wrong_dead=dead,faults=caught)
 h=checkpoint('1068 calibrate second-header shape on eight fresh puzzle plants',['scripts/oc1068_calibrate.py',str(R)])
 pub=read(R/'PUBLISHED1068.json');pub['calibration']=h;write(R/'PUBLISHED1068.json',pub)
if __name__=='__main__':main()
