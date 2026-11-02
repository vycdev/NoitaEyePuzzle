from decision891 import *
from source891 import *
clock('controls_before');tic=time.monotonic();assert read(D/'NULLS.json')['passed'];sel=read(D/'SELECTION.json')['selected'];keybatch(64,891200000,'control_keys');examples=[];counts=collections.Counter();rows=[];pairs=[]
with(G/'control_packets.jsonl').open('w')as pf:
 for line in(G/'null_preflight.jsonl').open():
  z=json.loads(line);s,n=z['source'],z['null'];i=s['index'];law=s['law'];pairs.append((s,n))
  for m in ['I_ARC','K_N1']:
   k=key(891200000+i,s['A'],m)
   p=machine_packet(s,k,m,law,i,'control')if law.startswith('M')else makepacket(s,k,m,law,i,'control')
   q=makepacket(n,k,m,law,i,'control');q['row']['cell']+='_NULL';q['row']['parent_hash']=p['row']['packet_hash'];q['row']['null_kind']='mechanism_disabled'if law.startswith('M')else'independent_fields'
   for v in [p,q]:assert v['row']['doubles']==0;pf.write(canon(v)+'\n');rows.append(v['row'])
   if i<2:examples.extend([p,q])
   counts[law+'__'+m]+=1
 clock('control_null_encodes_complete',counts=dict(counts))
 # Real source positive control at full512 screen size, own historical759 null.
 clock('positive_control_before');keybatch(512,891300000,'positive_keys');positive=[];pn=[]
 with(G/'positive_packets.jsonl').open('w')as f:
  for i in range(512):
   s=real_source('REAL',891310000+i,i)
   for m in ['I_ARC','K_N1']:
    k=key(891300000+i,s['A'],m);p=makepacket(s,k,m,'REAL',i,'positive');q0=ownnull(p,891320000+i);q=makepacket(s,k,m,'REAL',i,'positive',q0['S']);q['row']['cell']+='_NULL';q['row']['parent_hash']=p['row']['packet_hash'];q['row']['null_receipt']=q0['row']['null_receipt']
    for v in [p,q]:f.write(canon(v)+'\n');positive.append(v['row'])
    if i<2:pn.extend([p,q])
   if i%64==63:clock('positive_progress',n=i+1,seconds=time.monotonic()-tic)
 comparisons={m:paired([r for r in positive if r['cell']=='REAL__'+m],[r for r in positive if r['cell']=='REAL__'+m+'_NULL'],'LATE5')for m in ['I_ARC','K_N1']}
 assert comparisons['I_ARC']['p']<.002,'REAL_DOES_NOT_BEAT_759'
 clean=finalize(examples+pn,pairs,rows+positive,sel);assert clean['label']!='FAILED_CONTROL',clean
 faults={}
 def fault(name,ps,sp):
  z=finalize(ps,sp,rows+positive,sel);faults[name]=z;assert z['label']=='FAILED_CONTROL',name
 a=copy.deepcopy(examples[0]);a['row']['bins'][0]+=1;fault('lag_bin_off_by_one',[a],[])
 s,n=copy.deepcopy(pairs[0]);n['pt'][0][0]=(n['pt'][0][0]+1)%s['A'];fault('null_opening_damage',[],[(s,n)])
 a=copy.deepcopy(examples[0]);a['row']['MAPW']=not a['row']['MAPW'];fault('different_packet_MAPW_join',[a],[])
 s,n=copy.deepcopy(pairs[0]);s['generator_inputs'].append('Eye site canary, text only, no Eye data');fault('source_provenance_leak',[],[(s,n)])
 a=copy.deepcopy(examples[0]);a['row']['closures']+=1;fault('closure_count_corruption',[a],[])
 ma=next(copy.deepcopy(p)for p in examples if p['row']['law'].startswith('M')and not p['row']['cell'].endswith('_NULL'));ma['key']['deck']=ma['key']['deck'][1:]+ma['key']['deck'][:1];fault('wrong_machine_decoder',[ma],[])
 write(D/'CONTROLS.json',dict(passed=True,clean=clean['label'],encoded_null_pairs=dict(counts),positive={c:summary([r for r in positive if r['cell']==c])for c in sorted({r['cell']for r in positive})},REAL_vs_759=comparisons,faults=faults,faults_through_production_finalizer=True,seconds=time.monotonic()-tic))
 checkpoint('controls_complete',seconds=time.monotonic()-tic,faults=len(faults),positive=comparisons)
