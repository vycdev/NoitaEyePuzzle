import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from compare755 import *
def panel(stage,kqs,sqs):
 rs=[];start=time.monotonic();p=G/(stage+'_rows.jsonl');samples=[]
 with p.open('w') as fp:
  for l in LANGS:
   for j,k in enumerate(kqs[l]):
    legal(k['key'])
    for i,s in enumerate(sqs[l]):
     r,q=packet(k,s,l,stage,j,i);rs.append(r);fp.write(canon(r)+'\n')
     if stage=='rectangle' and j==i and j<8:samples.append(q)
    if (j+1)%128==0:print(stage,l,j+1,flush=True)
 validate(rs,stage=stage,shape=(len(kqs['en']),len(sqs['en'])),arm=None if stage=='spikes' else 'K0')
 save('generated/'+stage+'_objects.json',{'keys':kqs,'sources':sqs});save(stage.upper()+'_PACKETS.json',{'packets':len(rs),'physical_characters':len(rs)*1027,'seconds':time.monotonic()-start,'row_hash':digest(rs),'object_manifest':digest([r['object_hash'] for r in rs])})
 if samples:save('generated/validation_packets.json',samples)
 return rs

def rectangle_summary(rows,kqs):
 out={'languages':{}};c5={};pred={};lib754=C.CDLL(str(PREV/'generated/theory754.dylib'));P=C.POINTER(C.c_double);lib754.analytic754.argtypes=[I,I,P,C.c_int,C.c_int,P,P]
 for li,l in enumerate(LANGS):
  out['languages'][l]={}
  for f in METRICS:
   a=matrix(rows,l,f);d=components(a);d['interval']=variance_interval(a,seed=755950000+li);out['languages'][l][f]=d
  a=matrix(rows,l,'C5');obs=float(np.var(a.sum(0),ddof=1));rng=np.random.default_rng(755951000+li);stats=[]
  for rep in range(10000):stats.append(float(np.var(np.array([rng.permutation(row) for row in a]).sum(0),ddof=1)))
  c5[l]={'key_count_variance':obs,'permutation_p':(1+sum(v>=obs for v in stats))/10001,'permutations':10000,'null_quantiles':np.quantile(stats,[.025,.5,.975]).tolist()}
  vals=[]
  for q in kqs[l]:
   k=q['key'];u=ints(sum(k['actions'],[]));rd=ints(k['read']);pi=(C.c_double*len(rd))(*Law.FREQ[l]['pi']);sh=(C.c_double*64)(*[0]*64);v=(C.c_double*192)();lib754.analytic754(u,rd,pi,len(rd),64,sh,v);vals.append(36*sum(v[32:64]))
  y=matrix(rows,l,'bin33_64').mean(0);p=np.array(vals);signed=out['languages'][l]['bin33_64']['signed']['key'];pred[l]={'independent_tail_mean':float(p.mean()),'observed_mean':float(y.mean()),'prediction_key_variance':float(p.var(ddof=1)),'observed_signed_key_variance':signed,'variance_ratio':float(p.var(ddof=1)/signed) if signed>0 else None,'Pearson':float(np.corrcoef(p,y)[0,1]),'Spearman':float(spearmanr(p,y).statistic),'unfitted_MSE':float(np.mean((y-p)**2)),'predicted_values':vals}
 cis=[out['languages'][l]['E8']['interval'] for l in LANGS];v=sum(c['variance'] for c in cis)/2;se=math.sqrt(sum(c['se']**2 for c in cis))/2;out['pooled_E8']={'signed_key_variance':v,'key_SD':math.sqrt(max(0,v)),'variance95':[v-1.95996398454*se,v+1.95996398454*se],'SD95':[math.sqrt(max(0,v-1.95996398454*se)),math.sqrt(max(0,v+1.95996398454*se))]};den=sum(out['languages'][l]['E8']['total'] for l in LANGS);out['pooled_E8']['shares']={f:sum(out['languages'][l]['E8']['shares'][f]*out['languages'][l]['E8']['total'] for l in LANGS)/den for f in ['key','source','interaction']};out['C5_key_clustering']=c5;out['tail_prediction']=pred;return out

