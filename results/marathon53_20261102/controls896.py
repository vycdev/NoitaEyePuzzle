from runtime896 import *
clock('controls_before');tic=time.monotonic();sel=read(D/'SELECTION.json')['selected'];assert read(D/'BUILD_PRECHECK.json')['passed']
# Check all keys/decoders and complete null admission before observing positives.
nulls={};control=[];sourcegeo=[]
with(G/'control_packets.jsonl').open('w')as f:
 for law in sel:
  clock('null_'+law+'_before');records=[]
  for i in range(64):
   a=source('REAL',906100000+i,i);b=source('NONE',906200000+i,i,a);k=expand(sample(law,906110000+i,a['A']))
   wa=CS.literal_windows(a['pt']);wb=CS.literal_windows(b['pt']);assert wa==wb,'NONE_SOURCE_REPEAT_GEOMETRY'
   for j,o in enumerate(OPEN):assert a['pt'][j][:o+1]==b['pt'][j][:o+1],'NONE_OPENING'
   p=packet(a,k,law,i,'control','REAL',True);q=packet(b,k,law,i,'control','NONE',True);n=null759(p,906120000+i)
   for z in [p,q,n]:f.write(canon(z)+'\n')
   if i==0:control.extend([p,q,n])
   records.append(dict(index=i,NONE_source_geometry=digest(wb),REAL_source_geometry=digest(wa),output_759_geometry_equal=geom(p['H'])==geom(n['H']),attempts759=n['row']['geometry_attempts'],native_attempts=n['row']['null_receipt']['attempts'],NONE_source_attempts=b['attempts'],REAL_source_attempts=a['attempts'],exact_roundtrips=2,REAL_hash=p['row']['packet_hash'],NONE_hash=q['row']['packet_hash'],null759_hash=n['row']['packet_hash']))
  nulls[law]=dict(accepted_NONE=64,accepted_759=64,exact_roundtrips=128,records=records);checkpoint('null_'+law+'_complete',accepted_NONE=64,accepted_759=64)
nullsec=time.monotonic()-tic;write(D/'NULLS.json',dict(passed=True,proposals=nulls,seconds=nullsec,source_geometry='complete maximal shifted literal source windows; equality before ciphertext comparisons',NONE='same copy map/opening equality tree/lead-ins/lengths; fresh book-conditioned letters, added aligned late constraints removed',null759='output channel, exact geometry-only rejection, verbatim openings/histograms/no doubles; same key provenance as REAL parent',before_freeze=True))
# Deliberate failures exercise actual final label, not a separate mock validator.
faults={}
p=next(p for p in control if 'key'in p)
for fault in ['packet_hash','cipher_symbol','key_read','row_late','source_hash','map_join']:
 z=copy.deepcopy(p)
 if fault=='packet_hash':z['row']['packet_hash']='bad'
 elif fault=='cipher_symbol':z['S'][0][-1]=(z['S'][0][-1]+1)%83;z['row']['packet_hash']=digest(z['S'])
 elif fault=='key_read':z['key']['read'][0]=z['key']['read'][1]
 elif fault=='row_late':z['row']['LATE5']=not z['row']['LATE5']
 elif fault=='source_hash':z['row']['source_hash']='bad'
 elif fault=='map_join':z['row']['MAPW']=not z['row']['MAPW']
 out=finalize([z],[],sel);assert out['label']=='FAILED_CONTROL',(fault,out);faults[fault]=out
assert finalize([p],[],sel)['label']!='FAILED_CONTROL','CLEAN_FINALIZER'
clock('positive_controls_before');tpos=time.monotonic();keybatch(128,906130000,'positive_keys');rows=[]
with(G/'positive_packets.jsonl').open('w')as f:
 for i in range(128):
  assert time.monotonic()-tic<1800,'CONTROL_30MIN'
  real=source('REAL',906140000+i,i);ss={'REAL':real,'NONE':source('NONE',906150000+i,i,real)}
  for m in ['I_ARC','K_N1']:
   k=parent(906130000+i,ss['REAL']['A'],m)
   for arm in ['REAL','NONE']:
    p=packet(ss[arm],k,m,i,'positive',arm,True);rows.append(p['row']);f.write(canon(p)+'\n')
  if i%32==31:clock('positive_progress',n=i+1,seconds=time.monotonic()-tpos)
positive={m:exact([r for r in rows if r['cell']==m+'__REAL'],[r for r in rows if r['cell']==m+'__NONE'])for m in ['I_ARC','K_N1']};passed=all(z['real']>z['null']and z['p']<.002 for z in positive.values())
write(D/'CONTROLS.json',dict(passed=passed,positive=positive,groups=groups(rows),faults=faults,decoder_precheck=read(D/'BUILD_PRECHECK.json'),seconds=time.monotonic()-tic-nullsec,control_total_seconds=time.monotonic()-tic,negative_faults_through_final_label=6,comparison_numbers_released_after_roundtrips=True))
checkpoint('controls_complete',seconds=time.monotonic()-tic,passed=passed,positive=positive)
assert passed,'FAILED_POSITIVE_CONTROL'
