"""Conditional stage closeout, independent replay, receipts and delivery."""
from m91_1114_sources import *
def disposition(stage):
 clock(f'stage{stage}_before')
 assert read(R/'POWER1114.json')['POWERED']==[]
 if stage==3:
  write(R/'STAGE3_DISPOSITION1114.json',dict(status='CONDITIONAL_BRANCH_CLOSED_NO_POWERED_DESIGN',POWERED=[],FREEZE1114_created=False,Eye_packet_opened_or_hashed=False,Eye_consistent_key_census='NOT_RUN',Eye_parent_nulls='NOT_GENERATED',reason='Stage2required>=3/4qualified planted recoveries and sound passage equations. All three diagnostic designs fail; no Stage1survivor exists. The task forbids Stage3Eye access in this state. This is a completed false-condition branch, not a missing inverter or a time wall.'))
 else:
  write(R/'STAGE4_DISPOSITION1114.json',dict(status='CONDITIONAL_BRANCH_CLOSED_NO_EYE_CONSISTENT_DESIGN',fresh_owner_gates=0,Eye_decodes=0,REQUEST_DRAFT_1114_READY=False,reason='No Stage3Eye census is authorized or run. Therefore no design has Eye-consistent keys and no fresh member-hidden gate or Eye decode is authorized. No POWERED design exists for a long-job request.',owner_rule_unchanged=True))
 clock(f'stage{stage}_complete');checkpoint(f'stage{stage} close unqualified Eye branch without packet access')
def scope():
 write(R/'INPUT_SCOPE1114.json',dict(status='INITIAL_FILENAME_INVENTORY_SCOPE_FAIL',event='Opening discovery used rg --files notes results scripts data followed by a filename filter, and a repository-wide AGENTS.md filename lookup with scratch/generated exclusions, before narrowing to exact reference paths. These traversed results and data/raw filenames, contrary to the repository exact-path rule.',content_effect='Filename inventory only. No scratch search, protected fixture read/hash, nt1113/kt1110 output content, long-job copy content, queue generated content, raw Eye ciphertext or historical answer content was opened or hashed by those calls.',repair='Every subsequent scientific/source content access used explicit named references or owned paths. Book freshness content audit asserted allowed(path) before all blob access, rejected protected namespaces and recorded missing descriptors. The filename incident is retained and is not erased by the corrected audit.',qualification='No clean input-scope qualification or recovery-gate credit is claimed for this run. Synthetic numerical controls and the failed equation consumer remain labelled exploratory diagnostics. No Eye access occurred.'))
 write(R/'ENGINEERING1114.json',dict(python='The unqualified python command was absent from the login-shell PATH; all successful Python launches used /Users/vycdev/eyeloop/venv/bin/python explicitly.',native_adapter_repair=pin(R/'ADAPTER_REPAIR1114.json'),null_failure='Initial Graycase3null generation reached the unchanged10000attempt cap before the locked-double impossibility was identified. The rerun uses the same source/key/null seeds and records a proof, not a replacement child. First11child bytes replay deterministically.',controls_policy='Numerical disagreement at the chart-switch self-edge was fixed once and revalidated. Semantic detector/copy disagreement survived the one prospective trim4repair; this is CONTROL_FAIL/ISOINV_WALL, not a cipher exclusion.',stage1_scope='Exploratory fixed-catalogue draws preceded the textual proposal receipt. That timing is disclosed; no Stage1blindness is claimed. Stage2pilot inputs/settings were pushed before calls, and all selections pushed before answer grading.'))
def parse_call(row):
 n=row['n'];lines=(ROOT/row['input']['path']).read_text().splitlines();p=n;B=int(lines[p]);p+=1;ct=[]
 for _ in range(B):
  vals=list(map(int,lines[p].split()));p+=1;assert vals[0]==len(vals)-1;ct.append(vals[1:])
 return ct
