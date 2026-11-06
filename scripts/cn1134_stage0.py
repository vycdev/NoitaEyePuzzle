"""Exact-path administrative discovery and pre-content reservations."""
from cn1134_common import *
STEPS={1004,*range(1006,1135)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','rj1130','rejoin93','em1133','edgemask','/generated/','/raw/','/truth/','/answers/']
TAGS=['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION','FRESHNESS','MODELS','FREEZE','PROTOCOL','PINS','SELECTOR','SCORER']
def allowed(p):
 return len(Path(p).parts)==3 and not any(v in p.lower() for v in DENY) and not re.search(r'(?<!\d)(1130|1133)(?!\d)',p) and bool(re.search('|'.join(TAGS),Path(p).name,re.I)) and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I) and any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p) for n in STEPS)
def audit():
 subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
 # The already-built administrative index provides exact names, not a broad
 # filesystem/Git glob. Filter before issuing any per-lane exact-path query.
 prior=read(ROOT/'generated/cf1132/freshness_inventory.json')
 candidates={r['path'] for r in prior['files'] if allowed(r['path'])}
 candidates.update('results/'+folder+'/'+name for folder,n in [('cribform_1132_20261106',1132),('marathon94_1131_20261106',1131)] for name in [f'RESERVATIONS{n}.json',f'PINS{n}.json',f'SOURCE_PLAN{n}.json',f'FREEZE{n}.json'])
 safe=sorted(p for p in candidates if allowed(p));assert all(allowed(p) for p in safe)
 ids={35414,49621,47634,75017};hashes=set();rows=[];heads=[];seen=set();coverage=set()
 def walk(x,key=''):
  if isinstance(x,dict):
   for k,v in x.items():walk(v,k.lower())
  elif isinstance(x,list):
   if any(v in key for v in ['book','used_ids','reserved_ids','source_ids','reserved_or_used','reserved_gate','candidate_ids','retired_used']):ids.update(int(v) for v in x if isinstance(v,(str,int)) and str(v).isdigit())
   for v in x:walk(v,key)
  elif isinstance(x,int) and key in ['book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id']:ids.add(x)
  elif isinstance(x,str):
   ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_|A30_)(\d{3,6})',x)));hashes.update(re.findall(r'\b[0-9a-f]{64}\b',x))
 for lane in range(1,16):
  root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}')
  if not (root/'.git').exists():continue
  for ref in (['HEAD','origin/main'] if lane in [1,2] else ['HEAD']):
   head=subprocess.check_output(['git','rev-parse',ref],cwd=root,text=True).strip();heads.append(dict(lane=lane,ref=ref,head=head))
   raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n' for p in safe).encode());pos=0
   for p in safe:
    assert allowed(p),'FAIL_CLOSED_BEFORE_CONTENT'
    end=raw.index(b'\n',pos);header=raw[pos:end];pos=end+1
    if header.endswith(b' missing'):continue
    size=int(header.split()[-1]);data=raw[pos:pos+size];pos+=size+1;h=hashlib.sha256(data).hexdigest();rows.append(dict(lane=lane,head=head,path=p,sha256=h,bytes=size));coverage.update(n for n in STEPS if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p))
    if h not in seen:
     seen.add(h)
     try:walk(json.loads(data))
     except ValueError:pass
 write(G/'freshness_inventory.json',dict(files=rows,ids=sorted(ids),hashes=sorted(hashes)))
 return dict(heads=heads,observations=len(rows),unique_blobs=len(seen),coverage=sorted(coverage),missing_steps=sorted(STEPS-coverage),inventory=pin(G/'freshness_inventory.json'),ids=sorted(ids),hashes=sorted(hashes),exact_candidate_paths=safe,qualification='Exact named administrative paths from prior asserted inventory plus eight explicitly named1131/1132 descriptors. No result-directory globs. Missing/excluded descriptors limit freshness;1130/1133 are excluded even if closed.')
