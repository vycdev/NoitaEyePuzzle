from ac1066_common import *
from ac1066_census import Census

def main():
 clock('stage1_census_before');plants=read(R/'PLANTS1066.json')['cases'];decoys=read(G/'calibration_decoys.json');rows=[];truths=[];faults=[];decoy_rows=[]
 with Census(27)as b:
  for i,c in enumerate(plants):
   p=read(c['packet']['path']);ans=read(c['answer']['path']);p['cr']=[row[:n]for row,n in zip(ans['text'],SHAPE)];p['cap']=60
   s=b.call(f'cal_truth_{i}',p,'calibration_truth',i);root=27*ans['w'][0]+ans['w'][1];kept=root in s['survivor_ids'];truths.append(dict(plant=i,name=c['name'],fresh=c['fresh'],true_root=root,kept=kept,survivor_ids=s['survivor_ids'],words=s['words'],seconds=s['seconds']))
   if not kept:
    write(R/'CALIBRATION1066.json',dict(status='CENSUS_UNSOUND',truths=truths,trace=s));return
  # Three deliberately incorrect physical packets, tested at supplied true root
  # and naming, so detecting them does not rely on guessing any card names.
  p=read(plants[0]['packet']['path']);ans=read(plants[0]['answer']['path']);w=ans['w'];q=ans['q'];text=ans['text'];chart,H,moves=keyspace(83,27,*w[:2])
  base=dict(n=83,a=27,ct=p['ct'],cr=[r[:n]for r,n in zip(text,SHAPE)],q=q,domains=[[w[0]],[w[1]],[0],[0]],cap=60)
  # Wrong-reset cipher: continue the final physical deck into the next body.
  cards=[H[j]for j in q];wrong=[]
  for row in text:
   cc=[]
   for letter in row:cc.append(cards.index(H[chart[letter]]));cards=[moves[letter][v]for v in cards]
   wrong.append(cc)
  bad=copy.deepcopy(base);bad['ct']=wrong
  s=b.call('fault_wrong_reset',bad,'fault');faults.append(dict(fault='wrong_reset',caught=not s['survivor_ids'],output=s['output']))
  bad=copy.deepcopy(base);bad['cr']=[r[1:n+1]for r,n in zip(text,SHAPE)]
  s=b.call('fault_crib_off_by_one',bad,'fault');faults.append(dict(fault='off_by_one_crib_position',caught=not s['survivor_ids'],output=s['output']))
  wrong=[]
  for row in text:
   cards=[H[j]for j in q];cc=[]
   for letter in row:cc.append(cards.index(H[chart[(letter+1)%27]]));cards=[moves[letter][v]for v in cards]
   wrong.append(cc)
  bad=copy.deepcopy(base);bad['ct']=wrong
  s=b.call('fault_wrong_reader',bad,'fault');faults.append(dict(fault='wrong_reader',caught=not s['survivor_ids'],output=s['output']))
  assert all(v['caught']for v in faults),faults
  for i,c in enumerate(plants):
   p=read(c['packet']['path']);p['cap']=60;these=[]
   for j,d in enumerate(v for v in decoys if v['plant']==i):
    z=dict(p,cr=d['cr']);s=b.call(f'cal_decoy_{i}_{j}',z,'calibration_decoy',j);these.append(dict(plant=i,decoy=j,book=d['book'],survivor_ids=s['survivor_ids'],seconds=s['seconds'],wall_seconds=s['wall_seconds'],output=s['output']))
   decoy_rows+=these;clock('stage1_decoy_plant_complete',plant=i,dead=sum(not z['survivor_ids']for z in these),total=16)
 count=sum(not v['survivor_ids']for v in decoy_rows);rate=count/192;status='PASS'if count>=183 else'CENSUS_WEAK'
 byplant=[dict(plant=i,dead=sum(not z['survivor_ids']for z in decoy_rows if z['plant']==i),entries=16)for i in range(12)]
 write(G/'calibration_full.json',dict(truths=truths,faults=faults,decoys=decoy_rows))
 write(R/'CALIBRATION1066.json',dict(status=status,truths_kept=sum(z['kept']for z in truths),truths_required=12,faults_caught=sum(z['caught']for z in faults),faults_required=3,truths=truths,faults=faults,decoy_dead=count,decoy_entries=192,decoy_death_rate=rate,per_plant=byplant,criterion='At least95% of192 decoy entries must reject on every root; per-plant16-entry rates are reported separately.',decoy_surviving_roots=sum(len(z['survivor_ids'])for z in decoy_rows),decoy_native_seconds=sum(z['seconds']for z in decoy_rows),decoy_mean_wall_seconds=sum(z['wall_seconds']for z in decoy_rows)/192,decoy_max_wall_seconds=max(z['wall_seconds']for z in decoy_rows),full_receipt=pin(G/'calibration_full.json'),naming_branches=0,language_evaluations=0,gate_credit=0,eye_parent_content_read=False))
 clock('stage1_calibration_complete',status=status,truths=12,decoy_dead=count)
if __name__=='__main__':main()
