from fd3_1150_common import *
def main():
 clock('stage0_before');steps={1004,*range(1006,1151)};used=set();reserved=set();hashes=set();seen=set();rows=[];coverage=set();heads=[]
 forbidden=['m97_1149','marathon97_1149','redgate_1146','rg1146','pbank_1147','pb1147','phasedrive_1143','pd1143','cribname2_1139','cn1139','longjob','long_job','long-job','m69_queue_1082','/generated/','/raw/','/truth/','/answers/']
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
  paths=sorted(p for p in subprocess.check_output(['git','ls-files','--',*patterns],cwd=root,text=True).splitlines() if allowed(p))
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
 candidates=[n for n in range(73500,76000) if n not in used|reserved][:200]
 write(R/'RESERVATIONS1150.json',dict(required_steps=sorted(steps),covered_steps=sorted(coverage),missing_or_protected_steps=sorted(steps-coverage),records=len(rows),unique_blobs=len(seen),explicit_prior_used_ids=sorted(used),prior_used_or_reserved_ids=sorted(used|reserved),reserved_ids=candidates,used_ids=[],inventory=pin(G/'reservation_inventory.json'),forbidden=forbidden,seeds=dict(power=list(range(1150100000,1150100004)),power_nulls=list(range(1150150000,1150150004)),Eye_nulls=list(range(1150300000,1150300004)),gate=list(range(1150400000,1150400004)),gate_nulls=list(range(1150450000,1150450004))),qualification='Committed administrative paths only; explicit used_ids parsed. Missing/protected namespaces grant no freshness assurance.'))
 src=ROOT/'results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json'
 data=read(src);facts=data['facts'];pairs=facts['opening_pairs'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
 assert [(names.index(x['a']),names.index(x['b']),x['length']) for x in pairs]==TREE
 write(R/'OPENINGTREE1150.json',dict(source=pin(src),source_git_blob=subprocess.check_output(['git','rev-parse','HEAD:'+str(src.relative_to(ROOT))],text=True).strip(),packet_sha256=data['packet_sha256'],names=names,groups=facts['branches'],pairwise_common_prefix=pairs,mask49=MASK,framing='Original c1 onward, c0 excluded from text; optional c0 carry is metadata and charged separately.',Eye_payload_imports=0,qualification='Committed959 receipt only; no raw or cached glyph packet opened.'))
 files=['results/famdiv2_1148_20261106/CLASSDEF1148.json','results/famdiv2_1148_20261106/EYE_VERDICTS1148.json','scripts/fv1148_models.py','scripts/fv1148_solver.py','results/famdiv_1145_20261106/FAMILY_SCREEN1145.json','results/famdiv_1145_20261106/KILL_TABLE1145.json','results/famdiv_1145_20261106/EXHAUSTIVE1145.json','results/famdiv_1145_20261106/NAMED_DIGIT_TRANS1145.json','scripts/fd1145_count.py','scripts/m96_1141_models.py','scripts/m96_1141_countgate.py','scripts/m96_1141_source.py','scripts/m96_1141_metrics.cpp','scripts/cy1135_grammar.py','scripts/m93_1126_models.py','scripts/cx1142_models.py','scripts/cx1142_engine.py','scripts/cy1135_measure.py','scripts/m86_1084_nulls.py','scripts/m74g_1014_v3.py','results/redcount_1140_20261106/ADMISSION_BRIEF1140.json','results/chainkey_1144_20261106/OPENINGTREE1144.json','scripts/ud1100_screen.py','scripts/ct1085_stage1.py','notes/REDCOUNT_20261106.md','notes/MARATHON96_20261106.md','notes/CHAINKEY_20261106.md','results/c1k1_eye_run_20261102/INPUT_RECEIPT.json']
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0]
 write(R/'PINS1150.json',dict(start_utc=START.isoformat(),hard_awake_seconds=10800,stage_deadlines=[900,2100,4500,6900,9000,10200,10800],files=[pin(p) for p in files],owner_rule=owner,owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),packet_metadata_sha256=PACKET_SHA,Eye_imports=0,owned=['scripts/fd3_1150_*','generated/fd3_1150/','results/famdiv3_1150_20261106/','notes/FAMDIV3_20261106.md','notes/pending/step1150_IDEAS_ROWS.md']))
 (ROOT/'notes/FAMDIV3_20261106.md').write_text('# FAMDIV — step 1150\n\nStart 2026-11-06T22:30:03Z; hard cap 10800 conservative elapsed/awake seconds. Synthetic only through Stage 4; one numerical worker/thread.\n')
 (ROOT/'notes/pending/step1150_IDEAS_ROWS.md').write_text('# Step 1150 FAMDIV\n\nThree digit and linear puzzle decoder classes are being tested. No Eye payload has been imported.\n')
 clock('stage0_complete',records=len(rows),covered=len(coverage));checkpoint('stage0 pins reservations and committed opening tree')
if __name__=='__main__':main()
