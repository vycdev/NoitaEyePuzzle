"""One frozen actual-puzzle pass, as gated decoding or exact member/guess screening."""
from cn1139_runner import *
from cn1139_sources import prepare_nulls,strict_null
from cn1139_language import score,features
from cn1139_price import source

def stats():return dict(calls=0,empty=0,legal_calls=0,witnesses=0,complete_sets=0,complete_keys=0,caps=0,readable=0)
def bucket():return {k:stats() for k in ['real','decoy','null','null_real','null_decoy']}
def add(target,r,readable=0):
 target['calls']+=1;target['empty']+=r['status']=='EMPTY';target['legal_calls']+=bool(r['keys']);target['witnesses']+=len(r['keys']);target['complete_sets']+=r['status']=='COMPLETE';target['complete_keys']+=r['complete_key_count'] if r['status']!='CAPPED' else 0;target['caps']+=r['status']=='CAPPED';target['readable']+=readable

def freeze():
 elapsed=clock('stage4_freeze_before');power=read(R/'POWER1139.json');price=read(R/'PRICE1139.json');assert price['PRICED'];gate=read(R/'GATE1139.json') if (R/'GATE1139.json').exists() else None
 prefix_check=read(ROOT/price['prefix']['path']);assert prefix_check and all(0<p['entries_each']<=9360 for p in prefix_check),'INVALID_PRICE_PREFIX';mode='GATED' if gate and gate['passed'] else 'SCREEN';q=next(r for r in power['rungs'] if r['rung']==price['rung']);assert mode=='GATED' or q['screen_powered'];assert read(R/'CONTROLS1139.json')['status']=='PASS' and not (R/'FAILED_CONTROL1139.json').exists()
 write(R/'FREEZE1139.json',dict(status='FROZEN_BEFORE_SOLE_EYE_READ',mode=mode,consumer=pin(ROOT/'scripts/cn1139_native.cpp'),runner=pin(ROOT/'scripts/cn1139_runner.py'),binary=pin(G/'batch'),controller=pin(Path(__file__)),runtime=[pin(ROOT/'scripts'/p) for p in ['cn1139_common.py','cn1139_sources.py','cn1139_language.py','cn1139_price.py']],soundness=pin(R/'SOUNDNESS1139.md'),controls=pin(R/'CONTROLS1139.json'),replay=pin(R/'REPLAY1139.json'),power=pin(R/'POWER1139.json'),price=pin(R/'PRICE1139.json'),gate=pin(R/'GATE1139.json') if gate else None,rung=price['rung'],shape=SHAPES[price['rung']],menu=pin(R/'MENU1139.json'),prefix=price['prefix'],actual_null_sample=price['sample'],actual_null_sample_calls_required=price['actual_null_sample_calls_required'],extra_actual_null_sample_calls=price['extra_actual_null_sample_calls'],models=pin(R/'MEMBERS1139.json'),order='1108familyorder, within family unchanged1109memberorder; selectedwholemembersfirst; parentEye,null0..3;real,decoy;inherited1089then1132entryorder. Batchchunks1000jobs;nooutcomereordering. Each call starts from baseline domains. Afterprefix, missingstratified1000entryreal/decoysamplepairs run onthefouractualnulls forremainingmembersinunchangedfamilyorder. Selectedprefixnullsamplecalls arereused,neverthelessall122members/fournullsarepricedafterfreeze.',raw_source='generated/kt1110/sweep/Eye.json',packet_sha256=read(R/'PINS1139.json')['packet_sha256_metadata_only'],framing='933/959 nine reset bodies;public openingtree/mask49 alreadyexposed',raw_reads_allowed=1,null_seeds=list(range(1122300000,1122300004)),null_law=pin(ROOT/'scripts/m86_1084_nulls.py'),null_detector=pin(ROOT/'scripts/rt1065_native.cpp'),selector=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),scorer=pin(ROOT/'results/free_select_1076_20261105/SCORER1076.json'),caps=dict(real_seconds=60,decoy_seconds=10,null_seconds=10,nodes=10000000,total_seconds=3600,absolute_stage4_seconds=11400,checkpoint_seconds=900),planned_calls=price['frozen_calls'],verdicts='Only completedEMPTYexcludes the triedmember/entrypair; capsUNKNOWN,nevermemberexclusions. Everywitnesssealed,literalreencryptedandA27v3scored;SCREENwitnessesUNGATEDwithreport-onlyscores. GATEDkeysalsouseSELECTOR1076. AnyacceptedreadabletextisALERTandwrittenexactly. Realentries surviving/capping no more often than paired decoys are not a lead.',Fisher=dict(primary='One-sided Fisher exact test of higher real-versus-decoy Eye cap rate,alternativegreater;table[[realcaps,realnoncaps],[decoycaps,decoynoncaps]].',population='Only paired member/entry indices for which both actualEye real and decoy calls returned native results; exclude controller-interrupted and unrun calls. Nulls do not enter primary test.',alpha=.05,multiplicity='One predeclared pooled primary test; per-family/source tables descriptive, not additional discovery claims.'),price_boundary='Stage2usedsyntheticparents/nullsonlyasrequired. The4actualEye-parentstrictnullsarefirstgeneratedhereafterfreeze;actualcostsandfullcallcountsreported. No actual-null prefreezepricewasclaimed.',prior_exposure='The public opening tree, exactmask49, no doubles and frozenmembers/menus are reused prior knowledge. No crib was derived from this Eye import.',owner_gate_unchanged=True,stage4_awake_at_freeze=elapsed))
 checkpoint('FREEZE1139 '+mode+' exact settings prefix nulls and one-sided Fisher rule')

