"""Exact-path, fail-closed administrative audit before any Eye payload access."""
from fs1124_common import *
STEPS={1004,*range(1006,1125)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','kc1106','kclass','lt1105','lettertick','kt1110','nt1113','nametree','ktier','tt1111','ks1119','m92_1120','1119','1120','cs1122','1122','1066','/generated/','/raw/','/truth/','/answers/']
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
 candidates.add('results/widen_1121_20261106/RESERVATIONS1121.json')
 includes=[f':(glob,icase)results/*_{s}_*/*{t}*.json' for s in [1115,1116,1118,1121,1123,1124] for t in TAGS]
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
 assert not allowed('results/cs1122_1122_20261106/RESERVATIONS1122.json')
 inv=audit();chosen=[i for i in range(20000,80000) if i not in inv['ids']][:240]
 write(R/'RESERVATIONS1124.json',dict(status='RESERVED_BEFORE_CONTENT',audit={k:v for k,v in inv.items() if k not in ['ids','hashes']},reserved_ids=chosen,used_ids=[],cohorts=dict(pilot=chosen[:80],gate=chosen[80:160]),qualification='Fail-closed administrative metadata only; protected/running namespaces excluded before content access. Missing metadata gives no unconditional freshness assurance.'))
 prior=read(ROOT/'results/freestep_1123_20261106/PINS1123.json')
 files=[p['path'] for p in prior['files']]+[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('fs1123_*.py')]+['scripts/wd1121_census.cpp','scripts/wd1121_widen.py','scripts/wd1121_solver.py','scripts/wd1121_sources.py','scripts/wd1121_stage0.py','results/widen_1121_20261106/PINS1121.json','results/widen_1121_20261106/CORE_ADD_BITREVERSE_1121.json','results/widen_1121_20261106/CORE_FINAL_ADD_GRAY_1121.json']
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0]
 write(R/'PINS1124.json',dict(start_utc=START.isoformat(),hard_seconds=12600,models=prior['models'],files=[pin(p) for p in dict.fromkeys(files)],packet_metadata_sha256=PACKET_SHA,framing='933/959; c0 dropped',selector_table_sha256=TABLE_SHA,A27v3_sha256=V3_SHA,owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),owner_rule=owner,Eye_reads=0,owned=['scripts/fs1124_*','results/freestep2_1124_20261106/','generated/fs1124/','notes/FREESTEP2_20261106.md','notes/pending/step1124_IDEAS_ROWS.md'],denied=DENY))
 (ROOT/'notes/FREESTEP2_20261106.md').write_text('# FREESTEP1124 symbolic hidden-step census\n\nNo readable text. Start 2026-11-06T12:58:16Z; 12,600-second hard cap; two single-thread workers maximum. No Eye packet import before the pushed freeze.\n')
 (ROOT/'notes/pending/step1124_IDEAS_ROWS.md').write_text('FREESTEP1124 builds a symbolic hidden step codebook for the fifteen frozen1117recipes. Pilot, exclusion and recovery power are graded separately.\n')
 clock('stage0_complete',reserved=chosen[:2]);checkpoint('stage0 pins fail-closed book audit and reservations')
if __name__=='__main__':main()
