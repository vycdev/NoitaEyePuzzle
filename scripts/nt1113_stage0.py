"""Fail-closed source-metadata audit; no Eye/input/output content reads."""
from nt1113_common import *
STEPS={1004,*range(1006,1114)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','kc1106','kclass','lt1105','lettertick','kt1110','tt1111','/generated/','/raw/','/truth/','/answers/']
TAGS=['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION','FRESHNESS','MODELS','FREEZE','PROTOCOL','PINS','SELECTOR','SCORER']
def allowed(p):
 return len(Path(p).parts)==3 and not any(v in p.lower()for v in DENY)and bool(re.search('|'.join(TAGS),Path(p).name,re.I))and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I)and any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p)for n in STEPS)
def audit():
 subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
 ids={35414,49621,47634,75017};hashes=set();rows=[];seen=set();heads=[];coverage=set()
 def walk(x,key=''):
  if isinstance(x,dict):
   for k,v in x.items():walk(v,k.lower())
  elif isinstance(x,list):
   if any(v in key for v in ['book','used_ids','reserved_ids','source_ids','reserved_or_used','reserved_gate','candidate_ids','retired_used']):ids.update(int(v)for v in x if isinstance(v,(str,int))and str(v).isdigit())
   for v in x:walk(v,key)
  elif isinstance(x,int)and key in ['book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id']:ids.add(x)
  elif isinstance(x,str):
   ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_|A30_)(\d{3,6})',x)));hashes.update(re.findall(r'\b[0-9a-f]{64}\b',x))
 for lane in range(1,16):
  root=ROOT.with_name('NoitaEyePuzzle'if lane==1 else f'NoitaEyePuzzle-lane{lane}')
  if not(root/'.git').exists():continue
  for ref in (['HEAD','origin/main']if lane in[1,2]else['HEAD']):
   head=subprocess.check_output(['git','rev-parse',ref],cwd=root,text=True).strip();heads.append(dict(lane=lane,ref=ref,head=head))
   excludes=[':(exclude,icase)results/*'+v+'*'for v in DENY if '/'not in v]
   paths=subprocess.check_output(['git','ls-files','--',':(glob)results/*/*.json',*excludes],cwd=root,text=True).splitlines()
   if ref=='origin/main':paths+=subprocess.check_output(['git','diff','--name-only','HEAD',ref,'--',':(glob)results/*/*.json',*excludes],cwd=root,text=True).splitlines()
   safe=sorted(set(p for p in paths if allowed(p)))
   assert all(allowed(p)for p in safe),'FAIL_CLOSED_ALLOWLIST_BEFORE_CONTENT'
   raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n'for p in safe).encode());pos=0
   for p in safe:
    assert allowed(p),'FAIL_CLOSED_ALLOWLIST_BEFORE_CONTENT'
    end=raw.index(b'\n',pos);header=raw[pos:end];pos=end+1
    if header.endswith(b' missing'):continue
    size=int(header.split()[-1]);data=raw[pos:pos+size];pos+=size+1;h=hashlib.sha256(data).hexdigest()
    rows.append(dict(lane=lane,head=head,path=p,sha256=h,bytes=size));coverage.update(n for n in STEPS if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p))
    if h not in seen:
     seen.add(h)
     try:walk(json.loads(data))
     except ValueError:pass
 write(G/'freshness_inventory.json',dict(files=rows,ids=sorted(ids),hashes=sorted(hashes)))
 return dict(heads=heads,observations=len(rows),unique_blobs=len(seen),coverage=sorted(coverage),missing_steps=sorted(STEPS-coverage),inventory=pin(G/'freshness_inventory.json'),filter=DENY,allowlist_tags=TAGS,ids=sorted(ids),hashes=sorted(hashes),qualification='Only filename-allowlisted administrative metadata; books and used_ids parsed. Excluded/missing descriptors are not audited. No grep of unallowlisted contents.')