def stage2():
 clock('stage2_before');assert state()['controls_done'];check=json.loads((D/'CONTROL_CHECKLIST.json').read_text());assert all(v['status']=='DONE' for v in check['entries'].values());save('PRE_STAGE2_SEAL.json',{'utc':clock('before_first_stage2_packet')['utc'],'checklist_hash':digest(check),'pins':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in D.iterdir() if p.suffix in ['.py','.cjs','.md']},'protocol_hash':digest(json.loads((D/'PROTOCOL.json').read_text()))})
 server=Server()
 try:
  kqs={l:keys(server,l,128,755100000+li*1000) for li,l in enumerate(LANGS)};sqs={l:sources(server,l,32,755110000+li*1000) for li,l in enumerate(LANGS)}
 finally:server.close()
 rows=panel('rectangle',kqs,sqs);z=rectangle_summary(rows,kqs);save('RECTANGLE.json',z);selection={}
 for l in LANGS:
  counts=matrix(rows,l,'C5').sum(0);rank=sorted(range(128),key=lambda j:(-counts[j],digest(kqs[l][j]['key'])));sel=rank[:32];ctl=[j for j in range(128) if j not in sel][:32];selection[l]={'selected_indices':sel,'control_indices':ctl,'screen_sources':[q['trial'] for q in sqs[l]],'selected_keys':[kqs[l][j] for j in sel],'control_keys':[kqs[l][j] for j in ctl]}
 save('generated/corner_selection.json',selection);save('CORNER_SELECTION_SEAL.json',{'hash':digest(selection),'method':'32 largest C5 per language, ties key hash;controls first32 not selected; held-out unread'});ledger(stage2_done=True);clock('stage2_checkpoint');print(canon(z['pooled_E8']),flush=True)

def stage3():
 clock('stage3_before');pilot=json.loads((D/'PILOT.json').read_text());n=pilot['screen_keys'];q=pilot['selected'];server=Server()
 try:
  sqs={l:sources(server,l,4,755210000+li*1000) for li,l in enumerate(LANGS)};kqs={l:keys(server,l,n,755220000+li*10000) for li,l in enumerate(LANGS)};spikes={l:keys(server,l,512,755250000+li*10000)+keys(server,l,8,755252000+li*10000,'R_6_3') for li,l in enumerate(LANGS)}
 finally:server.close()
 rs=panel('screen',kqs,sqs);sr=panel('spikes',spikes,sqs);selection={};recall={}
 for l in LANGS:
  m=matrix(rs,l,'E8').mean(0);rank=sorted(range(n),key=lambda j:(m[j],digest(kqs[l][j]['key'])));sel=rank[:q];ctl=[j for j in range(n) if j not in sel][:q];selection[l]={'selected_indices':sel,'control_indices':ctl,'selected_means':[float(m[j]) for j in sel],'control_means':[float(m[j]) for j in ctl],'screen_sources':[s['trial'] for s in sqs[l]],'selected_keys':[kqs[l][j] for j in sel],'control_keys':[kqs[l][j] for j in ctl],'draw_order':list(range(n))};sp=matrix(sr,l,'E8').mean(0);bottom=sorted(range(520),key=lambda j:(sp[j],digest(spikes[l][j]['key'])))[:16];hits=sum(j>=512 for j in bottom);recall[l]={'spikes_in_bottom16':hits,'spikes':8,'bottom16':bottom,'recall':hits/8}
 save('generated/late_selection.json',selection);save('SCREEN.json',{'keys_per_language':n,'selected_per_language':q,'rarity_bits':math.log2(n/q),'selection_hash':digest(selection),'spike_recall':recall,'pooled_spike_recall':sum(v['spikes_in_bottom16'] for v in recall.values())/16,'screen_sources_never_reused':True});ledger(stage3_done=True,spike_instrument=sum(v['spikes_in_bottom16'] for v in recall.values())>=12);clock('stage3_checkpoint');print(canon(recall),flush=True)

def group_mats(rows,n):
 return {l:(matrix(rows,l,'E8')[:,:n],matrix(rows,l,'E8')[:,n:]) for l in LANGS}
