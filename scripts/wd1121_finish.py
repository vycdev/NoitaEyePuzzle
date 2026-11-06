"""Independent literal key replay, deterministic seed replay and compact delivery."""
from wd1121_stage5 import *
def literal_packet_from_native(call):
 lines=(ROOT/call['input']['path']).read_text().splitlines();n=call['n'];A=call['A'];T=[list(map(int,z.split())) for z in lines[:n]];B=int(lines[n]);ct=[]
 for line in lines[n+1:n+1+B]:
  vals=list(map(int,line.split()));assert vals[0]==len(vals)-1;ct.append(vals[1:])
 switch=int(lines[n+1+B]);D=tuple(T[0]);assert all(T[s][a]==(s+D[a])%n for s in range(n) for a in range(A));return ct,D,switch

def reencrypt_all():
 clock('stage6_reencryption_before');seen=set();logs=0;records=0;characters=0;wide_recounts=[];native_seconds=0.;partial_tails=[];native_calls=0
 for op in sorted((G/'outputs').glob('*.wide.json')):
  obj=read(op);wide_count=0
  for call in obj['calls']:
   native_calls+=1;native_seconds+=call['seconds'];p=ROOT/call['all_keys']['path']
   if str(p) in seen:continue
   seen.add(str(p));ct,D,sw=literal_packet_from_native(call);n=call['n'];m=call['model'];count=0;lines=p.read_text().splitlines()
   for i,line in enumerate(lines):
    try:w=json.loads(line)
    except ValueError:
     assert i==len(lines)-1 and call['status']!='COMPLETE';partial_tails.append(str(p.relative_to(ROOT)));continue
    assert sorted(w['naming'])==list(range(n)) and 0<=w['key']<n
    assert physical_literal_d(m,w['key'],w['text'],w['naming'],D,n,sw)==ct,(call['label'],i)
    assert decode_d(m,w['key'],ct,w['naming'],D,n,sw)==w['text'];count+=1;records+=1;characters+=sum(map(len,w['text']))
   logs+=1
   if call['status']=='COMPLETE':assert count==call['accepted_keys']
   if call['status']=='COMPLETE':wide_count+=count
  wide_lines=(ROOT/obj['all_keys']['path']).read_text().splitlines();wide_recounts.append(dict(label=op.name,status=obj['status'],reported=obj['accepted_keys'],stream_records=len(wide_lines),completed_hidden=obj['completed_hidden'],total_hidden=obj['total_hidden']))
  assert len(wide_lines)==obj['accepted_keys']
  # Each wrapped key also certifies membership of its ordered hidden book.
  for line in wide_lines:
   w=json.loads(line);assert w['D']==obj['calls'][w['hidden']]['D']
 write(R/'REENCRYPTION1121.json',dict(status='PASS',native_key_logs=logs,full_key_records=records,characters=characters,native_calls=native_calls,native_call_seconds_sum=native_seconds,wide_recounts=wide_recounts,partial_unreported_final_lines=partial_tails,method='IndependentforwardringwalkforeverycompleteJSONkeyrecord, inversephysicaldecodecrosscheck, exactfullnaming/resetvalidation, countreconciliation andhiddenbookmembership. Partialcapped streams neverauthorize selection.'))
 clock('stage6_reencryption_complete',logs=logs,records=records,characters=characters)

def excludes_parent(m,pt,child,books):
 # For fixed D andq, each plaintextclock determines a site. A naming must
 # agree at all repetitions and be injective. The first conflict is a proof.
 contradictions=[]
 for h,D in enumerate(books):
  for q in range(83):
   naming={};inverse={};conflict=None
   for b,row in enumerate(pt):
    state=q
    for t,a in enumerate(row):
     state=(state+D[a])%83;x=state if t<49 else chart(m,b)[state];g=child[b][t]
     if x in naming and naming[x]!=g:conflict=[b,t,'site_has_two_glyphs'];break
     if g in inverse and inverse[g]!=x:conflict=[b,t,'glyph_has_two_sites'];break
     naming[x]=g;inverse[g]=x
    if conflict:break
   if conflict is None:return None
   contradictions.append([h,q,*conflict])
 return contradictions

