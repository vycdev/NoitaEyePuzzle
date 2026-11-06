"""Fail-closed administrative freshness, pinned menus, closed ledger handoffs."""
from cf1132_common import *
STEPS={1004,*range(1006,1133)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','rj1130','rejoin93','m94_1131','marathon94','/generated/','/raw/','/truth/','/answers/']
TAGS=['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION','FRESHNESS','MODELS','FREEZE','PROTOCOL','PINS','SELECTOR','SCORER']
def allowed(p):
 return len(Path(p).parts)==3 and not any(v in p.lower() for v in DENY) and not re.search(r'(?<!\d)(1130|1131)(?!\d)',p) and bool(re.search('|'.join(TAGS),Path(p).name,re.I)) and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I) and any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p) for n in STEPS)
def audit():
 node=next(n for n in ast.parse((ROOT/'scripts/nt1113_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='audit')
 assert len([n for n in ast.walk(node) if isinstance(n,ast.Assert) and 'allowed' in ast.unparse(n.test)])==2
 ns=dict(globals());exec(compile(ast.Module(body=[node],type_ignores=[]),'asserted_metadata1129','exec'),ns);return ns['audit']()
def fold(label='initial'):
 raw=(ROOT/'notes/IDEAS.md').read_bytes();rows=[];deferred=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  rel=str(p.relative_to(ROOT));step=int(re.search(r'step(\d+)',p.name)[1])
  log=subprocess.check_output(['git','log','origin/main','--format=%H %s','--grep='+str(step)],text=True)
  closes=[s for s in log.splitlines() if re.search(r'final.*(close|deliver|report|audit|verification)|closeout|handoff|closing',s,re.I)]
  if not closes:deferred.append(dict(path=rel,reason='No final close commit on origin/main; payload unread'));continue
  try:blob=subprocess.check_output(['git','show','origin/main:'+rel],stderr=subprocess.DEVNULL)
  except subprocess.CalledProcessError:continue
  save=G/('ledger_fold_'+label)/p.name;save.parent.mkdir(parents=True,exist_ok=True);save.write_bytes(blob)
  if blob not in raw:raw+=b'\n\n'+blob
  rows.append(dict(path=rel,final_close_commit=closes[0].split()[0],pin=pin(save)));p.unlink()
 if label=='initial':
  summary='## November 6, 2026 — CRIBFORM step 1132\n\nWe are testing new opening guesses shaped like forms with blanks. The guesses include three new writing perspectives and Finnish and Latin registers. A repaired puzzle search will first be measured and checked on artificial messages, including shorter supplied openings. A fresh recovery gate and a pushed settings freeze are required before opening the Eye packet. Finished parallel reports are added to this shared record while unfinished reports stay deferred.\n\n'
  raw=summary.encode()+raw
 (ROOT/'notes/IDEAS.md').write_bytes(raw)
 write(R/('LEDGER_FOLD_'+label.upper()+'1132.json'),dict(rows=rows,deferred=deferred,origin_main=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()));return rows

def main():
 clock('stage0_before')
 tests={'results/foo/generated/BOOKS1100.json':False,'results/tolerant_bound_1006/RESERVATIONS1006.json':False,'results/cl_census_anneal_1035/FREEZE1035.json':False,'results/rejoin93_1130_20261106/RESERVATIONS1130.json':False,'results/marathon94_1131_20261106/RESERVATIONS1131.json':False,'results/cribshare_1122_20261106/RESERVATIONS1122.json':True,'results/derive2_1128_20261106/RESERVATIONS1128.json':True,'results/foo/BOOKS1132.json':True}
 assert all(allowed(p)==v for p,v in tests.items());inv=audit();assert all(allowed(r['path']) for r in read(G/'freshness_inventory.json')['files'])
 catalog=[];cp=[]
 for off in [3001,3026,3051,3076,3101,3126,3151,3176]:
  url=f'https://www.gutenberg.org/ebooks/search/?query=l.english&sort_order=downloads&start_index={off}';p=G/f'catalogue_{off}.html';p.write_bytes(urllib.request.urlopen(url,timeout=25).read());catalog+=list(map(int,re.findall(r'/ebooks/(\d+)',p.read_text())));cp.append(dict(url=url,pin=pin(p)))
 chosen=sorted(set(catalog)-set(inv['ids']));assert len(chosen)>=12
 write(R/'RESERVATIONS1132.json',dict(status='RESERVED_BEFORE_SOURCE_CONTENT',reserved_ids=chosen,used_ids=[],books=[dict(book=b,role='metadata_qualified_prose_candidate') for b in chosen],required_steps=sorted(STEPS),audit={k:v for k,v in inv.items() if k not in ['ids','hashes']},filter_tests=tests,asserted_guards=2,catalogues=cp,excluded_running_steps=[1130,1131],protected_namespaces_unread=DENY,qualification='Fresh against accessible allowed administrative descriptors only; missing/excluded reservations limit the claim. No source content yet. Metadata qualification selects prose fiction before content. Distinct role books: first4qualified decoys, next4pilot, next4gate.'))
 prior=ROOT/'results/cribbatch2_1129_20261106';members=read(prior/'MEMBERS1129.json');assert len(members)==40;write(R/'MEMBERS1132.json',members)
 menus=read(prior/'MENUS1129.json');old=next(r for r in menus['rows'] if r['kind']=='real')['local'];assert sha(ROOT/old['path'])==old['sha256'];assert len(read(ROOT/old['path']))==5520
 files=['AGENTS.md','scripts/cb1129_native.cpp','scripts/cb1129_runner.py','scripts/cb1129_common.py','scripts/cb1129_sources.py','scripts/cb1129_language.py','scripts/cb1127_native.cpp','scripts/cb1127_runner.py','results/cribbatch_1127_20261106/SOUNDNESS1127.md','scripts/cs1122_sources.py','scripts/ks1119_sources.py','scripts/kt1110_independent.py','scripts/cd1089_menus.py','scripts/cd1089_source.py','scripts/rt1065_controls.py','scripts/m86_1084_nulls.py','scripts/rt1065_native.cpp','scripts/rt1065_screen.py','scripts/fs1076_selector.py','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','notes/KTIER_20261106.md','notes/KSHARE2_20261106.md','notes/CRIBSHARE_20261106.md','notes/CRIBDECK_20261106.md','notes/CRIBBATCH2_20261106.md','results/ktier_1110_20261106/KTIER1110.json','results/free_select_1076_20261105/SELECTOR1076.json','results/free_select_1076_20261105/SCORER1076.json','results/cribdeck_1089_20261106/MENU_PROJECTIONS1089.json','results/cribdeck_1089_20261106/DECOY_PREPARATION1089.json']
 files += [str((prior/n).relative_to(ROOT)) for n in ['FREEZE1129.json','SOUNDNESS1129.md','MENUS1129.json','EYE1129.json','REPLAY1129.json','GATE1129.json','PRICE1129.json']]
 pinold=read(prior/'PINS1129.json');freeze=read(prior/'FREEZE1129.json');assert sha(ROOT/freeze['runner']['path'])==freeze['runner']['sha256'];assert sha(ROOT/freeze['binary']['path'])==freeze['binary']['sha256']
 write(R/'PINS1132.json',dict(start_utc=START.isoformat(),hard_limit_seconds=12600,worker_threads=1,stage_deadlines_seconds=[900,3600,6000,7500,11700,12600],files=[pin(p) for p in files],runner=freeze['runner'],adapter=freeze['adapter'],binary=freeze['binary'],tried1089_entries=old,packet_sha256_metadata_only=pinold['packet_sha256_metadata_only'],framing='933/959; nine reset bodies,83glyphs; body ordering inherited1129, metadata only',owner_gate=pinold['owner_gate'],owner_gate_sha256=pinold['owner_gate_sha256'],readability_rule_sha256=pinold['readability_rule_sha256'],Eye_reads=0,Eye_hashes=0,owned_paths=['scripts/cf1132_*','generated/cf1132/','results/cribform_1132_20261106/','notes/CRIBFORM_20261106.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md only final on origin/main','research-map.html'],excluded=DENY))
 folds=fold();(ROOT/'notes/CRIBFORM_20261106.md').write_text('# CRIBFORM — step1132\n\nStart2026-11-06T15:25:40Z; hard12600measured awake seconds on this nonsleeping Mac; one worker thread. Stage0 pins and fail-closed reservations complete before source content. No Eye read or hash. New forms, synthetic price and52pilot, and a fresh151gate precede any actual-input run.\n')
 subprocess.run([sys.executable,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
 clock('stage0_complete',observations=inv['observations'],reserved=len(chosen),folded=[r['path'] for r in folds]);checkpoint('stage0 pins fail-closed reservations and final ledger fold',extra=['notes/IDEAS.md','research-map.html','generated/cf1132/.gitignore',*[r['path'] for r in folds]])
if __name__=='__main__':main()
