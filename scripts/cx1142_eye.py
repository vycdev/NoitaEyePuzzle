"""One authorized, frozen Eye opening-crib screen; full decode requires gate."""
from cx1142_batch import *
from cx1142_sources import prepare_nulls,strict_null
def freeze():
 clock('stage4_freeze_before');price=read(R/'PRICE1142.json');ds=read(R/'DETERMINISM1142.json')['designs'];ss=settings(ds);powered=read(R/'POWER1142.json')['passed'];gate=read(R/'GATE1142.json')['passed'] if (R/'GATE1142.json').exists() else False
 if not price['full_within30minutes']:
  # Preserve all non-DECK controls and a seeded stratified DECK sample.
  rng=random.Random(1142060000);chosen=[s for s in ss if not s['design']['group'].startswith('DECK')]
  for group in ['DECK1135','DECK1140']:
   buckets=collections.defaultdict(list)
   for s in ss:
    if s['design']['group']==group:buckets[s['design']['mask'].bit_count()].append(s)
   for weight,pool in sorted(buckets.items()):chosen+=rng.sample(pool,min(16,len(pool)))
  scheduled=chosen;mode='PRICED_STRATIFIED_SAMPLE'
 else:scheduled=ss;mode='WHOLE_FROZEN_MENU'
 write(G/'scheduled_settings.json',scheduled)
 files=[ROOT/'scripts'/name for name in ['cx1142_common.py','cx1142_models.py','cx1142_engine.py','cx1142_native.cpp','cx1142_batch.py','cx1142_sources.py','cx1142_language.py','cx1142_eye.py']]
 files += [G/'native',R/'DETERMINISM1142.json',R/'MENUS1142.json',R/'CONTROLS1142.json',R/'COUNTCRIB1142.json',R/'BATCH_CONTROLS1142.json',R/'PRICE1142.json',R/'POWER1142.json',G/'menus/real.json',G/'menus/decoy.json',G/'scheduled_settings.json']
 write(R/'FREEZE1142.json',dict(status='FROZEN_BEFORE_SOLE_EYE_IMPORT',mode=mode,files=[pin(p) for p in files],design_count=len(ds),all_settings=len(ss),scheduled_settings=len(scheduled),gate_passed=gate,power_passed=powered,screen_scope='Literal supplied-crib equivalence of equality partitions under all83!names. EMPTY excludes only design-setting-entry; no family/unknown-plaintext exclusion. Legal entries without gate are leads only and receive no postcrib decode or language score.',packet_sha256=PACKET_SHA,raw_source=str(ROOT.with_name('NoitaEyePuzzle')/'generated/kt1110/sweep/Eye.json'),raw_reads=1,framing='933/959nine independent reset bodies in frozen order, lengths98/102/117/101/136/123/118/119/113.',rung=151,shape=SHAPES[151],entries_each=9360,null_seeds=list(range(1142300000,1142300004)),null_law=pin(ROOT/'scripts/m86_1084_nulls.py'),null_detector=pin(ROOT/'scripts/rt1065_native.cpp'),scorer=pin(ROOT/'results/free_select_1076_20261105/SCORER1076.json'),selector=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),budget=dict(batch_seconds=1800,decoder_nodes=200000,decoder_seconds=20,max_outputs=64),order='Committeddesign order,mechanical ascending; each9360real entries then equal9360decoys. Strictnull crib cells checked identical; exact alias reuse evaluated for allfour rather than repeated numeric work.',sample_seed=1142060000,prior_exposure='All-nine public opening tree and mask, historical affine-domain deaths and crib menus already exposed. No prediction is claimed heldout. Arbitrary naming compatibility against these fixed guesses is unexamined in this run.'))
 checkpoint('FREEZE1142 whole design menu caps scorer null law and exclusion-only or gated scope')