def main():
 clock('stage0_before');inv=audit()
 # Deterministic metadata-only catalogue; reserve before fetching source contents.
 catalog=[];catalogpins=[]
 for offset in [1401,1426,1451,1476,1501,1526,1551,1576]:
  p=G/f'catalogue_{offset}.html';url=f'https://www.gutenberg.org/ebooks/search/?query=l.english&sort_order=downloads&start_index={offset}'
  p.write_bytes(urllib.request.urlopen(url,timeout=25).read());catalog+=list(map(int,re.findall(r'/ebooks/(\d+)',p.read_text())));catalogpins.append(dict(url=url,pin=pin(p)))
 chosen=sorted(set(catalog)-set(inv['ids']));assert len(chosen)>=8,('fresh catalogue',len(chosen))
 write(R/'RESERVATIONS1113.json',dict(status='RESERVED_BEFORE_SOURCE_OR_PLANT_CONTENT',required_steps=sorted(STEPS),audit={k:v for k,v in inv.items()if k not in['ids','hashes']},reserved_ids=chosen,used_ids=[],books=[dict(book=b,role='fresh_prose_candidate')for b in chosen],catalogues=catalogpins,seeds=dict(pilot=1113200000,pilot_null=1113250000,gate=list(range(1113400000,1113400004)),gate_null=list(range(1113300000,1113300004)))))
 files=[pin(p)for p in ['notes/MARATHON90_20261106.md','notes/NAMEBEAM_20261106.md','scripts/nb1112_native.cpp','scripts/nb1112_literal.cpp','scripts/nb1112_stage1.py','scripts/nb1112_stage2.py','scripts/nb1112_sources.py','results/namebeam_1112_20261106/CONTROLS1112.json','results/namebeam_1112_20261106/PINS1112.json','results/namebeam_1112_20261106/NAMEBEAM1112.json','generated/nb1112/namebeam','scripts/m81_1054_model.py','notes/MULTICARD_20261106.md','scripts/m90_1108_models.py','scripts/mc1109_models.py','scripts/mc1109_stage2.py','scripts/m86_1084_nulls.py','scripts/rt1065_screen.py','scripts/rt1065_native.cpp','scripts/fs1076_selector.py','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','scripts/an1063_stage0.py','scripts/ac1066_stage0.py','results/multicard_1109_20261106/MEMBERS1109.json','results/free_select_1076_20261105/SELECTOR1076.json','results/free_select_1076_20261105/SCORER1076.json']]
 members=read(ROOT/'results/multicard_1109_20261106/MEMBERS1109.json');assert len(members)==122
 for m in members:assert m['bank']==list(range(27))and m['action_rule']=='rank parity'and all(sorted(u)==list(range(83))for u in m['actions'])
 price=read(ROOT/'results/multicard_1109_20261106/POWER1109.json');families=sorted(price['families'],key=lambda r:(r['total_seconds'],r['family']))[:2]if 'families'in price else []
 if not families:
  families=sorted(next(v for v in price.values()if isinstance(v,list)and v and isinstance(v[0],dict)and 'family'in v[0]),key=lambda r:(r['total_seconds'],r['family']))[:2]
 write(R/'PINS1113.json',dict(start_utc=START.isoformat(),hard_limit_seconds=12600,stage_deadlines_seconds=[900,3900,6600,9300,11400,12600],max_worker_threads=2,files=files,readability_rule_sha256=V3_SHA,determinism='For a selected literal member, reset deck is the common naming at each body. Locate emitted glyph; its unique deck position must be <27 and is the plaintext rank. Its parity chooses one of two literal permutations. Therefore no other hidden choice exists; the explicit outer loop is all122members. Unused naming entries completed canonically.',pilot_selection_rule='Choose the two smallest historical1109 total_seconds, tie family name, before any NAMETREE outcomes.',pilot_families=[r['family']for r in families],Eye_reads=0))
 write(R/'OPENING_AUDIT1113.json',dict(artifact=True,steps=['Union-find starts new windows whenever sharing geometry changes at clocks2,5,9,20,24,28,32,36,49; independent window draws join unrelated prose.', 'Body1 clocks24..27 and32..35 are separate four-character windows selected by the model mask.', 'No random characters are injected; non-prose character sequences arise at artificial joins.'],replacement='One continuous normalized prose root window; each branch uses a continuous prose continuation having the exact already-shared prefix. Body0 and1 first49 are two verbatim natural windows with the required mask, no internal copy overlays. Source windows precede search calls; disclose member conditioning and rejection counts.',Eye_reads=0))
 (ROOT/'notes/NAMETREE_20261106.md').write_text('# NAMETREE — step 1113\n\nStart 2026-11-06T08:04:26Z; 12,600 measured awake seconds maximum. Stage 0 pins, fail-closed metadata audit and source reservations completed. No Eye input read.\n')
 (ROOT/'notes/pending/step1113_IDEAS_ROWS.md').write_text('# Step 1113 lane 2 handoff\n\nNAMETREE tests language selection over shared glyph namings for all 122 Marathon 90 members. Synthetic power controls precede any owner gate or Eye input.\n')
 clock('stage0_complete',reserved=len(chosen),observations=inv['observations']);checkpoint('stage0 pins fail-closed freshness audit and reservations')
if __name__=='__main__':main()
