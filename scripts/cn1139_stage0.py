"""Exact administrative allowlists and reservations precede any prose content."""
from cn1139_common import *
STEPS={1004,*range(1006,1140)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','1066','cy1135','coresynth_1135','nf1138','namefree_1138','/generated/','/raw/','/truth/','/answers/']
def allowed(p):
 return len(Path(p).parts)==3 and p.startswith('results/') and not any(v in p.lower() for v in DENY) and not re.search(r'(?<!\d)(1135|1138)(?!\d)',p) and re.fullmatch(r'(RESERVATIONS|SOURCE_PLAN|SOURCE_USAGE|PINS)\w*\.json',Path(p).name) is not None and any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p) for n in STEPS)
def audit():
 subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
 prior=read(ROOT/'results/cribname_1134_20261106/RESERVATIONS1134.json');aggregate=read(ROOT/'results/marathon95_1137_20261106/RESERVATIONS1137.json')
 candidates=set(prior['audit']['exact_candidate_paths'])|set(aggregate['exact_candidate_paths'])
 candidates.update(f'results/{folder}/{tag}{n}.json' for folder,n in [('cribname_1134_20261106',1134),('namefree_1136_20261106',1136),('marathon95_1137_20261106',1137)] for tag in ['RESERVATIONS','SOURCE_PLAN','SOURCE_USAGE','PINS'])
 safe=sorted(p for p in candidates if allowed(p));ids=set(aggregate['prior_used_or_reserved_ids'])|set(aggregate['reserved_ids'])|set(prior['reserved_ids'])|set(prior['used_ids']);hashes=set();rows=[];heads=[];seen=set();coverage=set()
 def walk(x,key=''):
  if isinstance(x,dict):
   for k,v in x.items():walk(v,k.lower())
  elif isinstance(x,list):
   if any(v in key for v in ['book','used_ids','reserved_ids','source_ids','reserved_or_used','candidate_ids','retired_used']):ids.update(int(v) for v in x if isinstance(v,(str,int)) and str(v).isdigit())
   for v in x:walk(v,key)
  elif isinstance(x,int) and key in ['book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id']:ids.add(x)
  elif isinstance(x,str):
   ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_|A30_)(\d{3,6})',x)));hashes.update(re.findall(r'\b[0-9a-f]{64}\b',x))
 for lane in range(1,16):
  root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}')
  if not (root/'.git').exists():continue
  for ref in (['HEAD','origin/main'] if lane==1 else ['HEAD']):
   head=subprocess.check_output(['git','rev-parse',ref],cwd=root,text=True).strip();heads.append(dict(lane=lane,ref=ref,head=head));assert all(allowed(p) for p in safe)
   raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n' for p in safe).encode());pos=0
   for p in safe:
    assert allowed(p),'FAIL_CLOSED_BEFORE_CONTENT';end=raw.index(b'\n',pos);header=raw[pos:end];pos=end+1
    if header.endswith(b' missing'):continue
    size=int(header.split()[-1]);data=raw[pos:pos+size];pos+=size+1;h=hashlib.sha256(data).hexdigest();rows.append(dict(lane=lane,head=head,path=p,sha256=h,bytes=size));coverage.update(n for n in STEPS if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p))
    if h not in seen:
     seen.add(h)
     try:walk(json.loads(data))
     except ValueError:pass
 write(G/'freshness_inventory.json',dict(files=rows,ids=sorted(ids),hashes=sorted(hashes),heads=heads))
 catalog=[];catalogpins=[]
 for off in [3501,3526,3551,3576,3601,3626,3651,3676]:
  url=f'https://www.gutenberg.org/ebooks/search/?query=l.english&sort_order=downloads&start_index={off}';p=G/f'catalogue_{off}.html'
  if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=25).read())
  catalog+=list(map(int,re.findall(r'/ebooks/(\d+)',p.read_text())));catalogpins.append(dict(url=url,pin=pin(p)))
 chosen=sorted(set(catalog)-ids);assert len(chosen)>=8
 write(R/'RESERVATIONS1139.json',dict(status='RESERVED_BEFORE_SOURCE_CONTENT',reserved_ids=chosen,used_ids=[],prior_used_or_reserved_ids=sorted(ids),required_steps=sorted(STEPS),observations=len(rows),unique_blobs=len(seen),covered_steps=sorted(coverage),missing_or_protected_steps=sorted(STEPS-coverage),exact_candidate_paths=safe,heads=heads,inventory=pin(G/'freshness_inventory.json'),protected=DENY,catalogues=catalogpins,qualification='Exact named administrative descriptors only. Explicit used_ids recursively parsed. Prior1137 aggregate conveys already-known reservations without opening1135.1135/1138 namespaces and scientific outputs are never queried;1138 freshness cannot be assured. Missing/protected steps limit freshness. No broad result globs.',seeds=dict(pilot=list(range(1139100000,1139100004)),pilot_null=list(range(1139150000,1139150004)),gate=list(range(1139400000,1139400004)),gate_null=list(range(1139450000,1139450004)))))
 return rows,chosen

