"""Exact administrative allowlist; pin facts without importing Eye payloads."""
from cy1135_common import *
STEPS={1004,*range(1006,1136)}
PROTECTED=['1066','1130','rj1130','rejoin93','1134','cn1134','cribname','joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','kc1106','kclass','lt1105','lettertick','kt1110','nt1113','nametree','ktier','tt1111','/generated/','/raw/','/truth/','/answers/']
def allowed(p):
 return len(Path(p).parts)==3 and p.startswith('results/') and not any(s in p.lower() for s in PROTECTED) and any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p) for n in STEPS) and bool(re.search('RESERV|SOURCE|BOOK|CORPUS|USAGE|SELECTION|FRESHNESS|PINS|SELECTOR|SCORER',Path(p).name,re.I)) and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I)
def main():
 clock('stage0_before');ids=set();rows=[];coverage=set();heads=[];unique={}
 def walk(x,key=''):
  if isinstance(x,dict):
   for k,v in x.items():walk(v,k.lower())
  elif isinstance(x,list):
   if any(s in key for s in ['book','used_ids','reserved_ids','source_ids','reserved_or_used','candidate_ids','retired_used']):ids.update(int(v) for v in x if isinstance(v,(str,int)) and str(v).isdigit())
   for v in x:walk(v,key)
  elif isinstance(x,int) and key in ['book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id']:ids.add(x)
  elif isinstance(x,str):ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_|A30_)(\d{3,6})',x)))
 patterns=[f'results/*/*{tag}*.json' for tag in ['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION','FRESHNESS','PINS','SELECTOR','SCORER'] for tag in [tag,tag.lower()]]
 for lane in range(1,16):
  root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}')
  if not (root/'.git').exists():continue
  head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip();heads.append(dict(lane=lane,head=head))
  paths=sorted({p for p in subprocess.check_output(['git','ls-tree','-r','--name-only',head,'--',*patterns],cwd=root,text=True).splitlines() if allowed(p)})
  # git ls-tree treats globs as pathspecs differently; use only exact administrative globs via ls-files then commit existence.
  paths=sorted({p for p in subprocess.check_output(['git','ls-files','--',*patterns],cwd=root,text=True).splitlines() if allowed(p)})
  raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n' for p in paths).encode());pos=0
  for p in paths:
   end=raw.index(b'\n',pos);header=raw[pos:end];pos=end+1
   if header.endswith(b' missing'):continue
   size=int(header.split()[-1]);data=raw[pos:pos+size];pos+=size+1;digest=hashlib.sha256(data).hexdigest();row=dict(lane=lane,path=p,sha256=digest,bytes=size);rows.append(row);coverage.update(n for n in STEPS if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p))
   if digest not in unique:
    unique[digest]=row
    try:walk(json.loads(data))
    except ValueError:pass
 write(G/'freshness_inventory.json',dict(rows=rows,unique=list(unique.values()),heads=heads))
 reserved=[i for i in range(58000,80000) if i not in ids][:320]
 write(R/'RESERVATIONS1135.json',dict(status='FAIL_CLOSED_EXACT_PATH_AUDIT',required_steps=sorted(STEPS),covered_steps=sorted(coverage),missing_or_protected_steps=sorted(STEPS-coverage),records=len(rows),unique_blobs=len(unique),heads=heads,prior_used_or_reserved_ids=sorted(ids),reserved_ids=reserved,used_ids=[],inventory=pin(G/'freshness_inventory.json'),protected_aliases=PROTECTED,qualification='Committed administrative exact paths only. Protected and missing reservations grant no freshness assurance. No1130or1134content read.',plant_seeds=[1135100000,1135100001],null_seeds=list(range(1135150000,1135150004)),Eye_nulls=list(range(1135300000,1135300004)),gate_seeds=list(range(1135400000,1135400004)),gate_nulls=list(range(1135450000,1135450004))))
 cores=read(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json');assert len(cores['union_facts'])==241 and cores['certificate_count']==26
 old=read(ROOT/'results/edgemask_1133_20261106/PINS1133.json');owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert owner==old['owner_rule']
 files=[*sorted((ROOT/'scripts').glob('em1133_*')),*[ROOT/p for p in ['results/edgemask_1133_20261106/CORE_FINAL1133.json','results/edgemask_1133_20261106/EDGE_EXACT_CERT1133.json','results/edgemask_1133_20261106/EYE_MINIMAL_CORE_CERT1133.json','results/marathon94_1131_20261106/EYE_MINIMAL_CORE_CERT1131.json','results/derive_1125_20261106/CORE_INPUTS1125.json','scripts/ud1100_screen.py','scripts/c1k1_eye_frame933.py','scripts/fs1076_selector.py','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','scripts/m86_1084_nulls.py','results/unarydeath_1100_20261106/UNARY_SCREEN1100.json','results/free_select_1076_20261105/SELECTOR1076.json','results/free_select_1076_20261105/SCORER1076.json','scripts/m81_1054_model.py']]]
 certs=[]
 for rec in cores['receipts']:
  p=ROOT/rec['receipt']['path'];actual=pin(p);assert actual==rec['receipt'];certs.append(actual)
 write(R/'PINS1135.json',dict(start_utc=START.isoformat(),hard_limit_seconds=12600,stage_deadlines=[900,3600,6600,10200,12600],workers=1,threads=1,files=[pin(p) for p in files],certificates=certs,core_facts=241,certificate_count=26,packet_metadata_sha256=PACKET_SHA,packet_reads=0,owner_rule=owner,owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),A27_v3_sha256=old['A27_v3_sha256'],selector_table_sha256=old['selector_table_sha256']))
 (ROOT/'notes/CORESYNTH_20261106.md').write_text('# CORESYNTH, step1135\n\nStart2026-11-06T16:33:03Z;12600seconds hard cap. Stage0pins and exact administrative freshness audit complete; no Eye import.\n')
 (ROOT/'notes/pending/step1135_IDEAS_ROWS.md').write_text('# Step1135 lane2 handoff\n\nOrdered physical cores and a finite small-key deck grammar are in preparation. No Eye import or readable text.\n')
 clock('stage0_complete',records=len(rows),unique=len(unique));checkpoint('stage0 pins exact-path reservations and owner rule')
if __name__=='__main__':main()