def stage4():
 clock('stage4_before');sel=json.loads((G/'late_selection.json').read_text());corner=json.loads((G/'corner_selection.json').read_text());n=len(sel['en']['selected_keys']);server=Server()
 try:sqs={l:sources(server,l,32,755310000+li*1000) for li,l in enumerate(LANGS)}
 finally:server.close()
 for l in LANGS:
  assert not(set(sel[l]['screen_sources'])&{s['trial'] for s in sqs[l]});assert not(set(corner[l]['screen_sources'])&{s['trial'] for s in sqs[l]});assert sel[l]['control_indices']==[j for j in sel[l]['draw_order'] if j not in sel[l]['selected_indices']][:n]
 kqs={l:sel[l]['selected_keys']+sel[l]['control_keys'] for l in LANGS};save('HELD_ALLOCATION_SEAL.json',{'sources':{l:[q['trial'] for q in sqs[l]] for l in LANGS},'late_selection_hash':digest(sel),'corner_selection_hash':digest(corner),'held_values_unread':True})
 rows=panel('held',kqs,sqs);z=paired_stats(group_mats(rows,n));perkey=[];tail=[]
 for l in LANGS:
  a=matrix(rows,l,'E8');ctl=float(a[:,n:].mean())
  for j,k in enumerate(kqs[l]):
   mean=float(a[:,j].mean());perkey.append({'language':l,'role':'selected' if j<n else 'control','index':j,'key_trial':k['trial'],'key_hash':digest(k['key']),'E8':mean,'below_control':ctl-mean,'S2':float(matrix(rows,l,'S2')[:,j].mean()),'J':float(matrix(rows,l,'J')[:,j].mean()),'C5':int(matrix(rows,l,'C5')[:,j].sum())})
   if ctl-mean>=.10:tail.append((mean-ctl,l,j,k,ctl))
 tail.sort(key=lambda q:(q[0],q[1],digest(q[3]['key'])));tail=tail[:8];confirmed=[];tailrs=[];server=Server()
 try:ts={l:sources(server,l,64,755410000+li*1000) for li,l in enumerate(LANGS)} if tail else {}
 finally:server.close()
 for rank,(_,l,j,k,ctl) in enumerate(tail):
  rr=[]
  for i,s in enumerate(ts[l]):r,q=packet(k,s,l,'tail',rank,i);rr.append(r);tailrs.append(r)
  mean=float(np.mean([r['E8'] for r in rr]));confirmed.append({'language':l,'key_trial':k['trial'],'key_hash':digest(k['key']),'original_held_E8':float(matrix(rows,l,'E8')[:,j].mean()),'further64_E8':mean,'original_control_mean':ctl,'difference':ctl-mean,'CONFIRMED':ctl-mean>=.08})
 save('generated/tail_rows.jsonl.json',tailrs);save('generated/tail_objects.json',{'keys':tail,'sources':ts});save('PER_KEY.json',perkey);save('TAIL.json',{'candidates':len(tail),'confirmed':sum(r['CONFIRMED'] for r in confirmed),'keys':confirmed,'rule':'retested mean>=.08 below frozen original language control mean; lowest8 at most'})
 details={}
 for f in ['S2','E8',*BINS,'J',*FLOORS,'joint','C5']:
  mats={l:(matrix(rows,l,f)[:,:n],matrix(rows,l,f)[:,n:]) for l in LANGS};details[f]=paired_stats(mats,seed=755960000,perms=10000)
 a=[r['C5'] for l in LANGS for j in range(n) for r in rows if r['language']==l and r['key_index']==j];b=[r['C5'] for l in LANGS for j in range(n,2*n) for r in rows if r['language']==l and r['key_index']==j];details['paired_C5_exact']=A.paired(a,b);details['paired_C5_exact']['scope']='descriptive binomial discordance reference; crossed cells dependent';save('HELD_DETAILS.json',details)
 ck={l:corner[l]['selected_keys']+corner[l]['control_keys'] for l in LANGS};cr=panel('corner',ck,sqs);cm={l:(matrix(cr,l,'C5')[:,:32],matrix(cr,l,'C5')[:,32:]) for l in LANGS};cz=corner_result(cm);save('CORNER.json',cz)
 z.update(confirmed=sum(r['CONFIRMED'] for r in confirmed),calibrated=state()['interval_calibrated'],pooled_SD95=json.loads((D/'RECTANGLE.json').read_text())['pooled_E8']['SD95']);save('HELD.json',z);ledger(stage4_done=True);clock('stage4_checkpoint');print(canon(z),flush=True)
if __name__=='__main__':globals()['stage'+sys.argv[1]]()