def fold(label):
 raw=(ROOT/'notes/IDEAS.md').read_bytes();rows=[];deferred=[]
 # The task permits only final1135/1138handoffs.1137already folded1135.
 for step in [1135,1138]:
  p=ROOT/f'notes/pending/step{step}_IDEAS_ROWS.md';rel=str(p.relative_to(ROOT))
  if not p.exists():continue
  log=subprocess.check_output(['git','log','origin/main','--format=%H %s','--grep='+str(step)],text=True)
  closes=[s for s in log.splitlines() if re.search(r'final.*(close|deliver|report|audit|verification)|closeout|handoff|closing',s,re.I)]
  if not closes:deferred.append(dict(path=rel,reason='No final close on origin/main; handoff unread'));continue
  blob=subprocess.check_output(['git','show','origin/main:'+rel]);dest=G/'ledger_folds'/label/p.name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(blob)
  duplicate=blob in raw
  if not duplicate:raw+=b'\n\n'+blob
  p.unlink();rows.append(dict(path=rel,final_commit=closes[0].split()[0],already_folded=duplicate,saved=pin(dest)))
 if rows:(ROOT/'notes/IDEAS.md').write_bytes(raw)
 write(R/f'LEDGER_FOLD_{label.upper()}1139.json',dict(rows=rows,deferred=deferred));return rows

