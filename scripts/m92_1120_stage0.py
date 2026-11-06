"""Exact-path, fail-closed administrative audit before any Eye payload access."""
from m92_1120_common import *
STEPS={1004,*range(1006,1121)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','kc1106','kclass','lt1105','lettertick','kt1110','nt1113','nametree','ktier','tt1111','pc1118','ks1119','1118','1119','1066','/generated/','/raw/','/truth/','/answers/']
TAGS=['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION','FRESHNESS','MODELS','FREEZE','PROTOCOL','PINS','SELECTOR','SCORER']
def allowed(p):
 return len(Path(p).parts)==3 and p.startswith('results/') and not any(v in p.lower() for v in DENY) and bool(re.search('|'.join(TAGS),Path(p).name,re.I)) and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I) and any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p) for n in STEPS)
def audit():
 subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
 # Discovery is an already recorded exact-path inventory, never a recursive
 # listing of results/data. Reject before even attempting a content lookup.
 prior=read(ROOT/'generated/m91_1114/freshness_inventory.json')
 candidates={r['path'] for r in prior['files']}
 candidates.update('results/marathon91_1114_20261106/'+n for n in ['RESERVATIONS1114.json','PINS1114.json','PILOT_SOURCES1114.json','LANGUAGE1114.json'])
 candidates.update('results/m91whole_1117_20261106/'+n for n in ['RESERVATIONS1117.json','PINS1117.json','PILOT_SOURCES1117.json','LANGUAGE1117.json'])
 candidates.add('results/marathon92_1120_20261106/RESERVATIONS1120.json')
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
 return dict(heads=heads,observations=len(rows),unique_blobs=len(seen),coverage=sorted(coverage),missing_steps=sorted(STEPS-coverage),inventory=pin(G/'freshness_inventory.json'),filter=DENY,allowlist_tags=TAGS,ids=sorted(ids),hashes=sorted(hashes),discovery='Exact administrative paths from the 1114 recorded inventory, plus five explicitly named 1114/1117 paths. No results/data directory or filename traversal.',qualification='Conditional on accessible committed metadata. All 1066 aliases and running 1118/1119 namespaces excluded before access. Missing/protected descriptors confer no freshness assurance.')
def main():
 clock('stage0_before')
 tests={'results/x/RESERVATIONS1066.json':False,'results/pc1118/RESERVATIONS1118.json':False,'results/ks1119/RESERVATIONS1119.json':False,'results/m69_queue_1082/RESERVATIONS1082.json':False,'results/m91whole_1117_20261106/RESERVATIONS1117.json':True,'results/x/EYE_SOURCE1100.json':False}
 assert all(allowed(p)==v for p,v in tests.items())
 inv=audit();chosen=[i for i in range(20000,80000) if i not in inv['ids']][:320]
 write(R/'RESERVATIONS1120.json',dict(status='RESERVED_BEFORE_CONTENT',required_steps=sorted(STEPS),audit={k:v for k,v in inv.items() if k not in ['ids','hashes']},reserved_ids=chosen,used_ids=[],filter_tests=tests,seeds=dict(pilot=1120200000,pilot_null=1120250000,Eye_null=list(range(1120300000,1120300004)),gate=1120400000,gate_null=1120450000),source_rule='First two eligible from reserved IDs0:80 for pilot; first four eligible from80:160 for gate. No outcome redraw.'))
 prior=read(ROOT/'results/m91whole_1117_20261106/PINS1117.json')
 files=[p['path'] for p in prior['files']]+['scripts/m91w1117_census.cpp','scripts/m91w1117_isoinv.py','scripts/m91w1117_core.py','scripts/m91w1117_core_literal.cpp','results/m91whole_1117_20261106/CORE_ANATOMY1117.json','results/m91whole_1117_20261106/CORE_SUPPLEMENT1117.json','results/unarydeath_1100_20261106/UNARY_SCREEN1100.json','results/deckfamily_1107_20261106/CORE_ATLAS1107.json','results/marathon90_1108_20261106/ATLAS1108.json']
 files=[p for p in files if (ROOT/p).exists()]
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0]
 write(R/'PINS1120.json',dict(start_utc=START.isoformat(),hard_limit_seconds=12600,stage_deadlines=[900,2700,4800,7200,9300,11100,12600],workers=1,threads=1,files=[pin(p) for p in files],framed_packet_sha256=PACKET_SHA,owner_rule=owner,owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),selector_table_sha256=TABLE_SHA,A27_v3_sha256=V3_SHA,Eye_reads=0,prohibited=DENY,scope='Stages1-2 certified invariant cores only, no packet reconstruction. Protected1118/1119 and1066 aliases excluded.'))
 (ROOT/'notes/MARATHON92_20261106.md').write_text('# Marathon92 — step1120\n\nStart2026-11-06T10:31:21Z; 12600 measured awake seconds, one worker. Stage0 pins and source reservations; no Eye packet access.\n')
 (ROOT/'notes/pending/step1120_IDEAS_ROWS.md').write_text('# Step1120 lane3 handoff\n\nMarathon92 screens cumulative-ring designs against certified cores before synthetic power tests. Eye access requires a pushed freeze and POWERED verdict.\n')
 clock('stage0_complete',observations=inv['observations']);checkpoint('stage0 pins and exact-path source reservations')
if __name__=='__main__':main()