def reported_keys():
 calls=[json.loads(z) for z in (G/'calls.jsonl').read_text().splitlines()];reported=0;characters=0;checks=[]
 for row in calls:
  obj=read(ROOT/row['output']['path']);ct=parse_call(row)
  for w in [*obj['witnesses'],*([obj['selected']] if obj.get('selected') else [])]:
   assert physical_literal(row['model'],w['key'],w['text'],w['naming'],row['n'],row['A'],row['switch'])==ct
   assert literal_decode(row['model'],w['key'],ct,w['naming'],row['n'],row['A'],row['switch'])==w['text']
   reported+=1;characters+=sum(map(len,ct))
  checks.append(dict(label=row['label'],status=obj['status'],keys=obj['accepted_keys'],reported=len(obj['witnesses'])+bool(obj.get('selected'))))
 for mi,m in enumerate(['CUBIC_JUMP','BITREVERSE_JUMP','GRAY_JUMP']):
  for case in range(8):
   x=read(G/f'controls/reduced_{m}_{case}.json');obj=read(G/f'outputs/reduced_cp_{m}_{case}.json')
   for w in [*obj['witnesses'],*([obj['selected']] if obj.get('selected') else [])]:
    assert physical_literal(m,w['key'],w['text'],w['naming'],x['n'],x['A'],x['switch'])==x['ciphertext'];reported+=1;characters+=sum(map(len,x['ciphertext']))
 if (G/'outputs/tiny_precheck.json').exists():
  source=next(row for row in calls if row['label']=='tiny_native_precheck');ct=parse_call(source);obj=read(G/'outputs/tiny_precheck.json')
  for w in [*obj['witnesses'],*([obj['selected']] if obj.get('selected') else [])]:
   assert physical_literal(source['model'],w['key'],w['text'],w['naming'],source['n'],source['A'],source['switch'])==ct;reported+=1;characters+=sum(map(len,ct))
 write(R/'REENCRYPTION1114.json',dict(status='PASS',native_calls=len(calls),reported_key_records_checked=reported,characters=characters,all_reported_keys_independently_reencrypted=True,checks=checks,scope='Every concrete key in every native/CPwitness list and every selected output, including old unblinded development controls. Census counts can exceed the eight retained full-size sample keys; unreported keys are not called independently replayed. Literal implementation shares fixed recipe tables but no production encoder/inverter logic.'))
def exclusion(model,truth,child):
 conflicts=[];D=steps(model)
 for q in range(83):
  bysite={};byglyph={};bad=None
  for b,row in enumerate(truth):
   z=q
   for t,a in enumerate(row):
    z=(z+D[a])%83;s=z if t<49 else chart(model,b)[z];g=child[b][t];here=[b,t,s,g]
    if s in bysite and bysite[s][3]!=g:bad=dict(reset=q,type='one_site_two_glyphs',facts=[bysite[s],here]);break
    if g in byglyph and byglyph[g][2]!=s:bad=dict(reset=q,type='one_glyph_two_sites',facts=[byglyph[g],here]);break
    bysite[s]=here;byglyph[g]=here
   if bad:break
  assert bad is not None,('PLANTED_TEXT_STILL_LEGAL',model,q)
  conflicts.append(bad)
 return conflicts
