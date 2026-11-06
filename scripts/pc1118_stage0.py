"""PASSCORE administrative pins and fail-closed book reservations; no Eye read."""
from pc1118_common import *
STEPS={1004,*range(1006,1119)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','kc1106','kclass','kt1110','ks1116','1116','m91w1117','1117','/generated/','/raw/','/truth/','/answers/']
TAGS=['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION','FRESHNESS','MODELS','FREEZE','PROTOCOL','PINS','SELECTOR','SCORER']
defs(ROOT/'scripts/nt1113_stage0.py',{'allowed'},globals())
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
 # Discovery itself is limited to administrative filename tags and requested steps.
 prior=read(ROOT/'generated/pe1115/freshness_inventory.json')
 known=sorted({x['path']for x in prior['files']if allowed(x['path'])})
 include=known+[f':(glob,icase)results/*_{step}_*/*{tag}*.json'for step in [1114,1115,1118]for tag in TAGS]
 exclude=[':(exclude,glob,icase)results/*'+v+'*/*'for v in DENY if '/'not in v]
 exclude += [f':(exclude,glob,icase)results/*/*{tag}*.json'for tag in ['EYE','INPUT','PACKET','ANSWER','TRUTH','WITNESS','CALLS','FRAME','MENU','OUTPUT','GENERATED']]
 for lane in range(1,16):
  root=ROOT.with_name('NoitaEyePuzzle'if lane==1 else f'NoitaEyePuzzle-lane{lane}')
  if not(root/'.git').exists():continue
  for ref in (['HEAD','origin/main']if lane in[1,2]else['HEAD']):
   head=subprocess.check_output(['git','rev-parse',ref],cwd=root,text=True).strip();heads.append(dict(lane=lane,ref=ref,head=head))
   paths=subprocess.check_output(['git','ls-files','--with-tree='+head,'--',*include,*exclude],cwd=root,text=True).splitlines()
   safe=sorted(set(p for p in paths if allowed(p)));assert all(allowed(p)for p in safe),'FAIL_CLOSED_DISCOVERY_ALLOWLIST'
   raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n'for p in safe).encode());pos=0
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
 return dict(heads=heads,observations=len(rows),unique_blobs=len(seen),coverage=sorted(coverage),missing_steps=sorted(STEPS-coverage),inventory=pin(G/'freshness_inventory.json'),filter=DENY,allowlist_tags=TAGS,ids=sorted(ids),hashes=sorted(hashes),qualification='Discovery and each content batch assert administrative exact-path allowlist. Running1116/1117 and all protected namespaces excluded. Freshness conditional on accessible metadata.')
def main():
 clock('stage0_before');inv=audit();candidates=[];catalogues=[]
 for offset in [1801,1826,1851,1876,1901,1926,1951,1976]:
  url=f'https://www.gutenberg.org/ebooks/search/?query=l.english&sort_order=downloads&start_index={offset}';p=G/f'catalogue_{offset}.html';p.write_bytes(urllib.request.urlopen(url,timeout=25).read());candidates+=list(map(int,re.findall(r'/ebooks/(\d+)',p.read_text())));catalogues.append(dict(url=url,artifact=pin(p)))
 chosen=sorted(set(candidates)-set(inv['ids']));assert len(chosen)>=48,len(chosen)
 cohorts={k:chosen[a:b]for k,a,b in [('calibration',0,16),('pilot',16,32),('gate',32,48)]}
 write(R/'RESERVATIONS1118.json',dict(status='RESERVED_BEFORE_SOURCE_CONTENT',required_steps=sorted(STEPS),audit={k:v for k,v in inv.items()if k not in['ids','hashes']},reserved_ids=sum(cohorts.values(),[]),cohorts=cohorts,used_ids=[],books=[dict(book=b,cohort=k)for k,bs in cohorts.items()for b in bs],catalogues=catalogues,seeds=dict(calibration=list(range(1118100000,1118100008)),calibration_null=list(range(1118150000,1118150004)),pilot=list(range(1118200000,1118200004)),pilot_null=list(range(1118250000,1118250004)),eye_null=list(range(1118300000,1118300004)),gate=list(range(1118400000,1118400004)),gate_null=list(range(1118450000,1118450004)))))
 src=ROOT.with_name('NoitaEyePuzzle-lane3')/'generated/lt1105/retained_members.json';ms=read(src);old=read(ROOT/'results/passeq_1115_20261106/MEMBERS1115.json');assert len(ms)==341 and ms==old;write(R/'MEMBERS1118.json',ms)
 files=['AGENTS.md','scripts/lt1105_model.py','scripts/lt1105_independent.py','scripts/pe1115_model.py','scripts/pe1115_controls.py','scripts/rt1065_screen.py','scripts/rt1065_native.cpp','scripts/m61_core751.cpp','scripts/m86_1084_nulls.py','scripts/m85_1079_nulls.py','scripts/lb1095_controls.py','scripts/fs1076_selector.py','scripts/m74g_1014_v3.py','results/passeq_1115_20261106/CONTROLS1115.json','results/passeq_1115_20261106/PILOT1115.json','results/passeq_1115_20261106/PASSAGE_MAP_METADATA1115.json','results/free_select_1076_20261105/SELECTOR1076.json','results/exact_census2_1075_20261105/A27_V3_PIN1075.json']
 write(R/'PINS1118.json',dict(start_utc=START.isoformat(),hard_awake_seconds=12600,stage_deadlines_seconds=[900,3600,6600,9000,10800,11700,12600],files=[pin(p)for p in files],members=pin(R/'MEMBERS1118.json'),retained_source=pin(src),packet_metadata_prefix='92163ee3',packet_framing=933,passage_map_metadata=read(ROOT/'results/passeq_1115_20261106/PASSAGE_MAP_METADATA1115.json'),opening_tree=TREE,first49_mask=MASK,selector_table_sha256=TABLE_SHA,A27v3_sha256=V3_SHA,owner_gate='3/4 fresh>=98%characters; every residual certified by legal key and exact ciphertext replay; unique plaintext exact; matched nulls unreadable; frozen and sealed before reveal',max_workers=2,Eye_reads=0,forbidden=DENY))
 (ROOT/'notes/PASSCORE_20261106.md').write_text('# PASSCORE — step 1118, lane 2\n\nStart 2026-11-06T09:32:40Z. Limit12,600 awake seconds. Stage0 pins and three disjoint source cohorts reserved without Eye access.\n')
 (ROOT/'notes/pending/step1118_IDEAS_ROWS.md').write_text('PASSCORE tests optional source-copy cores on Eye-shaped synthetic LETTER_TICK packets. BUILDER1118 records all natural-prose joins and tests the opening tree and first49 mask before gate credit.\n')
 clock('stage0_complete',metadata_observations=inv['observations'],reserved=len(chosen));checkpoint('stage0 pins and disjoint source reservations')
if __name__=='__main__':main()
