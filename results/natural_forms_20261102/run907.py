from study907 import *
from source901 import build as frozen_build,null as frozen_null
from common901 import prop

def precheck():
 clock('PINS_SELFCHECK_BEFORE');t=time.monotonic();pins=json.loads((P/'PINS.json').read_text());checks=[]
 for x in pins['frozen_copies']:
  p=Path(x.get('copy',x.get('dependency')));checks.append(dict(path=str(p),ok=sha(p)==x['sha256']))
 tags=['907|precheck|'+str(i)for i in range(4)];bb=bases(tags,[27,30,27,30],G/'precheck_keys')
 n=0
 for i,A in enumerate([27,30,27,30]):
  r=random.Random(seed('907|prechecktext|'+str(i)));pt=[[r.randrange(A)for _ in range(l)]for l in L]
  for m in ['I_ARC','K_N1']:
   k=key(tags[i],A,m,bb[i]);ct,g=encode(pt,k);assert all(len(x)==l for x,l in zip(ct,L));n+=9
 result=dict(passed=all(x['ok']for x in checks),hash_checks=checks,independent_inverse_bodies=n,menu_sha256=sha(P/'GENRES.md'),seconds=charge('pins_precheck',t));save('PRECHECK.json',result);assert result['passed'];clock('STAGE0_CHECKPOINT',bodies=n)

def control():
 clock('CONTROL_BEFORE');t=time.monotonic();text=(ROOT/'data/reference_texts/newton_ms28_english_tablet.txt').read_text();expected='c9b5713cf76b1ecd3dd5954802d7976578248094b8a50aab2de08d9e8a88bc19';assert sha(ROOT/'data/reference_texts/newton_ms28_english_tablet.txt')==expected
 b=dict(label='U1',lang='en',words=normalize(text,'en').split(),A=27);rs=[];ns=[];fixture=None;folder=G/'control';folder.mkdir(exist_ok=True);err=[]
 with(folder/'packets.jsonl').open('w')as f,(folder/'rows.jsonl').open('w')as rf:
  for i in range(2048):
   s=frozen_build(b,'HDR_I',f'907|controlr1|source|{i}');q,rec=frozen_null(s,b,f'907|controlr1|null|{i}');k=key(f'907|controlr1|key|{i}',27,'I_ARC');src=source_fields(s['pt']);nsc=source_fields(q)
   for isnull,pt,sc in [(False,s['pt'],src),(True,q,nsc)]:
    pid=f'907|controlr1|{i}|{isnull}';meta=dict(packet_id=pid,map_packet_id=pid,late_packet_id=pid,set_id=i,key_id=0,is_null=isnull,genre='control',language='en',machine='I_ARC')
    r,ct=row907(pt,k,meta,sc);packet=dict(pt=pt,ct=ct,key=k,row=r,expected_record_ids=None,record_ids=None)
    errors=integrity(packet);assert not errors,errors
    (ns if isnull else rs).append(r);f.write(canonical(packet)+'\n');rf.write(canonical(r)+'\n')
    if not isnull and fixture is None and [sum(r['lag'][a-1:b])for a,b in [(1,5),(6,9),(10,17),(18,33),(34,64)]]!=r['bins']:fixture=packet
   if i%256==255:clock('CONTROL_PROGRESS',packets=i+1)
 # Control has one key per source, so packet-independent exact rates apply only here.
 k=sum(r['joint']for r in rs);nk=sum(r['joint']for r in ns);p=prop(k,2048,212,8192)
 faults={}
 a=copy.deepcopy(fixture);a['row']['bins']=[sum(a['row']['lag'][l-1:h])for l,h in [(1,5),(6,9),(10,17),(18,33),(34,64)]];e=integrity(a);faults['lag_bin_off_by_one']=dict(errors=e,label=final_label(errors=e))
 a=copy.deepcopy(fixture);a['row']['late_packet_id']='another_packet';e=integrity(a);faults['cross_packet_conjunction']=dict(errors=e,label=final_label(errors=e))
 # Source-level fault runs the same natural-null checker as pilot and confirmation.
 docs=documents();d=docs['en']['1 Kings'];s=make_set(d,0,'annals');q,receipt=make_null(s,d,'907|fault|null');a=copy.deepcopy(fixture);a.update(natural=s,null_pt=s['pt'],null_receipt=receipt);e=integrity(a);faults['null_keeps_long_repeat']=dict(errors=e,label=final_label(errors=e))
 a=copy.deepcopy(fixture);a['expected_record_ids']=list(range(9));a['record_ids']=[1,0,*range(2,9)];a['pt'][0],a['pt'][1]=a['pt'][1],a['pt'][0];e=integrity(a);faults['wrong_body_order']=dict(errors=e,label=final_label(errors=e))
 if p<.01:err.append('POSITIVE_JOINT_DISAGREES')
 if nk/2048>1/8192:err.append('POSITIVE_NULL_EXCEEDS903')
 if any(v['label']!='FAILED_CONTROL'for v in faults.values()):err.append('FAULT_NOT_CAUGHT')
 r=dict(status='PASS'if not err else'FAILED_CONTROL',positive=dict(n=2048,joint=k,rate=k/2048,reference_joint=212,reference_n=8192,two_sided_p=p,null_joint=nk,null_rate=nk/2048,reference_null_rate=1/8192),faults=faults,errors=err,independent_inverse_bodies=2048*18,seconds=charge('control',t));save('CONTROLS.json',r);clock('CONTROL_CHECKPOINT',status=r['status']);return r

