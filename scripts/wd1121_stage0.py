"""Exact-path, fail-closed administrative audit before any Eye payload access."""
from wd1121_common import *
STEPS={1004,*range(1006,1122)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','kc1106','kclass','lt1105','lettertick','kt1110','nt1113','nametree','ktier','tt1111','ks1119','m92_1120','1119','1120','1066','/generated/','/raw/','/truth/','/answers/']
TAGS=['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION','FRESHNESS','MODELS','FREEZE','PROTOCOL','PINS','SELECTOR','SCORER']
def allowed(p):
 return len(Path(p).parts)==3 and p.startswith('results/') and not any(v in p.lower() for v in DENY) and bool(re.search('|'.join(TAGS),Path(p).name,re.I)) and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I) and any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p) for n in STEPS)
def audit():
 subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
 # Discovery is an already recorded exact-path inventory, never a recursive
 # listing of results/data. Reject before even attempting a content lookup.
 prior=read(ROOT.with_name('NoitaEyePuzzle-lane3')/'generated/m91w1117/freshness_inventory.json')
 candidates={r['path'] for r in prior['files']}
 candidates.update('results/marathon91_1114_20261106/'+n for n in ['RESERVATIONS1114.json','PINS1114.json','PILOT_SOURCES1114.json','LANGUAGE1114.json'])
 candidates.add('results/m91whole_1117_20261106/RESERVATIONS1117.json')
 includes=[f':(glob,icase)results/*_{s}_*/*{t}*.json' for s in [1115,1116,1118] for t in TAGS]
 excludes=[':(exclude,glob,icase)results/*'+v+'*/*' for v in DENY if '/' not in v]
 candidates.update(subprocess.check_output(['git','ls-files','--',*includes,*excludes],text=True).splitlines())
 safe=sorted(p for p in candidates if allowed(p));assert all(allowed(p) for p in safe)
 ids={35414,49621,47634,75017};hashes=set();rows=[];seen=set();heads=[];coverage=set();missing=[]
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
  for ref in ['HEAD','origin/main']:
   head=subprocess.check_output(['git','rev-parse',ref],cwd=root,text=True).strip();heads.append(dict(lane=lane,ref=ref,head=head))
   assert all(allowed(p) for p in safe),'FAIL_CLOSED_ALLOWLIST_BEFORE_CONTENT'
   raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n' for p in safe).encode());pos=0
   for p in safe:
    assert allowed(p),'FAIL_CLOSED_ALLOWLIST_BEFORE_CONTENT'
    end=raw.index(b'\n',pos);header=raw[pos:end];pos=end+1
    if header.endswith(b' missing'):missing.append(dict(lane=lane,ref=ref,path=p));continue
    size=int(header.split()[-1]);data=raw[pos:pos+size];pos+=size+1;h=hashlib.sha256(data).hexdigest()
    rows.append(dict(lane=lane,ref=ref,head=head,path=p,sha256=h,bytes=size));coverage.update(n for n in STEPS if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p))
    if h not in seen:
     seen.add(h)
     try:walk(json.loads(data))
     except ValueError:pass
 write(G/'freshness_inventory.json',dict(files=rows,ids=sorted(ids),hashes=sorted(hashes),exact_candidate_paths=safe,missing=missing))
 return dict(heads=heads,observations=len(rows),unique_blobs=len(seen),coverage=sorted(coverage),missing_steps=sorted(STEPS-coverage),inventory=pin(G/'freshness_inventory.json'),filter=DENY,allowlist_tags=TAGS,ids=sorted(ids),hashes=sorted(hashes),discovery='Exact administrative paths from the 1114 recorded inventory, plus five explicitly named 1114/1117 paths. No results/data directory or filename traversal.',qualification='Conditional on accessible committed metadata. All 1066 aliases and running 1115/1116 namespaces excluded before access. Missing/protected descriptors confer no freshness assurance.')
