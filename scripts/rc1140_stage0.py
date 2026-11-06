from rc1140_common import *
def main():
 clock('stage0_before');steps={1004,*range(1006,1141)};used=set();reserved=set();seen=set();rows=[];coverage=set();heads=[]
 forbidden=['namefree2_1138','nf1138','cribname2_1139','cn1139','longjob','long_job','long-job','m69_queue_1082','/generated/']
 def walk(x,key=''):
  if isinstance(x,dict):
   for k,v in x.items():walk(v,k.lower())
  elif isinstance(x,list):
   if key=='used_ids':used.update(int(v) for v in x if isinstance(v,(str,int)) and str(v).isdigit())
   if any(s in key for s in ['book','used_ids','reserved_ids','source_ids','reserved_or_used','candidate_ids','retired_used']):reserved.update(int(v) for v in x if isinstance(v,(str,int)) and str(v).isdigit())
   for v in x:walk(v,key)
  elif isinstance(x,int) and key in ['book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id']:used.add(x)
  elif isinstance(x,str):reserved.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_|A30_)(\d{3,6})',x)))
 patterns=[f'results/*/*{tag}*.json' for tag in ['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION','FRESHNESS','PINS','SELECTOR','SCORER'] for tag in [tag,tag.lower()]]
 for lane in range(1,16):
  root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}')
  if not (root/'.git').exists():continue
  head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip();heads.append(dict(lane=lane,head=head))
  paths=subprocess.check_output(['git','ls-files','--',*patterns],cwd=root,text=True).splitlines()
  paths=sorted(p for p in paths if len(Path(p).parts)==3 and not any(s in p.lower() for s in forbidden) and any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p) for n in steps) and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I))
  raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n' for p in paths).encode());at=0
  for p in paths:
   end=raw.index(b'\n',at);hdr=raw[at:end];at=end+1
   if hdr.endswith(b' missing'):continue
   size=int(hdr.split()[-1]);data=raw[at:at+size];at+=size+1;digest=hashlib.sha256(data).hexdigest();rows.append(dict(lane=lane,path=p,sha256=digest));coverage.update(n for n in steps if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p))
   if digest not in seen:
    seen.add(digest)
    try:walk(json.loads(data))
    except ValueError:pass
 write(G/'reservation_inventory.json',dict(rows=rows,heads=heads))
 candidates=[n for n in range(61000,80000) if n not in used|reserved][:320]
 write(R/'RESERVATIONS1140.json',dict(required_steps=sorted(steps),covered_steps=sorted(coverage),missing_or_protected_steps=sorted(steps-coverage),records=len(rows),unique_blobs=len(seen),explicit_prior_used_ids=sorted(used),prior_used_or_reserved_ids=sorted(used|reserved),reserved_ids=candidates,used_ids=[],inventory=pin(G/'reservation_inventory.json'),forbidden=forbidden,seeds=dict(wrong=[1140100000,1140100001],power=[1140110000,1140110001],random_base=1140200000,sample=1140300000,power_nulls=list(range(1140150000,1140150004)),Eye_nulls=list(range(1140350000,1140350004)),gate=list(range(1140400000,1140400004)),gate_nulls=list(range(1140450000,1140450004))),qualification='Exact committed administrative path audit. Missing/protected metadata gives no freshness assurance. used_ids explicitly parsed.'))
 paths=[ROOT/'scripts'/p for p in ['cy1135_screen.py','cy1135_native.cpp','cy1135_eye_native.cpp','cy1135_eye_engine.py','cy1135_literal.py','cy1135_ordered.py','cy1135_grammar.py','ud1100_screen.py','c1k1_eye_frame933.py','fs1076_selector.py','fs1076_readability.py','m74g_1014_v3.py','m86_1084_nulls.py']]
 paths += [R35/p for p in ['GRAMMAR1135.json','GRAMMAR1135.md','ORDERED_INVENTORY1135.json','ORDERED_CORE_ATLAS1135.json','PINS1135.json','SCREEN_INITIAL_COMPLETE_1135.json']]
 paths += [ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json',ROOT/'results/unarydeath_1100_20261106/UNARY_SCREEN1100.json',ROOT/'results/free_select_1076_20261105/SELECTOR1076.json',ROOT/'results/free_select_1076_20261105/SCORER1076.json']
 paths += [M95/'scripts'/p for p in ['m95_1137_models.py','m95_1137_consumer.py','m95_1137_literal.py','m95_1137_core.cpp']] + [R95/p for p in ['KILL_TABLE1137.json','PROPOSALS1137.json','ROUND2_PLAN1137.json','CENSUS_DESIGNS1137.json','EYE_CENSUS1137.json']]
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert '98%' in owner
 write(R/'PINS1140.json',dict(start_utc=START.isoformat(),limit_seconds=12600,stage_deadlines_seconds=[900,3600,7200,10800,12600],files=[pin(p) for p in paths],owner_rule=owner,owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),packet_metadata_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',new_Eye_imports=0))
 (ROOT/'notes/REDCOUNT_20261106.md').write_text('# REDCOUNT, step 1140\n\nStart 2026-11-06T18:08:14Z; hard cap 12600 measured awake seconds on the nonsleeping Mac. Stage 0 exact-path pins and reservation audit complete. No new Eye import.\n')
 (ROOT/'notes/pending/step1140_IDEAS_ROWS.md').write_text('# Step 1140 REDCOUNT\n\nCounting horizons and independent admission rebuild in progress. No readable text or new Eye import.\n')
 clock('stage0_complete',records=len(rows),unique_blobs=len(seen));checkpoint('stage0 pins and exact-path reservation audit')
if __name__=='__main__':main()