def cohort(genre,lang,stage,nsets,machines=('I_ARC','K_N1')):
 name=f'{stage}_{genre}_{lang}';clock(name+'_BEFORE');t=time.monotonic();docs=documents();half=0 if stage=='pilot'else 1;available=pool(docs,genre,lang,half);assert len(available)>=nsets
 namespace=name+('|repair1'if stage=='confirmation'and genre=='epistles'and lang=='en'else'')
 chosen=random.Random(seed('907|'+namespace+'|sample')).sample(available,nsets);folder=G/name;folder.mkdir(exist_ok=False);sets=[];nulls=[];receipts=[]
 with(folder/'sources.jsonl').open('w')as f:
  for si,(book,start)in enumerate(chosen):
   d=docs[lang][book];s=make_set(d,start,genre);q,nr=make_null(s,d,f'907|{namespace}|null|{si}');sets.append(s);nulls.append(q);receipts.append(nr);f.write(canonical(dict(set_id=si,natural=s,null_pt=q,null_receipt=nr))+'\n')
 rows=[];nrows=[];inv=0
 with(folder/'packets.jsonl').open('w')as f,(folder/'rows.jsonl').open('w')as rf:
  for machine in machines:
   tags=[f'907|{namespace}|key|{si}|{ki}'for si in range(nsets)for ki in range(4)];A=len(ALPH[lang]);bb=bases(tags,[A]*len(tags),folder/'keys')if machine=='K_N1'else[None]*len(tags)
   for si,(s,q,nr)in enumerate(zip(sets,nulls,receipts)):
    src=source_fields(s['pt']);nsc=source_fields(q)
    for ki in range(4):
     ix=4*si+ki;k=key(tags[ix],A,machine,bb[ix])
     for isnull,pt,sc in [(False,s['pt'],src),(True,q,nsc)]:
      pid=f'907|{name}|{machine}|{si}|{ki}|{isnull}';meta=dict(packet_id=pid,map_packet_id=pid,late_packet_id=pid,set_id=si,key_id=ki,is_null=isnull,genre=genre,language=lang,machine=machine,book=s['book'],start=s['start'])
      r,ct=row907(pt,k,meta,sc);packet=dict(pt=pt,ct=ct,key=k,row=r,expected_record_ids=s['record_ids'],record_ids=s['record_ids'])
      if not isnull:packet.update(natural=s,null_pt=q,null_receipt=nr)
      e=integrity(packet);assert not e,e;inv+=9;(nrows if isnull else rows).append(r);f.write(canonical(packet)+'\n');rf.write(canonical(r)+'\n')
    if si%128==127:clock(name+'_PROGRESS',machine=machine,sets=si+1)
 results={}
 for machine in machines:
  rr=[r for r in rows if r['machine']==machine];nn=[r for r in nrows if r['machine']==machine]
  deff=None
  if stage!='pilot':deff=json.loads((P/'POWER.json').read_text())['cells'][genre+'|'+lang]['design_effect']
  results[machine]=summary(rr,nn,machine,deff,name+'|'+machine)
 result=dict(genre=genre,language=lang,stage=stage,seed_namespace=namespace,available_sets=len(available),selected_sets=nsets,summaries=results,independent_inverse_bodies=inv,null_attempts=sum(r['attempts']for r in receipts),backtracking_null_sets=sum('algorithm'in r for r in receipts),padding_counts=dict(collections.Counter(sum(s['padded_records'])for s in sets)),seconds=charge(name,t));save(name.upper()+'.json',result);clock(name+'_CHECKPOINT');return result