def prepare():
 clock('stage4_import_before');pushed(R/'FREEZE1142.json');f=read(R/'FREEZE1142.json')
 for p in f['files']:assert sha(ROOT/p['path'] if not Path(p['path']).is_absolute() else p['path'])==p['sha256'],'FREEZE_PIN'
 assert not (R/'EYE_IMPORT_STARTED1142.json').exists(),'SOLE_IMPORT'
 write(R/'EYE_IMPORT_STARTED1142.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze=pin(R/'FREEZE1142.json'),allowed_reads=1))
 raw=Path(f['raw_source']).read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA;ct=json.loads(raw)['ciphertext'];assert list(map(len,ct))==L and all(lcp(ct[i],ct[j])==v for i,j,v in TREE);assert len(set(sum(ct,[])))==83;assert not any(a==b for r in ct for a,b in zip(r,r[1:]));write(G/'eye/parent.json',dict(ciphertext=ct));prepare_nulls();nulls=[]
 for i,seed in enumerate(f['null_seeds']):
  child,cert=strict_null(ct,seed);assert all(child[b][:h]==ct[b][:h] for b,h in enumerate(SHAPES[151]));p=G/f'eye/null{i}.json';write(p,dict(ciphertext=child,certificate=cert));nulls.append(dict(seed=seed,packet=pin(p),crib_projection_identical=True,changed=cert['changes']))
 write(R/'EYE_INPUT_SEAL1142.json',dict(raw_imports=1,raw_hashes=1,parent=pin(G/'eye/parent.json'),nulls=nulls,null_alias_proof='Every supplied crib row ends at or before its longest shared prefix, while the1084null locks that prefix and its split character; E1/W1first49alsofixed. Directcellcomparison verifies all151cells in allfourchildren. The exact partial injection decision is a function only of those cells and the frozen public plaintext path.'))
 clock('stage4_inputs_sealed');checkpoint('stage4 sole Eye import and four strict-null projections sealed')
 return ct
def run():
 f=read(R/'FREEZE1142.json');ct=prepare();ss=read(G/'scheduled_settings.json');menu={kind:read(G/f'menus/{kind}.json') for kind in ['real','decoy']};clock('stage4_batch_before',settings=len(ss));rows,receipt=run_batch(ss,ct,menu,'eyes',1800);bydesign={};groups={};legal=[]
 for s,row in zip(ss,rows):
  d=s['design'];group=d['group'];counts={kind:sum((index<9360)==(kind=='real') for index,names in row['legal']) for kind in ['real','decoy']};entry=bydesign.setdefault(d['id'],dict(design=d['id'],group=group,settings=0,real=0,decoy=0,real_trials=0,decoy_trials=0,null_real=0,null_decoy=0,null_trials=0,per_setting=[]));entry['settings']+=1
  for kind in ['real','decoy']:entry[kind]+=counts[kind];entry[kind+'_trials']+=9360;entry['null_'+kind]+=4*counts[kind]
  entry['null_trials']+=4*18720;entry['per_setting'].append(dict(k=s['mechanical'],real=counts['real'],decoy=counts['decoy'],seconds=row['seconds']))
  g=groups.setdefault(group,dict(designs=set(),settings=0,real=0,decoy=0,real_trials=0,decoy_trials=0,null_real=0,null_decoy=0,null_trials=0));g['designs'].add(d['id']);g['settings']+=1
  for k in ['real','decoy']:g[k]+=counts[k];g[k+'_trials']+=9360;g['null_'+k]+=4*counts[k]
  g['null_trials']+=4*18720
  for index,names in row['legal']:legal.append(dict(design=d['id'],mechanical=s['mechanical'],kind='real' if index<9360 else 'decoy',entry=index%9360,named_origins=names))
 for g in groups.values():g['designs']=len(g['designs']);g['null_rate']=(g['null_real']+g['null_decoy'])/g['null_trials']
 write(G/'eye/per_design.json',list(bydesign.values()));write(G/'eye/legal_entries.json',legal)
 # Without a gate the explicit task authorizes the exact crib screen only.
 decoded=[]
 if f['gate_passed']:
  from cx1142_language import score,features
  for lead in legal:
   if lead['kind']!='real':continue
   s=next(s for s in ss if s['design']['id']==lead['design'] and s['mechanical']==lead['mechanical']);m=Machine(s['design'],s['mechanical']);crib=menu['real'][lead['entry']]['crib'];r,rec=call('SOLVE',m,ct=ct,crib=crib,label=f'Eye_{lead["design"]}_{lead["mechanical"]}_{lead["entry"]}',cap=200000,seconds=20,maxout=64);reviews=[]
   for o in r['outputs']:
    feat=features(o['plaintext']);reviews.append(dict(score=score(o['plaintext']),features=feat))
    if feat['accepted_v3']:
     alert=dict(lead=lead,naming=o['naming'],plaintext=[''.join(ABC[a] for a in rr) for rr in o['plaintext']],features=feat,receipt=rec);write(R/'ALERT1142.json',alert);print('ALERT1142',json.dumps(alert),flush=True)
   decoded.append(dict(lead=lead,status=r['status'],reviews=reviews,receipt=rec))
 remainder=ss[len(rows):];write(G/'eye/remainder.json',remainder)
 result=dict(status='COMPLETE_FROZEN_MENU' if len(rows)==len(ss) and f['mode']=='WHOLE_FROZEN_MENU' else 'PARTIAL_PRICED_SCREEN',designs_finished=len(bydesign),settings_finished=len(rows),all_settings=f['all_settings'],per_family=groups,per_design=pin(G/'eye/per_design.json'),legal_entries=pin(G/'eye/legal_entries.json'),legal_real=sum(g['real'] for g in groups.values()),legal_decoy=sum(g['decoy'] for g in groups.values()),null_exact_alias_calls=4*len(rows)*18720,original_imports=1,gate_passed=f['gate_passed'],decoded=decoded,readable=(R/'ALERT1142.json').exists(),receipt=receipt,remainder=pin(G/'eye/remainder.json'),unrun_settings=f['all_settings']-len(rows),scope=f['screen_scope'])
 write(R/'EYE1142.json',result)
 if result['unrun_settings']:
  completed={(s['design']['id'],s['mechanical']) for s in ss[:len(rows)]};allss=settings(read(R/'DETERMINISM1142.json')['designs']);remain=[s for s in allss if (s['design']['id'],s['mechanical']) not in completed];write(G/'eye/full_remainder.json',remain);write(R/'REQUEST_DRAFT_1142_READY.json',dict(status='READY_FOR_LANE3_RANKING_NOT_LAUNCHED',remaining_settings=len(remain),remainder=pin(G/'eye/full_remainder.json'),freeze=pin(R/'FREEZE1142.json'),price=pin(R/'PRICE1142.json'),measured_seconds=receipt['seconds'],forecast_seconds=2*receipt['seconds']/max(1,len(rows))*len(remain),resume='Use frozen cached parent and menus, identicalnativebinary/modelconfig, only listed unrun settings; checkpoint fifteenminutes; one worker/thread. No new Eye import.',rank_against='1059tail; no automatic launch authority inferred beyond this bounded task.'))
 clock('stage4_complete',settings=len(rows),real=result['legal_real'],decoy=result['legal_decoy'],readable=result['readable']);checkpoint('stage4 frozen all-naming Eye crib census and exact null-alias results')
if __name__=='__main__':dict(freeze=freeze,run=run)[sys.argv[1]]()