def fold(label):
 raw=(ROOT/'notes/IDEAS.md').read_bytes();rows=[];deferred=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  rel=str(p.relative_to(ROOT));step=int(re.search(r'step(\d+)',p.name)[1]);log=subprocess.check_output(['git','log','origin/main','--format=%H %s','--grep='+str(step)],text=True)
  closes=[s for s in log.splitlines() if re.search(r'final.*(close|deliver|report|audit|verification)|closeout|handoff|closing|stage5.*(map|manifest|freshness re-audit)',s,re.I)]
  if not closes:deferred.append(dict(path=rel,reason='No final close on origin/main; payload unread'));continue
  try:blob=subprocess.check_output(['git','show','origin/main:'+rel],stderr=subprocess.DEVNULL)
  except subprocess.CalledProcessError:continue
  dest=G/('ledger_fold_'+label)/p.name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(blob)
  if blob not in raw:raw+=b'\n\n'+blob
  rows.append(dict(path=rel,final_close_commit=closes[0].split()[0],pin=pin(dest)));p.unlink()
 (ROOT/'notes/IDEAS.md').write_bytes(raw);write(R/('LEDGER_FOLD_'+label.upper()+'1134.json'),dict(rows=rows,deferred=deferred));return rows

def main():
 clock('stage0_before');tests={'results/tolerant_bound_1006/RESERVATIONS1006.json':False,'results/edgemask_1133_20261106/PINS1133.json':False,'results/rejoin93_1130_20261106/RESERVATIONS1130.json':False,'results/cribform_1132_20261106/RESERVATIONS1132.json':True};assert all(allowed(p)==v for p,v in tests.items());inv=audit();catalog=[];catalogpins=[]
 for off in [3301,3326,3351,3376,3401,3426,3451,3476]:
  url=f'https://www.gutenberg.org/ebooks/search/?query=l.english&sort_order=downloads&start_index={off}';p=G/f'catalogue_{off}.html';
  if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=25).read())
  catalog+=list(map(int,re.findall(r'/ebooks/(\d+)',p.read_text())));catalogpins.append(dict(url=url,pin=pin(p)))
 chosen=sorted(set(catalog)-set(inv['ids']));assert len(chosen)>=8
 write(R/'RESERVATIONS1134.json',dict(status='RESERVED_BEFORE_CONTENT',reserved_ids=chosen,used_ids=[],books=[dict(book=b,role='prose_candidate') for b in chosen],required_steps=sorted(STEPS),audit={k:v for k,v in inv.items() if k not in ['ids','hashes']},filter_tests=tests,excluded_steps=[1130,1133],protected_unread=DENY,catalogues=catalogpins,seeds=dict(pilot=list(range(1134100000,1134100004)),pilot_null=list(range(1134150000,1134150004)),gate=list(range(1134400000,1134400004)),gate_null=list(range(1134450000,1134450004)))))
 members=read(ROOT/'results/multicard_1109_20261106/MEMBERS1109.json');frozen=read(LANE2/'generated/m90_1108/frozen_members.json');assert len(members)==122
 write(R/'MEMBERS1134.json',members)
 old=read(ROOT/'results/cribbatch2_1129_20261106/MENUS1129.json');new=read(ROOT/'results/cribform_1132_20261106/MENU1132.json');menus=[]
 for kind in ['real','decoy']:
  p=next(r['local'] for r in old['rows'] if r['kind']==kind);assert sha(ROOT/p['path'])==p['sha256'];q=new[kind];assert sha(ROOT/q['path'])==q['sha256'];a=read(ROOT/p['path']);b=read(ROOT/q['path']);assert len(a)==5520 and len(b)==3840
  dest=G/f'menus/{kind}151.json';write(dest,[dict(**e,menu_step=1089) for e in a]+[dict(**e,menu_step=1132) for e in b]);menus.append(dict(kind=kind,entries=9360,input_pins=[p,q],union=pin(dest)))
 write(R/'MENU1134.json',dict(rows=menus,order='1089 frozen first-occurrence order followed by1132 frozen source-round-robin order; paired decoys unchanged. Shorter-rung projection first occurrence within each source menu; no Eye-derived entry.',normalization='1089exact positional A27 projection inherited without whitespace normalization',entries151=9360))
 prior=read(ROOT/'results/cribbatch2_1129_20261106/PINS1129.json');freeze=read(ROOT/'results/cribbatch2_1129_20261106/FREEZE1129.json')
 files=['AGENTS.md','results/multicard_1109_20261106/MEMBERS1109.json','scripts/nt1113_native.cpp','scripts/nt1113_model.py','scripts/mc1109_models.py','scripts/cb1129_runner.py','scripts/cb1129_native.cpp','scripts/cb1129_sources.py','scripts/cb1127_native.cpp','results/cribbatch_1127_20261106/SOUNDNESS1127.md','results/cribbatch2_1129_20261106/SOUNDNESS1129.md','results/cribbatch2_1129_20261106/FREEZE1129.json','results/cribform_1132_20261106/MENU1132.json','scripts/ks1119_sources.py','scripts/cd1089_menus.py','scripts/cd1089_source.py','scripts/m86_1084_nulls.py','scripts/rt1065_screen.py','scripts/rt1065_native.cpp','scripts/fs1076_selector.py','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','results/free_select_1076_20261105/SELECTOR1076.json','results/free_select_1076_20261105/SCORER1076.json','results/cribdeck_1089_20261106/MENU_PROJECTIONS1089.json']
 for p in [freeze['runner'],freeze['binary']]:assert sha(ROOT/p['path'])==p['sha256']
 write(R/'PINS1134.json',dict(start_utc=START.isoformat(),hard_limit_seconds=12600,stage_deadlines_seconds=[900,3600,6300,8100,11700,12600],worker_threads=1,files=[pin(p) for p in files],m90_frozen=pin(LANE2/'generated/m90_1108/frozen_members.json'),frozen_members_snapshot_shape=type(frozen).__name__,runner1129=freeze['runner'],binary1129=freeze['binary'],FREEZE1129_levers=freeze.get('levers'),packet_sha256_metadata_only=prior['packet_sha256_metadata_only'],framing='933/959 nine reset bodies;83glyphs; metadata only',owner_gate=prior['owner_gate'],owner_gate_sha256=prior['owner_gate_sha256'],readability_rule_sha256=prior['readability_rule_sha256'],Eye_reads=0,Eye_hashes=0,owned_paths=['scripts/cn1134_*','generated/cn1134','results/cribname_1134_20261106','notes/CRIBNAME_20261106.md','notes/IDEAS.md','notes/pending final handoffs only','research-map.html']))
 folded=fold('initial');s=(ROOT/'notes/IDEAS.md').read_text();summary='## November 6, 2026 — CRIBNAME step 1134\n\nWe are testing whether supplied opening guesses make the Marathon deck puzzles solvable. The search will keep every legal naming and check its answer by replaying the puzzle. New artificial messages and comparison packets will measure both long and short openings. A fresh recovery gate must pass before the real Eye packet is opened. The opening guesses are the unchanged union of two earlier frozen menus.\n\n';(ROOT/'notes/IDEAS.md').write_text(summary+s)
 (ROOT/'notes/CRIBNAME_20261106.md').write_text('# CRIBNAME — step1134\n\nStart2026-11-06T16:27:32Z; hard12600measured awake seconds, one worker thread. Stage0 pins, exact-path freshness reservations and frozen menu union complete. No Eye read or hash.\n')
 subprocess.run([PY,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True);clock('stage0_complete',observations=inv['observations'],reserved=len(chosen));checkpoint('stage0 pins exact-path reservations menus and final handoffs',extra=['notes/IDEAS.md','research-map.html',*[r['path'] for r in folded]])
if __name__=='__main__':main()
