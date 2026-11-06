from cx1142_common import *
def main():
 clock('stage0_before');steps={1004,*range(1006,1143)};used=set();reserved=set();hashes=set();seen=set();rows=[];coverage=set();heads=[]
 forbidden=['cribname2_1139','cn1139','marathon96_1141','m96_1141','longjob','long_job','long-job','m69_queue_1082','/generated/','/raw/','/truth/','/answers/']
 def allowed(p):return len(Path(p).parts)==3 and not any(s in p.lower() for s in forbidden) and any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p) for n in steps) and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I)
 def walk(x,key=''):
  if isinstance(x,dict):
   for k,v in x.items():walk(v,k.lower())
  elif isinstance(x,list):
   if key=='used_ids':used.update(int(v) for v in x if isinstance(v,(str,int)) and str(v).isdigit())
   if any(s in key for s in ['book','used_ids','reserved_ids','source_ids','reserved_or_used','candidate_ids','retired_used']):reserved.update(int(v) for v in x if isinstance(v,(str,int)) and str(v).isdigit())
   for v in x:walk(v,key)
  elif isinstance(x,int) and key in ['book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id']:used.add(x)
  elif isinstance(x,str):reserved.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_|A30_)(\d{3,6})',x)));hashes.update(re.findall(r'\b[0-9a-f]{64}\b',x))
 patterns=[f'results/*/*{t}*.json' for tag in ['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION','FRESHNESS','PINS','SELECTOR','SCORER'] for t in [tag,tag.lower()]]
 for lane in range(1,16):
  root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}')
  if not (root/'.git').exists():continue
  head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip();heads.append(dict(lane=lane,head=head))
  paths=sorted(p for p in subprocess.check_output(['git','ls-files','--',*patterns],cwd=root,text=True).splitlines() if allowed(p));assert all(allowed(p) for p in paths)
  raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n' for p in paths).encode());at=0
  for p in paths:
   assert allowed(p);end=raw.index(b'\n',at);hdr=raw[at:end];at=end+1
   if hdr.endswith(b' missing'):continue
   size=int(hdr.split()[-1]);data=raw[at:at+size];at+=size+1;digest=hashlib.sha256(data).hexdigest();rows.append(dict(lane=lane,path=p,sha256=digest));coverage.update(n for n in steps if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p))
   if digest not in seen:
    seen.add(digest)
    try:walk(json.loads(data))
    except ValueError:pass
 write(G/'reservation_inventory.json',dict(rows=rows,heads=heads,hashes=sorted(hashes)))
 # Reserve a deterministic tail of IDs; metadata/source qualification happens later.
 candidates=[n for n in range(66000,80000) if n not in used|reserved][:160]
 write(R/'RESERVATIONS1142.json',dict(required_steps=sorted(steps),covered_steps=sorted(coverage),missing_or_protected_steps=sorted(steps-coverage),records=len(rows),unique_blobs=len(seen),explicit_prior_used_ids=sorted(used),prior_used_or_reserved_ids=sorted(used|reserved),reserved_ids=candidates,used_ids=[],inventory=pin(G/'reservation_inventory.json'),forbidden=forbidden,seeds=dict(power=list(range(1142100000,1142100004)),power_nulls=list(range(1142150000,1142150004)),Eye_nulls=list(range(1142300000,1142300004)),gate=list(range(1142400000,1142400004)),gate_nulls=list(range(1142450000,1142450004))),qualification='Committed administrative paths only; used_ids explicitly parsed. Missing/protected metadata gives no freshness assurance.'))
 files=['scripts/m93_1126_models.py','scripts/m93_1126_native.cpp','scripts/rj1130_models.py','scripts/nf1136_circuit.py','scripts/nf1138_circuit.py','scripts/cf1132_menu.py','scripts/cf1132_runtime.py','scripts/cb1127_native.cpp','scripts/cb1129_native.cpp','scripts/cy1135_grammar.py','scripts/m95_1137_models.py','scripts/m94_1131_round2_models.py','scripts/m86_1084_nulls.py','scripts/fs1076_selector.py','scripts/m74g_1014_v3.py','results/cribbatch2_1129_20261106/MENUS1129.json','results/cribbatch2_1129_20261106/CONTROLS1129.json','results/cribbatch2_1129_20261106/GATE1129.json','results/cribform_1132_20261106/MENU1132.json','results/free_select_1076_20261105/SELECTOR1076.json','results/free_select_1076_20261105/SCORER1076.json']
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert '98%' in owner
 write(R/'PINS1142.json',dict(start_utc=START.isoformat(),limit_seconds=10800,deadlines=[900,3000,6000,7500,9600,10800],files=[pin(p) for p in files],owner_rule=owner,owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),packet_metadata_sha256=PACKET_SHA,Eye_reads=0,owned=['scripts/cx1142_*','generated/cx1142/','results/cribfree_1142_20261106/','notes/CRIBFREE_20261106.md','notes/pending/step1142_IDEAS_ROWS.md']))
 # Status command is administrative; it does not read the job copy or outputs.
 proc=subprocess.run(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],capture_output=True,text=True)
 write(R/'LONG_JOB_STATUS1142.json',dict(read_only=True,returncode=proc.returncode,stdout=proc.stdout,stderr=proc.stderr,job_copy_or_bulk_read=False))
 (ROOT/'notes/CRIBFREE_20261106.md').write_text('# CRIBFREE — step 1142\n\nStart 2026-11-06T19:35:25Z; hard 10800 measured awake seconds. One worker and one thread. Synthetic-only until pushed FREEZE1142.\n')
 (ROOT/'notes/pending/step1142_IDEAS_ROWS.md').write_text('# Step 1142 CRIBFREE\n\nFree glyph naming with supplied opening text is being checked on deterministic puzzle designs. Synthetic controls and a power pilot precede any Eye screen.\n')
 clock('stage0_complete',records=len(rows));checkpoint('stage0 pins explicit used-ID audit reservations and read-only job status')
if __name__=='__main__':main()