def main():
 clock('stage0_before');obs,chosen=audit();members=read(ROOT/'results/multicard_1109_20261106/MEMBERS1109.json');assert len(members)==122 and all(m==model(m['family'],m['key']) for m in members);old=read(LANE2/'generated/m90_1108/frozen_members.json');assert len(old)==61 and all(m in members for m in old);write(R/'MEMBERS1139.json',members)
 menu=read(ROOT/'results/cribname_1134_20261106/MENU1134.json');rows=[]
 for item in menu['rows']:
  src=ROOT/item['union']['path'];assert sha(src)==item['union']['sha256'];dest=G/f'menus/{item["kind"]}151.json';data=read(src);assert len(data)==9360;write(dest,data);rows.append(dict(kind=item['kind'],entries=len(data),input_pins=item['input_pins'],inherited_union=item['union'],union=pin(dest)))
 write(R/'MENU1139.json',dict(rows=rows,entries151=9360,order=menu['order'],normalization=menu['normalization'],guesses_only=True))
 files=['AGENTS.md','notes/MARATHON90_20261106.md','notes/MULTICARD_20261106.md','notes/NAMEBEAM_20261106.md','notes/NAMETREE_20261106.md','notes/CRIBNAME_20261106.md','notes/CRIBBATCH2_20261106.md','notes/CRIBDECK_20261106.md','notes/CRIBFORM_20261106.md','scripts/cn1134_native.cpp','scripts/cn1134_runner.py','scripts/cn1134_controls.py','scripts/cn1134_pilot.py','scripts/cn1134_common.py','scripts/cb1129_native.cpp','scripts/cb1129_runner.py','scripts/cb1127_native.cpp','scripts/cb1127_runner.py','scripts/cs1122_native.cpp','scripts/cs1122_common.py','scripts/cf1132_runtime.py','scripts/cf1132_menu.py','scripts/mc1109_models.py','scripts/nt1113_native.cpp','scripts/ks1119_sources.py','scripts/m86_1084_nulls.py','scripts/rt1065_screen.py','scripts/rt1065_native.cpp','scripts/cd1089_menus.py','scripts/cd1089_source.py','scripts/fs1076_selector.py','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','results/free_select_1076_20261105/SELECTOR1076.json','results/free_select_1076_20261105/SCORER1076.json','results/cribname_1134_20261106/SOUNDNESS1134.md','results/cribname_1134_20261106/CONTROLS1134.json','results/cribname_1134_20261106/PILOT_INPUT_SEAL1134.json','results/cribname_1134_20261106/PILOT_OUTPUT_SEAL1134.json','results/cribname_1134_20261106/PILOT_SELECTION_SEAL1134.json','results/cribbatch_1127_20261106/SOUNDNESS1127.md','results/cribbatch2_1129_20261106/SOUNDNESS1129.md']
 prior=read(ROOT/'results/cribname_1134_20261106/PINS1134.json');f=read(ROOT/'results/cribbatch2_1129_20261106/FREEZE1129.json');owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0]
 write(R/'PINS1139.json',dict(start_utc=START.isoformat(),hard_limit_seconds=12600,stage_deadlines_seconds=[900,4200,7200,9000,11400,12600],worker_threads=1,files=[pin(p) for p in files],m90_frozen=pin(LANE2/'generated/m90_1108/frozen_members.json'),runner1129=f['runner'],binary1129=f['binary'],packet_sha256_metadata_only=prior['packet_sha256_metadata_only'],framing='933/959 nine reset bodies;83glyphs;metadata only',owner_gate=owner,owner_gate_sha256=hashlib.sha256(owner.encode()).hexdigest(),readability_rule_sha256=prior['readability_rule_sha256'],Eye_reads=0,Eye_hashes=0,owned_paths=['scripts/cn1139_*','generated/cn1139','results/cribname2_1139_20261106','notes/CRIBNAME2_20261106.md','notes/IDEAS.md','data/research-map.json','research-map.html','final pending handoffs only']))
 folded=fold('initial');s=(ROOT/'notes/IDEAS.md').read_text();summary='## November 6, 2026 — CRIBNAME2 step 1139\n\nWe are testing a stronger exact search for the frozen Marathon puzzle rules. The search will use supplied opening guesses and follow possible card origins in both directions. Small exhaustive puzzles and the earlier completed calls must agree before fresh tests begin. Artificial prose packets will measure whether recovery or exact guess screening is practical. The real Eye packet remains closed until the required verdict and a published settings checkpoint authorize access.\n\n';(ROOT/'notes/IDEAS.md').write_text(summary+s)
 (ROOT/'notes/CRIBNAME2_20261106.md').write_text('# CRIBNAME2 — step 1139\n\nStart 2026-11-06T18:00:08Z; hard 12600 measured awake seconds on the nonsleeping Mac. One serial worker/thread. Stage0 metadata pins and pre-content reservations complete. No Eye read/hash.\n')
 subprocess.run([PY,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True);clock('stage0_complete',observations=len(obs),reserved=len(chosen));checkpoint('stage0 exact pins reservations union menu and ledger',extra=['notes/IDEAS.md','research-map.html',*[r['path'] for r in folded]])
if __name__=='__main__':main()
