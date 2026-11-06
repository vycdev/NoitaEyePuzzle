"""Fail-closed source-metadata audit; no Eye/input/output content reads."""
from m91_1114_common import *
STEPS={1004,*range(1006,1115)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','kc1106','kclass','lt1105','lettertick','kt1110','nt1113','nametree','ktier','tt1111','/generated/','/raw/','/truth/','/answers/']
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
 clock('stage0_before')
 tests={'results/nt1113/RESERVATIONS1113.json':False,'results/kt1110/RESERVATIONS1110.json':False,'results/m69_queue_1082/RESERVATIONS1082.json':False,'results/tolerant_bound_1006/RESERVATIONS1006.json':False,'results/marathon91_1114_20261106/RESERVATIONS1114.json':True,'results/x/generated/BOOKS1100.json':False,'results/x/EYE_SOURCE1100.json':False,'results/unarydeath_1100_20261106/RESERVATIONS1100.json':True}
 assert all(allowed(p)==v for p,v in tests.items()), 'ALLOWLIST_TEST_FAIL'
 inv=audit()
 chosen=[i for i in range(18000,80000) if i not in set(inv['ids'])][:320]
 write(R/'RESERVATIONS1114.json',dict(status='RESERVED_BEFORE_SOURCE_CONTENT',required_steps=sorted(STEPS),audit={k:v for k,v in inv.items() if k not in ['ids','hashes']},reserved_ids=chosen,used_ids=[],books=[dict(book=b,role='candidate_natural_prose',slot=i//40) for i,b in enumerate(chosen)],filter_tests=tests,seeds=dict(pilot=1114200000,pilot_null=1114250000,Eye_null=list(range(1114300000,1114300004)),gate=list(range(1114400000,1114400004)),gate_null=list(range(1114450000,1114450004))),qualification='Freshness conditional on accessible committed administrative metadata. Protected namespaces entirely excluded; missing descriptors listed. Candidate IDs do not assert source suitability or existence.'))
 files=['scripts/c1k1_eye_frame933.py','scripts/m61_core751.cpp','scripts/rt1065_native.cpp','scripts/rt1065_screen.py','scripts/m81_1054_model.py','scripts/m86_1084_nulls.py','scripts/ct1085_measure.py','scripts/ct1085_sources.py','scripts/fs1076_selector.py','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','results/free_select_1076_20261105/SELECTOR1076.json','results/copytransport_1085_20261105/TRANSPORT_THEORY1085.md','results/unarydeath_1100_20261106/UNARY_SCREEN1100.json','results/deckfamily_1107_20261106/CORE_ATLAS1107.json','results/marathon90_1108_20261106/ATLAS1108.json','results/nonabelian_1058_20261105/MAPS1058.json']
 assert all((ROOT/p).exists() for p in files)
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0]
 write(R/'PINS1114.json',dict(start_utc=START.isoformat(),hard_limit_seconds=12600,stage_deadlines=[900,3600,7200,9600,11400,12600],max_workers=1,threads=1,files=[pin(p) for p in files],framed_packet_sha256=PACKET_SHA,packet_access='Metadata only; no raw/framed packet read or hash. Historical passage-map hash only at Stage0, no map content.',owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),owner_rule=owner,selector_table_sha256=TABLE_SHA,A27_v3_sha256=V3_SHA,owned=['scripts/m91_1114_*','generated/m91_1114/','results/marathon91_1114_20261106/','notes/MARATHON91_20261106.md','notes/pending/step1114_IDEAS_ROWS.md'],prohibited_science=DENY))
 (ROOT/'notes/MARATHON91_20261106.md').write_text('# Marathon 91 — passage-equation puzzle designs, step 1114\n\nStart 2026-11-06T08:21:28Z; 12,600 measured awake seconds maximum. Stage 0 records metadata pins and the fail-closed source audit. No Eye packet read.\n')
 (ROOT/'notes/pending/step1114_IDEAS_ROWS.md').write_text('# Step 1114 lane 3 handoff\n\nMarathon 91 tests whether repeated passages determine new puzzle designs before language scoring. Synthetic qualification precedes any Eye access.\n')
 clock('stage0_complete',observations=inv['observations'],missing=inv['missing_steps'],reserved=len(chosen))
 checkpoint('stage0 pins fail-closed freshness audit and reservations')
if __name__=='__main__': main()