def run():
 elapsed=clock('stage4_before');f=read(R/'FREEZE1139.json');pushed(R/'FREEZE1139.json')
 for k in ['consumer','runner','binary','controller','soundness','controls','replay','power','price','menu','prefix','actual_null_sample','models','null_law','null_detector','selector','scorer']:
  p=f[k];assert sha(ROOT/p['path'])==p['sha256'],k
 for p in f['runtime']:assert sha(ROOT/p['path'])==p['sha256']
 assert not (R/'EYE_IMPORT_STARTED1139.json').exists(),'ONE_IMPORT_ONLY'
 write(R/'EYE_IMPORT_STARTED1139.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),freeze=pin(R/'FREEZE1139.json'),reads_allowed=1))
 # Exactly one raw read. Every null/call uses this parsed in-memory buffer.
 raw=(ROOT/f['raw_source']).read_bytes();h=hashlib.sha256(raw).hexdigest();assert h==f['packet_sha256'];parent=json.loads(raw)['ciphertext'];del raw
 assert list(map(len,parent))==L and len(set(sum(parent,[])))==83 and all(lcp(parent[i],parent[j])==k for i,j,k in TREE) and [a==b for a,b in zip(parent[0][:49],parent[1][:49])]==MASK and not any(a==b for r in parent for a,b in zip(r,r[1:]))
 write(G/'eye/parent.json',dict(ciphertext=parent));prepare_nulls();parents=[parent];nulls=[]
 for i,seed in enumerate(f['null_seeds']):
  child,cert=strict_null(parent,seed);p=G/f'eye/null{i}.json';write(p,dict(ciphertext=child,certificate=cert));parents.append(child);nulls.append(dict(case=i,seed=seed,packet=pin(p),certificate=cert))
 write(R/'EYE_INPUT_SEAL1139.json',dict(raw_reads=1,raw_hashes=1,packet_sha256=h,parent=pin(G/'eye/parent.json'),nulls=nulls,before_calls=True));checkpoint('stage4 sole Eye buffer and strict null input seal')
 menus={r['kind']:read(ROOT/r['union']['path']) for r in read(R/'MENU1139.json')['rows']};models=read(R/'MEMBERS1139.json');members={m['name']:m for m in models};prefix=read(ROOT/f['prefix']['path']);sources=sorted({source(e) for e in menus['real']});per_member={m['name']:dict(family=m['family'],**bucket()) for m in models};per_source={s:bucket() for s in sources};per_family={fam:bucket() for fam in FAMILIES};aggregate=bucket();receipts=[];alerts=[];pairs={};paired_counts=dict(calls_each=0,real_caps=0,decoy_caps=0,per_member={});started=last=time.perf_counter();elapsed=clock('stage4_calls_before');deadline=time.perf_counter()+min(3600,11400-elapsed);stop=False;calls=0;actualsample=read(ROOT/f['actual_null_sample']['path']);sampleindices=set(actualsample['indices']);nullprice=dict(calls=0,empty=0,caps=0,native_seconds=0.,end_to_end_seconds=0.,per_member={});pairedfile=G/'eye/paired_status.json'
 schedule=[dict(member=p['member'],indices=list(range(p['entries_each'])),parents=list(range(5)),phase='PREFIX') for p in prefix]
 for m in models:
  covered=next((p['entries_each'] for p in prefix if p['member']==m['name']),0);missing=[i for i in actualsample['indices'] if i>=covered]
  if missing:schedule.append(dict(member=m['name'],indices=missing,parents=[1,2,3,4],phase='ACTUAL_NULL_PRICE'))
 for pref in schedule:
  uid=pref['member'];m=members[uid];indices=pref['indices'];count=len(indices);pairs={};paired_counts['per_member'].setdefault(uid,dict(calls_each=0,real_caps=0,decoy_caps=0));nullprice['per_member'].setdefault(uid,dict(calls=0,empty=0,caps=0,native_seconds=0.,end_to_end_seconds=0.))
  for pi in pref['parents']:
   ct=parents[pi]
   for kind in ['real','decoy']:
    for lo in range(0,count,1000):
     if time.perf_counter()>=deadline:stop=True;break
     hi=min(count,lo+1000);jobs=[dict(label=f'eye_{uid}_p{pi}_{kind}{ci}',crib=[r[:n] for r,n in zip(menus[kind][ci]['crib'],SHAPES[f['rung']])],seconds=60 if pi==0 and kind=='real' else 10) for ci in indices[lo:hi]];part=0
     while jobs:
      chunkdeadline=min(deadline,last+890);rr,rec=run_blocks([(m,ct,jobs)],f'eye/{uid}_p{pi}_{kind}{lo}_part{part}',deadline=chunkdeadline,allow_partial=True);receipts.append(dict(member=uid,family=m['family'],parent=pi,kind=kind,phase=pref['phase'],start=lo,stop=hi,receipt=rec))
      if pi>0 and rr:
       sampled=sum(int(r['label'].split('_'+kind)[1]) in sampleindices for r in rr)
       for target in [nullprice,nullprice['per_member'][uid]]:target['end_to_end_seconds']+=rec['wall_seconds']*sampled/len(rr)
      for r in rr:
       ci=int(r['label'].split('_'+kind)[1]);e=menus[kind][ci];s=source(menus['real'][ci]);readable=0
       for ki,key in enumerate(r['keys']):
        pt=literal_decrypt(m,ct,key['inverse_naming']);assert pt is not None and encrypt(m,pt,inverse(key['inverse_naming']))==ct;feat=features(pt);readable+=bool(feat['accepted_v3']);kp=G/f'eye/review/{r["label"]}_k{ki}.json';item=dict(mode=f['mode'],status='UNGATED' if f['mode']=='SCREEN' else 'GATED',member=uid,parent=pi,kind=kind,entry=ci,source=s,key=key,plaintext=pt,features=feat,report_only=f['mode']=='SCREEN',reencrypts=True)
        if f['mode']=='GATED':item['selector_score']=score(pt)
        write(kp,item)
        if feat['accepted_v3']:
         alert=dict(member=uid,parent=pi,kind=kind,entry=ci,source=s,status=item['status'],text=[''.join(ABC[a] for a in row) for row in pt],artifact=pin(kp));alerts.append(alert);write(R/'ALERT1139.json',dict(candidates=alerts));print('ALERT1139',json.dumps(alert),flush=True)
       for target in [aggregate,per_member[uid],per_source[s],per_family[m['family']]]:
        for k in [kind] if pi==0 else ['null','null_'+kind]:add(target[k],r,readable)
       if pi==0:
        if kind=='real':pairs[ci]=r['status']
        elif ci in pairs:
         for target in [paired_counts,paired_counts['per_member'][uid]]:target['calls_each']+=1;target['real_caps']+=pairs[ci]=='CAPPED';target['decoy_caps']+=r['status']=='CAPPED'
       if pi>0 and ci in sampleindices:
        for target in [nullprice,nullprice['per_member'][uid]]:target['calls']+=1;target['empty']+=r['status']=='EMPTY';target['caps']+=r['status']=='CAPPED';target['native_seconds']+=r['seconds']
       calls+=1
      with (G/'eye/chunks.jsonl').open('a') as chunklog:chunklog.write(json.dumps(receipts[-1],sort_keys=True)+'\n')
      if rec['interrupted']:
       # A checkpoint may shorten one unfinished call; mark it explicitlyUNKNOWN.
       if len(rr)<len(jobs):
        j=jobs[len(rr)];ci=int(j['label'].split('_'+kind)[1]);r=dict(status='CAPPED',keys=[],complete_key_count=0);s=source(menus['real'][ci])
        for target in [aggregate,per_member[uid],per_source[s],per_family[m['family']]]:
         for k in [kind] if pi==0 else ['null','null_'+kind]:add(target[k],r)
        calls+=1;receipts[-1]['controller_interrupted_call']=dict(label=j['label'],status='CAPPED',reason='OUTER_TIME_LIMIT',no_native_result=True)
       jobs=jobs[len(rr)+1:];part+=1
       if time.perf_counter()>=deadline:stop=True;break
       write(G/'eye/progress.json',dict(calls=calls,aggregate=aggregate,per_member=per_member,per_source=per_source,per_family=per_family,receipts=receipts,paired_counts=paired_counts,alerts=alerts));write(R/'EYE_PROGRESS1139.json',dict(calls=calls,planned_calls=f['planned_calls'],aggregate=aggregate,per_family=per_family,per_source=per_source,progress=pin(G/'eye/progress.json')));clock('stage4_15minute_checkpoint',calls=calls);checkpoint('stage4 fifteen-minute progress and resume later frozen jobs');last=time.perf_counter();continue
      jobs=[]
      print('EYE_CHUNK',uid,pi,kind,lo,len(rr),round(time.perf_counter()-started,3),flush=True)
      if time.perf_counter()-last>=880:
       write(G/'eye/progress.json',dict(calls=calls,aggregate=aggregate,per_member=per_member,per_source=per_source,per_family=per_family,receipts=receipts,paired_counts=paired_counts,alerts=alerts));write(R/'EYE_PROGRESS1139.json',dict(calls=calls,planned_calls=f['planned_calls'],aggregate=aggregate,per_family=per_family,per_source=per_source,progress=pin(G/'eye/progress.json')));clock('stage4_15minute_checkpoint',calls=calls);checkpoint('stage4 fifteen-minute exact pair-screen progress');last=time.perf_counter()
     if stop:break
    if stop:break
   if stop:break
  if stop:break
 from scipy.stats import fisher_exact
 write(pairedfile,paired_counts);npair=paired_counts['calls_each'];rc=paired_counts['real_caps'];dc=paired_counts['decoy_caps'];table=[[rc,npair-rc],[dc,npair-dc]];test=fisher_exact(table,alternative='greater');fisher=dict(table=table,paired_calls_each=npair,odds_ratio=float(test.statistic) if math.isfinite(test.statistic) else None,pvalue=float(test.pvalue),alternative='greater',lead=bool(rc>dc and test.pvalue<.05),interpretation='No lead unless real entries cap more often than paired decoys; caps remainUNKNOWN. This is a comparison of frozen guesses, never an entire-member exclusion.')
 nullprice.update(status='COMPLETE' if nullprice['calls']==f['actual_null_sample_calls_required'] else 'TIME_LIMIT_PARTIAL',required_calls=f['actual_null_sample_calls_required'],sample=f['actual_null_sample'],timing='Exactnativecostplusbatchserialization/loading/launch/parsing/outputhashesamortizedbythestratifiedsamplefraction;sourcepreparationandlanguage-reviewcostexcluded.',input_boundary='AllactualEye-parentnullaccessoccursafterpushedFREEZE1139. TheStage2forecastusedsyntheticproxiesonly.');write(R/'ACTUAL_NULL_PRICE1139.json',nullprice);rp=G/'eye/receipts.json';write(rp,receipts);result=dict(status='COMPLETE_FROZEN_MENU' if calls==f['planned_calls'] and not stop else 'TIME_LIMIT_PARTIAL_FROZEN_MENU',mode=f['mode'],calls=calls,planned_calls=f['planned_calls'],unrun=f['planned_calls']-calls,aggregate=aggregate,per_member=per_member,per_family=per_family,per_source=per_source,receipts=pin(rp),Fisher=fisher,paired_status=pin(pairedfile),actual_null_price=pin(R/'ACTUAL_NULL_PRICE1139.json'),alerts=alerts,readable_Eye=sum(a['parent']==0 for a in alerts),readable_null=sum(a['parent']>0 for a in alerts),raw_reads=1,raw_hashes=1,wall_seconds=time.perf_counter()-started,exact_scope='CompletedEMPTYmember/entrypairs only. No whole-member exclusion, and no decoding claim forUNGATEDscreenwitnesses. Actual fourEye-parentnulls first accessed afterfreeze.')
 write(R/'EYE1139.json',result);clock('stage4_complete',calls=calls,status=result['status'],readable=result['readable_Eye'],Fisher=fisher);checkpoint('stage4 exact Eye real decoy null results and Fisher comparison')
if __name__=='__main__':dict(freeze=freeze,run=run)[sys.argv[1]]()
