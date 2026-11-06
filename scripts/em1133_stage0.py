"""Pin committed puzzle premises; audit only allowlisted administrative metadata."""
from em1133_common import *
STEPS={1004,*range(1006,1134)}
PROTECTED=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','kc1106','kclass','lt1105','lettertick','kt1110','nt1113','nametree','ktier','tt1111','1066','/generated/','/raw/','/truth/','/answers/']
def allowed(p):
 if len(Path(p).parts)!=3 or not p.startswith('results/') or any(s in p.lower() for s in PROTECTED):return False
 if not any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p) for n in STEPS):return False
 if any(s in p.lower() for s in ['1130','rj1130','1132','cf1132']):return bool(re.fullmatch(r'RESERVATIONS\w*\.json',Path(p).name,re.I))
 return bool(re.search('RESERV|SOURCE|BOOK|CORPUS|USAGE|SELECTION|FRESHNESS|PINS|SELECTOR|SCORER',Path(p).name,re.I)) and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I)
def main():
 clock('stage0_before');prior=read(ROOT/'results/marathon94_1131_20261106/RESERVATIONS1131.json');ids=set(prior['prior_used_or_reserved_ids'])|set(prior['reserved_ids']);hashes=set();rows=[];coverage=set();missing=[];heads=[]
 def walk(x,key=''):
  if isinstance(x,dict):
   for k,v in x.items():walk(v,k.lower())
  elif isinstance(x,list):
   if any(s in key for s in ['book','used_ids','reserved_ids','source_ids','reserved_or_used','candidate_ids','retired_used']):ids.update(int(v) for v in x if isinstance(v,(str,int)) and str(v).isdigit())
   for v in x:walk(v,key)
  elif isinstance(x,int) and key in ['book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id']:ids.add(x)
  elif isinstance(x,str):
   ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_|A30_)(\d{3,6})',x)));hashes.update(re.findall(r'\b[0-9a-f]{64}\b',x))
 for lane in range(1,16):
  root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}')
  if not (root/'.git').exists():continue
  head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip();heads.append(dict(lane=lane,head=head))
  names=subprocess.check_output(['git','ls-tree','-r','--name-only',head,'--','results'],cwd=root,text=True).splitlines();safe=[p for p in names if p.endswith('.json') and allowed(p)]
  assert all(allowed(p) for p in safe)
  raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n' for p in safe).encode());pos=0
  for p in safe:
   end=raw.index(b'\n',pos);header=raw[pos:end];pos=end+1;assert not header.endswith(b' missing');size=int(header.split()[-1]);data=raw[pos:pos+size];pos+=size+1
   rows.append(dict(lane=lane,path=p,sha256=hashlib.sha256(data).hexdigest(),bytes=size));coverage.update(n for n in STEPS if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p))
   try:walk(json.loads(data))
   except ValueError:pass
 write(G/'freshness_inventory.json',dict(rows=rows,ids=sorted(ids),hashes=sorted(hashes),heads=heads))
 reserved=[i for i in range(48000,80000) if i not in ids][:320]
 write(R/'RESERVATIONS1133.json',dict(status='FAIL_CLOSED_RESERVATION_AUDIT',required_steps=sorted(STEPS),covered_steps=sorted(coverage),missing_or_protected_steps=sorted(STEPS-coverage),records=len(rows),heads=heads,inventory=pin(G/'freshness_inventory.json'),prior_used_or_reserved_ids=sorted(ids),reserved_ids=reserved,used_ids=[],protected_aliases=PROTECTED,running_namespaces='1130/rj1130 and1132/cf1132: committed RESERVATIONS metadata only; no other descriptors or outputs.',qualification='Accessible committed exact metadata only; absence/protected steps grants no freshness assurance. No prose fetched or claimed fresh yet.',pilot_seeds='1133200000+',pilot_nulls='1133250000+',Eye_nulls=list(range(1133300000,1133300004)),gate_seeds=list(range(1133400000,1133400004)),gate_nulls=list(range(1133450000,1133450004))))
 cores=read(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json');assert len(cores['union_facts'])==241 and cores['certificate_count']==26
 files=[*sorted((ROOT/'scripts').glob('m94_1131_*')),*[ROOT/p for p in ['scripts/ud1100_screen.py','scripts/ud1100_checker.py','scripts/m89_1103_inversion.py','scripts/m89_1103_inversion_v2.py','scripts/m89_1103_verify.py','scripts/c1k1_eye_frame933.py','scripts/fs1076_selector.py','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','results/free_select_1076_20261105/SELECTOR1076.json','results/free_select_1076_20261105/SCORER1076.json','results/unarydeath_1100_20261106/UNARY_SCREEN1100.json','results/derive_1125_20261106/CORE_INPUTS1125.json','results/marathon94_1131_20261106/PINS1131.json','results/marathon94_1131_20261106/CORE_APPLICABILITY_REFINEMENT1131.json']]]
 old=read(ROOT/'results/marathon94_1131_20261106/PINS1131.json');owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert owner==old['owner_rule'];assert old['framed_packet_sha256']==PACKET_SHA
 certs=[]
 for rec in cores['receipts']:
  expected=rec['receipt'];actual=pin(ROOT/expected['path']);assert actual==expected,(actual,expected);certs.append(actual)
 write(R/'PINS1133.json',dict(start_utc=START.isoformat(),hard_limit_seconds=10800,stage_deadlines=[900,3000,6000,8100,9600,10800],threads=1,workers=1,files=[pin(p) for p in files],certificates=certs,core_facts=241,certificate_count=26,packet_metadata_sha256=PACKET_SHA,packet_reads=0,owner_rule=owner,owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),A27_v3_sha256=old['A27_v3_sha256'],selector_table_sha256=old['selector_table_sha256'],original1131_consumer_pins_verified=True))
 (ROOT/'notes/EDGEMASK_20261106.md').write_text('# EDGEMASK, step1133\n\nStart2026-11-06T15:46:25Z; hard cap10,800charged seconds. Stage0pins and fail-closed reservation audit complete; Eye packet unopened.\n')
 (ROOT/'notes/pending/step1133_IDEAS_ROWS.md').write_text('# Step1133 lane2 handoff\n\nAdmission tools are being validated on committed physical facts and synthetic puzzle plants. No Eye import is authorized before the pushed freeze.\n')
 clock('stage0_complete',records=len(rows));checkpoint('stage0 input pins and fail-closed reservations')
if __name__=='__main__':main()