def replay():
 clock('stage5_replay_before');rows=[];nullproofs=[]
 for r in read(R/'PILOT1114.json')['cases']:
  ans=read(ROOT/r['answer']['path']);book=next(b for b in read(R/'PILOT_SOURCES1114.json')['books'] if b['book']==r['book']);corpus=(ROOT/book['normalized']['path']).read_text()
  q=random.Random(r['seed']).randrange(83);sig=list(range(83));random.Random(r['seed']+3000).shuffle(sig)
  pt,prov,copies=source_join(r['model'],q,r['seed'],corpus);ct=physical_literal(r['model'],q,pt,sig)
  assert q==ans['q'] and sig==ans['naming'] and pt==ans['plaintext'] and json.loads(json.dumps(prov))==ans['provenance'] and ct==read(ROOT/r['plant']['path'])['ciphertext']
  target=read(ROOT/r['null']['path'])['ciphertext']
  try:child,cert=strict_null(ct,r['nullseed'])
  except ValueError as e:child=None;cert=json.loads(str(e))
  assert child==target and json.loads(json.dumps(cert))==read(ROOT/r['null_certificate']['path'])
  if child is not None:nullproofs.append(dict(model=r['model'],case=r['i'],all83resets_excluded=exclusion(r['model'],pt,child)))
  rows.append(dict(model=r['model'],case=r['i'],seed=r['seed'],book=r['book'],source_key_and_null_replay=True,null_constructible=child is not None))
 write(R/'NULL_PLAINTEXT_EXCLUSIONS1114.json',dict(status='PASS_FOR_ALL11_CONSTRUCTIBLE_NULLS',rows=nullproofs,resets_excluded=83*len(nullproofs),scope='Independent fixed-plaintext naming contradiction for every reset, after sealing the children; no recovery-output conditioning or child redraw. Together with the complete zero-key physical censuses, this supplies the strict1084parent-text exclusion property. Graycase3has no null and receives no such claim.'))
 write(R/'SEED_REPLAY1114.json',dict(status='PASS',plants=12,characters=12*1027,constructible_nulls=11,infeasible_nulls=1,rows=rows))
 # Frozen readability/selector data were copied from exact public training paths.
 old=read(ROOT/'results/free_select_1076_20261105/SCORER1076.json');assert old['rule_sha256']==V3_SHA
 train=(G/'books/TRAIN11.txt').read_text();off=[sum(L[:i]) for i in range(9)];pt=[[ABC.index(c) for c in train[1000+o:1000+o+k]] for o,k in zip(off,L)]
 a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 and abs(a[k]-old['control'][k])<1e-7 for k in a)
 write(R/'LANGUAGE_REPLAY1114.json',dict(status='PASS',selector_table_sha256=sha(G/'selector27.bin'),A27_v3_table_sha256=sha(G/'lm27.npy'),scalar_and_vector_features=a,prior_control_exact_within=1e-7))
 clock('stage5_replay_complete')
def preservation():
 p=read(R/'PINS1114.json');changes=[]
 for f in p['files']:
  if sha(ROOT/f['path'])!=f['sha256']:changes.append(f['path'])
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==p['owner_rule_sha256'];assert not changes,changes
 write(R/'PRESERVATION1114.json',dict(status='PASS',original_pins=len(p['files']),owner_rule_unchanged=True,all_original_reference_pins_unchanged=True,original_call_outputs_preserved=True,shared_files_written_by_this_task=[],bulk_ignored=True,Eye_packet_not_opened_or_hashed=True,limitations='The initial filename inventory scope failure remains separately recorded; this preservation pass does not erase it.'))
def manifest():
 files=[]
 for p in sorted(G.rglob('*')):
  if not p.is_file() or any(v in p.relative_to(G).parts for v in ['cache','tmp']) or p.name=='.gitignore':continue
  files.append(pin(p))
 write(R/'GENERATED_MANIFEST1114.json',dict(files=files,count=len(files),bytes=sum(f['bytes'] for f in files),excluded=['cache/','tmp/'],regeneration=['PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/m91_1114_regenerate.py --full'],dependencies='Python3.12,numpy,ortools; clang++C++17; single worker/thread; no new installations. Public source URLs,bookIDs,seeds and normalized hashes are in PILOT_SOURCES1114 and RESERVATIONS1114. Historical source revisions in Git preserve the pre-repair engineering adapter. Regenerator reproduces corrected numerical science in a fresh ignored subdirectory, not the historical adapter bug; capped raw-CP counts can vary with elapsed-time scheduling.'))
def validate():
 clock('stage5_before');scope();reported_keys();replay();preservation();manifest();clock('stage5_checks_complete');checkpoint('stage5 independent key replay source/null recount and preservation receipts')
if __name__=='__main__':
 if sys.argv[1] in ['3','4']:disposition(int(sys.argv[1]))
 else:validate()
