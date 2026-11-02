"""Conditional pilot/confirmation. Called only after the plaintext screen."""
from study911 import *

def cohort(cell,stage,nsets,machines=('I_ARC','K_N1')):
 genre,lang=cell.split('|');name=f'{stage}_{genre}_{lang}';clock(name+'_BEFORE');t=time.monotonic();docs=documents();byid={d['id']:d for d in docs};half='cal'if stage=='pilot'else'confirmation';available=pool(docs,genre,lang,half)
 assert nsets<=len(available);chosen=available[:nsets];folder=G/name;folder.mkdir(exist_ok=False);ss=[];qq=[];receipts=[]
 with(folder/'sources.jsonl').open('w')as f:
  for si,(book,start)in enumerate(chosen):
   d=byid[book];s=make_set(d,start);q,nr=make_null(s,null_doc(d),f'911|{name}|null|{si}');ss.append(s);qq.append(q);receipts.append(nr);f.write(canonical(dict(set_id=si,natural=s,null_pt=q,null_receipt=nr))+'\n')
 rows=[];nrows=[]
 with(folder/'packets.jsonl').open('w')as f:
  for machine in machines:
   tags=[f'911|{name}|key|{si}|{ki}'for si in range(nsets)for ki in range(4)];A=len(ALPH[lang]);bb=bases(tags,[A]*len(tags),folder/'keys')if machine=='K_N1'else[None]*len(tags)
   for si,(s,q,nr)in enumerate(zip(ss,qq,receipts)):
    sc=source_fields(s['pt']);qc=source_fields(q)
    for ki in range(4):
     ix=4*si+ki;k=key(tags[ix],A,machine,bb[ix])
     for isn,pt,src in [(False,s['pt'],sc),(True,q,qc)]:
      pid=f'911|{name}|{machine}|{si}|{ki}|{isn}';meta=dict(packet_id=pid,map_packet_id=pid,late_packet_id=pid,set_id=si,key_id=ki,is_null=isn,genre=genre,language=lang,machine=machine,book=s['book'],start=s['start'])
      r,ct=row907(pt,k,meta,src);packet=dict(pt=pt,ct=ct,key=k,row=r,expected_record_ids=s['record_ids'],record_ids=s['record_ids'])
      if not isn:packet.update(natural=s,null_pt=q,null_receipt=nr)
      assert not integrity(packet);(nrows if isn else rows).append(r);f.write(canonical(packet)+'\n')
    if si%64==63:clock(name+'_PROGRESS',sets=si+1,machine=machine)
 results={}
 for machine in machines:
  rs=[r for r in rows if r['machine']==machine];ns=[r for r in nrows if r['machine']==machine];deff=None if stage=='pilot'else json.loads((P/'POWER.json').read_text())['cells'][cell]['design_effect']
  results[machine]=summary(rs,ns,machine,deff,name+'|'+machine)
 result=dict(cell=cell,stage=stage,available_sets=len(available),selected_sets=nsets,summaries=results,null_attempts=sum(r['attempts']for r in receipts),seconds=charge(name,t));save(name.upper()+'.json',result);clock(name+'_CHECKPOINT');return result
def pilot():
 clock('STAGE4_BEFORE');screen=json.loads((P/'SCREEN.json').read_text());cells={}
 for cell in screen['pilot_eligible']:
  r=cohort(cell,'pilot',min(64,screen['cells'][cell]['n']))
  for machine,s in r['summaries'].items():cells[cell+'|'+machine]=s
 save('PILOT.json',dict(cells=cells,status='COMPLETE'if cells else'SKIPPED_NO_PLAINTEXT_MAPW_AT_1_PERCENT',eligibility=screen['pilot_eligible']));clock('STAGE4_CHECKPOINT',cells=len(cells));return cells
def power():
 clock('POWER_BEFORE');t=time.monotonic();pil=json.loads((P/'PILOT.json').read_text())['cells'];docs=documents();rank=[];out={};screen=json.loads((P/'SCREEN.json').read_text())['cells']
 genres=sorted({k.split('|')[0]for k in pil})
 for genre in genres:
  cc=[v for k,v in pil.items()if k.startswith(genre+'|')and k.endswith('|I_ARC')];joint=sum(v['events']['joint']for v in cc)/sum(v['n']for v in cc)
  sc=[v for k,v in screen.items()if k.startswith(genre+'|')];maprate=sum(v['MAPW']for v in sc)/sum(v['n']for v in sc);rank.append(dict(genre=genre,joint=joint,plaintext_MAPW=maprate))
 selected=[r['genre']for r in sorted(rank,key=lambda r:(-r['joint'],-r['plaintext_MAPW'],r['genre']))[:2]]
 for key0,s in pil.items():
  if not key0.endswith('|I_ARC'):continue
  cell=key0.rsplit('|',1)[0];genre,lang=cell.split('|');f=s['floor'];deff=s['joint_interval']['design_effect'];ne=np.arange(1,20001);klo=np.maximum(np.ceil(ne*f).astype(int),binom.ppf(.975,ne,f/2).astype(int)+1);klo=np.maximum(klo,7);cp=binom.sf(klo-1,ne,1.5*f);cut=binom.ppf(.025,ne,f).astype(int)-1;npow=binom.cdf(cut,ne,.5*f);idx=np.where((cp>=.8)&(npow>=.8))[0];assert len(idx)
  eff=int(ne[idx[0]]);packets=4*math.ceil(eff*deff/4);sets=packets//4;capacity=len(pool(docs,genre,lang,'confirmation'))
  out[cell]=dict(design_effect=deff,floor=f,required_effective_n=eff,required_packets=packets,required_sets=sets,confirmation_capacity=capacity,powered=capacity>=sets,power_carries=float(cp[idx[0]]),power_below=float(npow[idx[0]]),selected=genre in selected,run_sets=min(capacity,sets),assumptions='fixed pilot floor and design effect; null joint zero; conditional binomial approximation; not book-population power')
 save('POWER.json',dict(cells=out,ranking=rank,selected_genres=selected,status='COMPUTED'if out else'NOT_APPLICABLE_NO_PILOT',seconds=charge('power',t)));clock('POWER_CHECKPOINT',selected=selected)
def confirmation():
 clock('STAGE5_BEFORE');pw=json.loads((P/'POWER.json').read_text());cells={}
 for cell,p in pw['cells'].items():
  if not p['selected']or not p['run_sets']:continue
  r=cohort(cell,'confirmation',p['run_sets'],('I_ARC',));s=r['summaries']['I_ARC'];s['powered']=p['powered'];s['verdict']='FORMULAIC_CARRIES'if carries(s)else('BELOW_FLOOR'if s['joint_interval']['cluster95'][1]<s['floor']else'UNRESOLVED');cells[cell]=s
 save('CONFIRMATION.json',dict(cells=cells,selected_genres=pw['selected_genres'],status='COMPLETE'if cells else'SKIPPED_NO_PILOT'));clock('STAGE5_CHECKPOINT',cells=len(cells));return cells
if __name__=='__main__':
 import sys
 {'pilot':pilot,'power':power,'confirmation':confirmation}[sys.argv[1]]()