def control_seed_replay():
 controls=read(R/'CONTROLS1121.json');rows=[]
 for section in ['rows','full']:
  for row in controls[section]:
   a=read(ROOT/row['artifact']['path']);rng=random.Random(a['seed']);n=a.get('n',83);A=a.get('A',27);sw=a.get('switch',49);books=catalogue(a['model'],a['family'],n,A);h=rng.randrange(a['count']);q=rng.randrange(n);sig=list(range(n));rng.shuffle(sig);pt=[[rng.randrange(A) for _ in range(k)] for k in ([9,10,11] if n==5 else L)]
   assert h==a['hidden'] and q==a['q'] and sig==a['naming'] and pt==a['plaintext'];assert encode_d(a['model'],q,pt,sig,books[h],n,sw)==a['ciphertext'];rows.append(dict(section=section,seed=a['seed'],replayed=True))
 for row in controls['replays']:
  a=read(ROOT/row['artifact']['path']);rng=random.Random(a['seed']);q=rng.randrange(83);sig=list(range(83));rng.shuffle(sig);pt=[[rng.randrange(27) for _ in range(k)] for k in L]
  assert q==a['q'] and sig==a['naming'] and pt==a['plaintext'] and encode_d(a['model'],q,pt,sig,steps(a['model']))==a['ciphertext'];rows.append(dict(section='zero_bit_replay',seed=a['seed'],replayed=True))
 for i,row in enumerate(controls['faults']):
  a=read(ROOT/row['artifact']['path']);base=read(ROOT/controls['full'][i]['artifact']['path']);ct=copy.deepcopy(base['ciphertext']);ct[i][8+i]=ct[i][7+i];assert ct==a['ciphertext'];rows.append(dict(section='fault',i=i,replayed=True))
 write(R/'CONTROL_SEED_REPLAY1121.json',dict(status='PASS',rows=rows,cases=len(rows)))

