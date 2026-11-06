"""Fail-closed administrative freshness, pinned menus, closed ledger handoffs."""
from cb1129_common import *
STEPS={1004,*range(1006,1130)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','fs1124','free_select_1124','dr1128','derive2_1128','m93_1126','marathon93','/generated/','/raw/','/truth/','/answers/']
TAGS=['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION','FRESHNESS','MODELS','FREEZE','PROTOCOL','PINS','SELECTOR','SCORER']
def allowed(p):
 return len(Path(p).parts)==3 and not any(v in p.lower() for v in DENY) and not re.search(r'(?<!\d)(1124|1126|1128)(?!\d)',p) and bool(re.search('|'.join(TAGS),Path(p).name,re.I)) and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I) and any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p) for n in STEPS)
def audit():
 node=next(n for n in ast.parse((ROOT/'scripts/nt1113_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='audit')
 assert len([n for n in ast.walk(node) if isinstance(n,ast.Assert) and 'allowed' in ast.unparse(n.test)])==2
 ns=dict(globals());exec(compile(ast.Module(body=[node],type_ignores=[]),'asserted_metadata1129','exec'),ns);return ns['audit']()
def fold():
 raw=(ROOT/'notes/IDEAS.md').read_bytes();rows=[];deferred=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  rel=str(p.relative_to(ROOT));step=int(re.search(r'step(\d+)',p.name)[1])
  if step in [1128]:deferred.append(dict(path=rel,reason='Running; payload unread'));continue
  log=subprocess.check_output(['git','log','origin/main','--format=%H %s','--grep='+str(step)],text=True)
  closes=[s for s in log.splitlines() if re.search(r'final.*(close|deliver|report|audit)|closeout|handoff|closing',s,re.I)]
  if not closes:deferred.append(dict(path=rel,reason='No final close commit on origin/main; unread'));continue
  try:blob=subprocess.check_output(['git','show','origin/main:'+rel],stderr=subprocess.DEVNULL)
  except subprocess.CalledProcessError:continue
  save=G/'ledger_fold'/p.name;save.parent.mkdir(parents=True,exist_ok=True);save.write_bytes(blob)
  if blob not in raw:raw+=b'\n\n'+blob
  rows.append(dict(path=rel,final_close_commit=closes[0].split()[0],pin=pin(save)));p.unlink()
 summary=('## November 6, 2026 — CRIBBATCH2 step 1129\n\nWe are repairing the timing and short-opening cost of a batch puzzle search. The new replay contract separates unfinished searches from contradictory answers. Synthetic checks and a fresh recovery gate must pass before any Eye input is opened. The frozen menu contains 5,520 opening guesses, with 25 already tried. Finished parallel reports are being folded into this shared record while the running task remains deferred.\n\n')
 (ROOT/'notes/IDEAS.md').write_bytes(summary.encode()+raw)
 write(R/'LEDGER_FOLD1129.json',dict(rows=rows,deferred=deferred,already_folded=[1122,1125],origin_main=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()));return rows

def main():
 clock('stage0_before');tests={'results/foo/generated/BOOKS1100.json':False,'results/foo/RESERVATIONS1124.json':False,'results/marathon93_1126_20261106/PINS1126.json':False,'results/tolerant_bound_1006/RESERVATIONS1006.json':False,'results/cribshare_1122_20261106/RESERVATIONS1122.json':True,'results/derive2_1128_20261106/RESERVATIONS1128.json':False,'results/foo/BOOKS1129.json':True};assert all(allowed(p)==v for p,v in tests.items());inv=audit();assert all(allowed(r['path']) for r in read(G/'freshness_inventory.json')['files'])
 catalog=[];cp=[]
 for off in [2601,2626,2651,2676]:
  url=f'https://www.gutenberg.org/ebooks/search/?query=l.english&sort_order=downloads&start_index={off}';p=G/f'catalogue_{off}.html';p.write_bytes(urllib.request.urlopen(url,timeout=25).read());catalog+=list(map(int,re.findall(r'/ebooks/(\d+)',p.read_text())));cp.append(dict(url=url,pin=pin(p)))
 chosen=sorted(set(catalog)-set(inv['ids']));assert len(chosen)>=8
 write(R/'RESERVATIONS1129.json',dict(status='RESERVED_BEFORE_SOURCE_CONTENT',reserved_ids=chosen,used_ids=[],books=[dict(book=b,role='fresh_gate_candidate') for b in chosen],required_steps=sorted(STEPS),audit={k:v for k,v in inv.items() if k not in ['ids','hashes']},filter_tests=tests,asserted_guards=2,catalogues=cp,excluded_running_steps=[1128,1126],protected_namespaces_unread=['fs1124','m93_1126','dr1128'],qualification='Fresh against accessible allowed administrative descriptors; missing/excluded reservations limit the claim. No source content yet.'))
 prior=ROOT/'results/cribshare_1122_20261106';members=read(prior/'MEMBERS1122.json');assert len(members)==40;write(R/'MEMBERS1129.json',members)
 menus=read(prior/'MENUS1122.json');mr=menus['rows'][0];rows=[]
 for kind in ['real','decoy']:
  p=ROOT.with_name('NoitaEyePuzzle-lane2')/mr[kind]['path'];assert sha(p)==mr[kind]['sha256'];target=G/f'menus/{kind}.json';target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(p.read_bytes());rows.append(dict(kind=kind,original=dict(**mr[kind]),local=pin(target)))
 write(R/'MENUS1129.json',dict(rung=151,shape=SHAPE,rows=rows,order=mr['order'],law='Exact inherited1089 positional projection, first occurrence, equal source-only decoys; no reranking.'))
 files=['AGENTS.md','scripts/cb1127_native.cpp','scripts/cb1127_runner.py','results/cribbatch_1127_20261106/PINS1127.json','results/cribbatch_1127_20261106/SOUNDNESS1127.md','notes/KTIER_20261106.md','notes/KSHARE2_20261106.md','notes/CRIBSHARE_20261106.md','notes/CRIBDECK_20261106.md','scripts/kt1110_independent.py','scripts/cs1122_sources.py','scripts/pc1118_builder.py','scripts/m86_1084_nulls.py','scripts/rt1065_native.cpp','scripts/rt1065_screen.py','scripts/fs1076_selector.py','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','scripts/cd1089_menus.py','scripts/cd1089_sources.py','scripts/cd1089_source.py','results/ktier_1110_20261106/KTIER1110.json','results/free_select_1076_20261105/SELECTOR1076.json','results/free_select_1076_20261105/SCORER1076.json','results/cribdeck_1089_20261106/MENU_PROJECTIONS1089.json','results/cribdeck_1089_20261106/DECOY_PREPARATION1089.json']
 files += [str((prior/n).relative_to(ROOT)) for n in ['SOUNDNESS1122.md','FREEZE1122.json','MENUS1122.json','EYE1122.json','GATE1122.json','PILOT1122.json','REQUEST_DRAFT_1122_READY.json']]
 old=read(prior/'PINS1122.json');write(R/'PINS1129.json',dict(start_utc=START.isoformat(),hard_limit_seconds=12600,worker_threads=1,stage_deadlines_seconds=[900,4200,6000,7500,11700,12600],files=[pin(p) for p in files],packet_sha256_metadata_only=old['packet_sha256_metadata_only'],owner_gate=old['owner_gate'],owner_gate_sha256=old['owner_gate_sha256'],readability_rule_sha256=old['readability_rule_sha256'],Eye_reads=0,Eye_hashes=0,excluded=DENY))
 old1127=read(ROOT/'results/cribbatch_1127_20261106/PINS1127.json');assert all(sha(ROOT/x['path'])==x['sha256'] for x in old1127['files']);write(R/'HISTORICAL_PIN_CHECK1129.json',dict(passed=True,files=len(old1127['files']),Eye_packet_read=False));folds=fold();(ROOT/'notes/CRIBBATCH2_20261106.md').write_text('# CRIBBATCH — step 1129\n\nStart2026-11-06T14:34:24Z; hard12600measured awake seconds; one worker thread. Stage0 pins and fresh book reservations complete before source content. No Eye read or hash. Independent batch engine and gate precede any actual-input run.\n')
 subprocess.run([sys.executable,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
 clock('stage0_complete',observations=inv['observations'],reserved=len(chosen),folded=[r['path'] for r in folds]);checkpoint('stage0 pins fail-closed reservations and ledger',extra=['notes/IDEAS.md','research-map.html',*[r['path'] for r in folds]])
if __name__=='__main__':main()