def pilot():
 clock('PILOT_BEFORE');cells={}
 for genre in sorted(GENRES):
  for lang in ['en','fi']:
   r=cohort(genre,lang,'pilot',64)
   for machine,s in r['summaries'].items():cells[f'{genre}|{lang}|{machine}']=s
 save('PILOT.json',dict(cells=cells));clock('PILOT_CHECKPOINT');return cells

def power():
 clock('POWER_BEFORE');t=time.monotonic();pil=json.loads((P/'PILOT.json').read_text())['cells'];docs=documents();out={};rank=[]
 for genre in GENRES:
  cells=[pil[f'{genre}|{l}|I_ARC']for l in ['en','fi']];rank.append((sum(x['events']['joint']for x in cells)/512,sum(x['events']['MAPW']for x in cells)/512,genre))
 selected=[x[2]for x in sorted(rank,key=lambda x:(-x[0],-x[1],x[2]))[:2]]
 for genre in GENRES:
  for lang in ['en','fi']:
   s=pil[f'{genre}|{lang}|I_ARC'];f=s['floor'];deff=s['joint_interval']['design_effect'];ne=np.arange(1,20001);klo=np.maximum(np.ceil(ne*f).astype(int),binom.ppf(.975,ne,f/2).astype(int)+1);klo=np.maximum(klo,7)
   cp=binom.sf(klo-1,ne,1.5*f);cut=binom.ppf(.025,ne,f).astype(int)-1;npow=binom.cdf(cut,ne,.5*f);idx=np.where((cp>=.8)&(npow>=.8))[0];assert len(idx)
   eff=int(ne[idx[0]]);packets=4*math.ceil(eff*deff/4);sets=packets//4;avail=len(pool(docs,genre,lang,1));label='POWERED'if avail>=sets else'UNPOWERED'
   out[genre+'|'+lang]=dict(design_effect=deff,floor=f,target_carries=1.5*f,target_below=.5*f,required_effective_n=eff,required_packets=packets,required_sets=sets,confirmation_capacity=avail,powered=avail>=sets,power_carries=float(cp[idx[0]]),power_below=float(npow[idx[0]]),label=label,selected=genre in selected,run_sets=min(sets,avail),assumptions='fixed pilot floor/design effect; zero null joint; conditional binomial design approximation; no document transfer uncertainty')
 save('POWER.json',dict(cells=out,ranking=rank,selected_genres=selected,seconds=charge('power',t)));clock('POWER_CHECKPOINT',selected=selected);return out

def confirmation():
 clock('CONFIRMATION_BEFORE');power=json.loads((P/'POWER.json').read_text());cells={}
 for genre in power['selected_genres']:
  for lang in ['en','fi']:
   p=power['cells'][genre+'|'+lang];cellfile=P/('confirmation_'+genre+'_'+lang+'.json').upper()
   r=json.loads(cellfile.read_text())if cellfile.exists()else cohort(genre,lang,'confirmation',p['run_sets'],('I_ARC',))
   s=r['summaries']['I_ARC'];s['powered']=p['powered'];s['verdict']='NATURAL_CARRIES'if carries(s)else('BELOW_FLOOR'if s['joint_interval']['cluster95'][1]<s['floor']else'UNRESOLVED');cells[genre+'|'+lang]=s
 save('CONFIRMATION.json',dict(cells=cells,selected_genres=power['selected_genres']));clock('CONFIRMATION_CHECKPOINT');return cells

if __name__=='__main__':
 import sys
 mode=sys.argv[1]
 if mode=='precheck':precheck()
 elif mode=='control':control()
 elif mode=='pilot':pilot()
 elif mode=='power':power()
 elif mode=='confirmation':confirmation()