def main():
 clock('stage0_before')
 for p in ['results/ks1119_1119_20261106/RESERVATIONS1119.json','results/m92_1120_20261106/RESERVATIONS1120.json','results/a4_census48_1066_20261105/RESERVATIONS1066.json']:assert not allowed(p)
 inv=audit();chosen=[i for i in range(20000,80000) if i not in inv['ids']][:240]
 write(R/'RESERVATIONS1121.json',dict(status='RESERVED_BEFORE_SOURCE_CONTENT',required_steps=sorted(STEPS),audit={k:v for k,v in inv.items() if k not in ['ids','hashes']},reserved_ids=chosen,used_ids=[],cohorts=dict(pilot=chosen[:80],gate=chosen[80:160]),seeds=dict(pilot=1121200000,pilot_null=1121250000,Eye_null=list(range(1121300000,1121300004)),gate=1121400000,gate_null=1121450000),source_rule='First two eligible pilot books and first four eligible gate books; metadata/English/prose/size/hash filter only; unchanged1054/1076builder disclosed. Freshness conditional on accessible administrative metadata;1119/1120and1066protected aliases excluded.'))
 old=ROOT/'results/m91whole_1117_20261106';models=[r['model'] for r in read(old/'CORE_ANATOMY1117.json')['rows']]
 corefiles=[old/(('CORE_FINAL_' if m.endswith('_JUMP') else 'CORE_')+m+'_1117.json') for m in models]
 files=['scripts/m91w1117_census.cpp','scripts/m91w1117_isoinv.py','scripts/m91w1117_models.py','scripts/m91w1117_solver.py','scripts/m91w1117_core.cpp','scripts/m91w1117_literal.cpp','scripts/m91w1117_sources.py','scripts/m91w1117_measure.py','scripts/m86_1084_nulls.py','scripts/m85_1079_nulls.py','scripts/m86_1084_source.py','scripts/rt1065_controls.py','scripts/fs1076_selector.py','scripts/m74g_1014_v3.py','results/free_select_1076_20261105/SELECTOR1076.json','results/free_select_1076_20261105/SCORER1076.json','results/m91whole_1117_20261106/PINS1117.json','results/m91whole_1117_20261106/CORE_ANATOMY1117.json']
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0]
 write(R/'PINS1121.json',dict(start_utc=START.isoformat(),hard_awake_seconds=12600,stage_deadlines_seconds=[900,3000,6000,8700,10800,12000,12600],max_workers=2,threads_per_worker=1,files=[pin(p) for p in files]+[pin(p) for p in corefiles],models=models,cores=[dict(model=m,path=str(p.relative_to(ROOT))) for m,p in zip(models,corefiles)],packet_metadata_sha256=PACKET_SHA,framing='933/959',Eye_payload_reads=0,prior_all_nine_information='Committed1117core facts, labelling-invariant lengths/forks/first49mask/no-doubles; no Eye import until pushedFREEZE1121andPOWERED.',selector_table_sha256=TABLE_SHA,A27v3_sha256=V3_SHA,owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),owner_rule=owner,source_builder='Unchanged1054/1076verbatim windows with real copies, artificial joins and two mask-conditioned5characterbridges; no passage equations in decoder.',forbidden=DENY,owned=['scripts/wd1121_*','generated/wd1121/','results/widen_1121_20261106/','notes/WIDEN_20261106.md','notes/pending/step1121_IDEAS_ROWS.md']))
 (ROOT/'notes/WIDEN_20261106.md').write_text('# WIDEN — hidden-step census ladder, step1121\n\nNo Eye packet imported. Start2026-11-06T11:04:07Z;12,600awake seconds;at most two one-thread numerical workers. Stage0 pins1117recipes/cores,strictnull law,SELECTOR1076,A27v3and unchangedowner98%plusprovenequivalencegate.\n')
 (ROOT/'notes/pending/step1121_IDEAS_ROWS.md').write_text('Step1121 tests hidden-step widenings of the15Eye-DEAD1117recipes. Synthetic power and a pushedfreeze precede any Eye census.\n')
 clock('stage0_complete',observations=inv['observations'],reserved=chosen[:2]);checkpoint('stage0 pins fail-closed freshness and reservations')
if __name__=='__main__':main()
