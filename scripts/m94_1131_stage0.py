"""Fail-closed corpus reservations and read-only fact pins; no Eye import."""
from m94_1131_common import *
STEPS={1004,*range(1006,1132)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','kc1106','kclass','lt1105','lettertick','kt1110','nt1113','nametree','ktier','tt1111','1066','1129','1130','cb1129','rj1130','cribbatch2','rejoin93','/generated/','/raw/','/truth/','/answers/']
TAGS=['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION','FRESHNESS','MODELS','FREEZE','PROTOCOL','PINS','SELECTOR','SCORER']
def allowed(p):
 return len(Path(p).parts)==3 and p.startswith('results/') and not any(v in p.lower() for v in DENY) and bool(re.search('|'.join(TAGS),Path(p).name,re.I)) and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I) and any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p) for n in STEPS)
def audit():
 prior=read(ROOT.with_name('NoitaEyePuzzle-lane3')/'generated/dv1125/freshness_inventory.json')
 paths={r['path'] for r in prior['files']}
 paths.update(subprocess.check_output(['git','ls-files','results/*/RESERVATIONS*.json','results/*/PILOT_SOURCES*.json','results/*/SOURCES*.json','results/*/BOOK*.json','results/*/FRESHNESS*.json'],text=True,cwd=ROOT).splitlines())
 safe=sorted(p for p in paths if allowed(p));assert all(allowed(p) for p in safe)
 ids=set(prior['ids']);hashes=set(prior['hashes']);rows=[];missing=[];heads=[];coverage=set()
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
  head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip();heads.append(dict(lane=lane,head=head))
  assert all(allowed(p) for p in safe),'ALLOWLIST_BEFORE_CONTENT'
  raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n' for p in safe).encode());pos=0
  for p in safe:
   assert allowed(p),'ALLOWLIST_BEFORE_CONTENT'
   end=raw.index(b'\n',pos);header=raw[pos:end];pos=end+1
   if header.endswith(b' missing'):missing.append(dict(lane=lane,path=p));continue
   size=int(header.split()[-1]);data=raw[pos:pos+size];pos+=size+1
   rows.append(dict(lane=lane,path=p,sha256=hashlib.sha256(data).hexdigest(),bytes=size));coverage.update(n for n in STEPS if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p))
   try:walk(json.loads(data))
   except ValueError:pass
 write(G/'freshness_inventory.json',dict(files=rows,ids=sorted(ids),hashes=sorted(hashes),missing=missing,exact_candidate_paths=safe))
 return dict(records=len(rows),heads=heads,coverage=sorted(coverage),missing_or_protected_steps=sorted(STEPS-coverage),excluded=DENY,inventory=pin(G/'freshness_inventory.json')),ids