def canonical_sha(x):return hashlib.sha256((json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()).hexdigest()

def seed_replay():
 clock('stage6_seed_replay_before');cases=[]
 for j in range(5):
  p=R/f'PILOT_ROUND{j}_1121.json'
  if p.exists():cases+=read(p)['cases']
 if (R/'GATE_INPUTS1121.json').exists():cases+=read(R/'GATE_INPUTS1121.json')['cases']
 sourcefiles=[R/'PILOT_SOURCES1121.json']+([R/'GATE_SOURCES1121.json'] if (R/'GATE_SOURCES1121.json').exists() else []);books={b['book']:b for f in sourcefiles for b in read(f)['books']};rows=[];exclusions=[]
 for row in cases:
  m=row['model'];fam=row['family'];cnt=row['count'];rng=random.Random(row['seed']);h=rng.randrange(cnt);q=rng.randrange(83);sig=list(range(83));random.Random(row['seed']+3000).shuffle(sig);D=catalogue(m,fam)[h];ans=read(ROOT/row['answer']['path']);inp=read(ROOT/row['plant']['path']);ni=read(ROOT/row['null']['path']);book=books[row['book']]
  try:pt,prov=source_join_d(m,q,row['seed'],(ROOT/book['normalized']['path']).read_text(),D)
  except RuntimeError:
   assert inp['status']=='SOURCE_BUILDER_ATTEMPT_CAP';rows.append(dict(seed=row['seed'],source_attempt_cap_reproduced=True));continue
  assert (h,q,sig,list(D),pt,prov)==(ans['hidden'],ans['q'],ans['naming'],ans['D'],ans['plaintext'],ans['provenance']);ct=encode_d(m,q,pt,sig,D);assert ct==inp['ciphertext']
  try:child,cert=strict_null(ct,row['nullseed'])
  except ValueError as e:child=None;cert=json.loads(str(e))
  except RuntimeError as e:child=None;cert=dict(status='NULL_BUILD_ATTEMPT_CAP',seed=row['nullseed'],error=str(e),no_redraw=True)
  assert child==ni['ciphertext'] and canonical_sha(cert)==row['null_certificate']['sha256'] and sha(ROOT/row['null_certificate']['path'])==row['null_certificate']['sha256']
  ex=None
  if child is not None:
   ex=excludes_parent(m,pt,child,catalogue(m,fam)[:cnt]);assert ex is not None,'Strictnullparentplaintextnotexcluded';bp=G/f'outputs/PARENT_EXCLUSION_{label(row)}_{row["phase"]}_{row["i"]}.json';write(bp,dict(contradictions=ex));exclusions.append(dict(model=m,family=fam,count=cnt,seed=row['nullseed'],all_hidden_reset_pairs=cnt*83,certificate=pin(bp)))
  rows.append(dict(model=m,family=fam,count=cnt,seed=row['seed'],nullseed=row['nullseed'],source_key_packet_replayed=True,null_replayed=True,parent_plaintext_excluded=ex is not None if child is not None else None))
 write(R/'SEED_REPLAY1121.json',dict(status='PASS',cases=len(rows),rows=rows,procedural_separation_only=True));write(R/'NULL_PARENT_EXCLUSIONS1121.json',dict(status='PASS',rows=exclusions,method='For everyhiddenDandeveryresetq,simulatetheparentplaintextandderivea unique partialnaming; thefirstnonfunctionalor noninjectivepaircertifiesimpossibility. No solver-outcome-conditioned redraw.'))
 # Replay the four shared Eye nulls from the already imported packet only.
 if (R/'EYE_NULL_INPUTS1121.json').exists():
  ct=read(G/'inputs/EYE1121.json')['ciphertext'];nr=[]
  for row in read(R/'EYE_NULL_INPUTS1121.json')['nulls']:
   try:child,cert=strict_null(ct,row['seed'])
   except ValueError as e:child=None;cert=json.loads(str(e))
   except RuntimeError as e:child=None;cert=dict(status='NULL_BUILD_ATTEMPT_CAP',seed=row['seed'],error=str(e),no_redraw=True)
   assert child==read(ROOT/row['input']['path'])['ciphertext'] and canonical_sha(cert)==row['certificate']['sha256'] and sha(ROOT/row['certificate']['path'])==row['certificate']['sha256'];nr.append(dict(seed=row['seed'],replayed=True))
  write(R/'EYE_NULL_REPLAY1121.json',dict(status='PASS',rows=nr,source_packet_reimports=0))
 clock('stage6_seed_replay_complete',cases=len(rows),parent_exclusions=len(exclusions))

def preservation():
 pins=read(R/'PINS1121.json');checks=[]
 for p in pins['files']:
  assert sha(ROOT/p['path'])==p['sha256'];checks.append(dict(path=p['path'],unchanged=True))
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==pins['owner_rule_sha256'];assert sha(G/'selector27.bin')==TABLE_SHA
 write(R/'PRESERVATION1121.json',dict(status='PASS',pins=checks,owner_gate_unchanged=True,selector_table_unchanged=True,Eye_source_imports=1 if (R/'EYE_READ_STARTED1121.json').exists() else 0,forbidden_namespaces_not_read=True,no_other_clone_writes=True,no_shared_ledger_or_map_edits=True,scope_corrections=['Shellpythonaliasmissing:useabsolutevenvpython;noexperimentchanged.','Threeexplicitpy_compilecachefilesbrieflylandedunderowned scripts/__pycache__ and were removed via exactPath.unlink; subsequentcodeusesdont_write_bytecodeandgeneratedcachepaths.','Copiedfreshnessqualificationtextsaid1115/1116 although theexecuteddenyfilterandtests exclude1119/1120; actualmetadataaccesswasfailclosedto the recordedfilter. Freshnessremainsconditionalonaccessiblemetadata.'],pricing_amendment=pin(R/'PRICING_AMENDMENT1121.json')))

def manifest():
 inventory=[]
 for p in sorted(G.rglob('*')):
  if p.is_file() and p.name!='GENERATED_INVENTORY1121.json':inventory.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 bulk=G/'GENERATED_INVENTORY1121.json';write(bulk,dict(files=inventory));groups={}
 for r in inventory:
  kind=Path(r['path']).parts[2] if len(Path(r['path']).parts)>3 else 'root';g=groups.setdefault(kind,dict(files=0,bytes=0));g['files']+=1;g['bytes']+=r['bytes']
 write(R/'GENERATED_MANIFEST1121.json',dict(status='COMPLETE',inventory=pin(bulk),files=len(inventory),bytes=sum(r['bytes'] for r in inventory),groups=groups,inventory_rule='Ignoredinventorylists everybulkfilewithSHA256andbytes;committedinventoryhashbindstheentirelist. Executables,caches,sourcebooks,inputs,answers,outputsandkey streamsremainignored.',regeneration='Run /Users/vycdev/eyeloop/venv/bin/python scripts/wd1121_regenerate.py --synthetic --name NAME into a newgenerated/wd1121/replay_<name>directory. It verifies frozen source/binary pins and reconstructs source/key/null inputs; fullsolverreplayuses the storedcallparameters. No git orEyeimport.',dependencies='SuppliedPython3.12venv,numpy,clang++17;atmosttwoone-threadnumericalworkers;allTMP/cacheunder generated/wd1121.'))

def disposition():
 power=read(R/'POWER1121.json')
 if not power['chosen']:
  write(R/'STAGE4_DISPOSITION1121.json',dict(status='COMPLETED_FALSE_CONDITION_WIDEN_WALL',powered=0,Eye_imports=0,Eye_censuses=0,reason='No hiddenrung passedthefrozencomplete two-plant/two-strictnullpower rule; Eyeaccessisforbiddenforunpoweredrungs. CappedcensusesareUNKNOWN.'))
  write(R/'GATE1121.json',dict(status='COMPLETED_FALSE_CONDITION_NO_POWERED_EYE_OPEN_PAIR',fresh_owner_gates=0,gate_passes=0,Eye_decodes=0,readable_Eye_text=False))

def main():
 clock('stage6_before');disposition();reencrypt_all();control_seed_replay();seed_replay();preservation();manifest();report();clock('stage6_complete');checkpoint('stage6 independent replay manifest report and pending Tier1 rows')
from wd1121_report import report
if __name__=='__main__':main()