def main():
 clock('stage0_before');tests={'results/x/RESERVATIONS1066.json':False,'results/cribbatch2_1129/RESERVATIONS1129.json':False,'results/rejoin93_1130/RESERVATIONS1130.json':False,'results/m69_queue_1082/BOOKS1082.json':False,'results/derive2_1128_20261106/RESERVATIONS1128.json':True,'results/x/EYE_SOURCE1100.json':False}
 assert all(allowed(p)==v for p,v in tests.items());inv,ids=audit();reserved=[i for i in range(46000,80000) if i not in ids][:320]
 write(R/'RESERVATIONS1131.json',dict(status='RESERVED_BEFORE_PROSE',required_steps=sorted(STEPS),audit=inv,prior_used_or_reserved_ids=sorted(ids),reserved_ids=reserved,used_ids=[],tests=tests,qualification='Only accessible exact administrative paths assure freshness. Running1129/1130 and protected aliases excluded before content. No cross-running-namespace freshness claim.',pilot_seeds='1131200000+100*d+case',pilot_null_seeds='1131250000+100*d+case',Eye_null_seeds=list(range(1131300000,1131300004)),gate_seeds='1131400000+',gate_null_seeds='1131450000+'))
 files=['scripts/m91w1117_census.cpp','scripts/m91w1117_solver.py','scripts/m91w1117_models.py','scripts/m93_1126_models.py','scripts/m93_1126_engine.py','scripts/m93_1126_native.cpp','scripts/cd1089_solver.py','scripts/cd1089_models.py','scripts/fs1124_harness.py','scripts/dr1128_solver.py','scripts/m86_1084_nulls.py','scripts/m85_1079_nulls.py','scripts/rt1065_controls.py','scripts/m81_1054_model.py','scripts/m91w1117_measure.py','scripts/ct1085_measure.py','scripts/c1k1_eye_frame933.py','scripts/fs1076_selector.py','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','results/free_select_1076_20261105/SELECTOR1076.json','results/free_select_1076_20261105/SCORER1076.json','results/unarydeath_1100_20261106/UNARY_SCREEN1100.json','results/derive_1125_20261106/CORE_INPUTS1125.json']
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];cores=read(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json');assert cores['union_size']==241 and cores['certificate_count']==26
 state=Path('/Users/vycdev/eyeloop/RESEARCH_STATE.md').read_text();sec=re.search(r'(?m)^## Eye facts.*?(?=^## |\Z)',state,re.S);assert sec
 (R/'EYE_FACTS1131.md').write_text(sec.group(0).rstrip()+'\n')
 write(R/'PINS1131.json',dict(start_utc=START.isoformat(),hard_limit_seconds=12600,stage_deadlines=[1200,4200,6900,9300,11100,12600],workers=1,threads=1,python=sys.executable,environment_repair='Unqualified python is absent in login shell; use supplied venv absolute interpreter.',files=[pin(p) for p in files if (ROOT/p).exists()],missing=[p for p in files if not (ROOT/p).exists()],owner_rule=owner,owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),framed_packet_sha256=PACKET_SHA,packet_imports=0,selector_table_sha256=TABLE_SHA,A27_v3_sha256=V3_SHA,core_facts=241,certificates=26,Eye_facts=pin(R/'EYE_FACTS1131.md'),stage0_context='Read owner-provided research state context and exact Eye-facts section; no cb1129/rj1130 artifacts or running administrative descriptors opened.',owned=['scripts/m94_1131_*','generated/m94_1131/','results/marathon94_1131_20261106/','notes/MARATHON94_20261106.md','notes/pending/step1131_IDEAS_ROWS.md']))
 paths=list(dict.fromkeys([ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json',*sorted((ROOT/'notes').glob('*MARATHON*')),ROOT/'notes/M91WHOLE_20261106.md',ROOT/'notes/WIDEN_20261106.md',ROOT/'notes/DERIVE2_20261106.md']))
 groups={'M93_whole_deck':r'whole.deck|EUCLID_SPLICE|BITONIC_ROUTE|TREE_ZIPPER','cumulative_ring':r'cumulative.ring|derived.chart|codebook','KTIER':r'KTIER|sparse.public|LETTER_TICK','old_menus':r'form.menu|crib.menu','letter_permutations':r'TC6|TC5|K0|letter.dependent','finite_memory':r'QROW|LAG2|finite.memory|context|de.Bruijn','heavy_source':r'heavy.repet|source.law|refrain|copied.*template'}
 texts={str(p.relative_to(ROOT)):p.read_text() for p in paths if p.exists()};hits={}
 for name,rx in groups.items():
  a=[]
  for p,t in texts.items():
   for i,line in enumerate(t.splitlines(),1):
    if re.search(rx,line,re.I):a.append(dict(path=p,line=i,excerpt=line[:500]))
  hits[name]=dict(total=len(a),examples=a[:20])
 write(R/'NOVELTY1131.json',dict(scope='Complete local mechanism novelty, not primitive or worldwide novelty; each proposal must cite nearest prior.',files=[pin(ROOT/p) for p in texts],families=hits,required_separations=['Marathon93 emits deck[a] then public per-letter whole-deck pull','Cumulative ring public/derived/codebook charts','KTIER sparse public actions','LETTER_TICK','Old menus on old consumers']))
 (ROOT/'notes/MARATHON94_20261106.md').write_text('# Marathon94, step1131\n\nStart 2026-11-06T14:58:55Z. Hard limit12,600 measured awake seconds; serial execution. Stage0 pins/reservations complete, Eye imports0.\n')
 (ROOT/'notes/pending/step1131_IDEAS_ROWS.md').write_text('# Step1131 lane2 handoff\n\nMarathon94 develops new puzzle mechanisms in the leading letter-permutation and repeated-source families. Eye packet access remains conditional on exact mask admission, controls, sealed power and a pushed freeze.\n')
 clock('stage0_complete',records=inv['records']);checkpoint('stage0 pins fail-closed reservations and novelty')
if __name__=='__main__':main()
