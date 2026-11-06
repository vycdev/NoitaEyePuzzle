"""Exact named metadata inventory; deny before any content lookup."""
from dv1125_common import *
STEPS={1004,*range(1006,1126)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','kc1106','kclass','lt1105','lettertick','kt1110','nt1113','nametree','ktier','tt1111','pc1118','ks1119','1118','1119','1066','1122','1123','1124','cs1122','fs1123','fs1124','/generated/','/raw/','/truth/','/answers/']
TAGS=['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION','FRESHNESS','MODELS','FREEZE','PROTOCOL','PINS','SELECTOR','SCORER']
def allowed(p):
    return len(Path(p).parts)==3 and p.startswith('results/') and not any(v in p.lower() for v in DENY) and bool(re.search('|'.join(TAGS),Path(p).name,re.I)) and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I) and any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p) for n in STEPS)
def audit():
    prior=read(ROOT/'generated/m92_1120/freshness_inventory.json')
    candidates={r['path'] for r in prior['files']}
    for directory,step in [('marathon92_1120_20261106',1120),('widen_1121_20261106',1121)]:
        candidates.update(f'results/{directory}/{tag}{step}.json' for tag in ['RESERVATIONS','PINS','PILOT_SOURCES','LANGUAGE'])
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
            assert all(allowed(p) for p in safe),'ALLOWLIST_BEFORE_CONTENT'
            raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n' for p in safe).encode());pos=0
            for p in safe:
                assert allowed(p),'ALLOWLIST_BEFORE_CONTENT'
                end=raw.index(b'\n',pos);header=raw[pos:end];pos=end+1
                if header.endswith(b' missing'):missing.append(dict(lane=lane,ref=ref,path=p));continue
                size=int(header.split()[-1]);data=raw[pos:pos+size];pos+=size+1;h=hashlib.sha256(data).hexdigest()
                rows.append(dict(lane=lane,ref=ref,path=p,sha256=h,bytes=size));coverage.update(n for n in STEPS if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p))
                if h not in seen:
                    seen.add(h)
                    try:walk(json.loads(data))
                    except ValueError:pass
    write(G/'freshness_inventory.json',dict(files=rows,ids=sorted(ids),hashes=sorted(hashes),missing=missing,exact_candidate_paths=safe))
    return dict(observations=len(rows),unique_blobs=len(seen),heads=heads,coverage=sorted(coverage),missing_steps=sorted(STEPS-coverage),excluded=DENY,ids=sorted(ids),hashes=sorted(hashes),inventory=pin(G/'freshness_inventory.json'),qualification='Exact paths inherited from1120 recorded inventory, supplemented with eight named1120/1121 administrative paths. Protected and running namespaces excluded before content access; absent/protected coverage supplies no freshness assurance.')
def main():
    clock('stage0_before')
    tests={'results/x/RESERVATIONS1066.json':False,'results/fs1124/RESERVATIONS1124.json':False,'results/cs1122/RESERVATIONS1122.json':False,'results/m69_queue_1082/RESERVATIONS1082.json':False,'results/widen_1121_20261106/RESERVATIONS1121.json':True,'results/x/EYE_SOURCE1100.json':False}
    assert all(allowed(p)==v for p,v in tests.items())
    inv=audit();chosen=[i for i in range(25000,80000) if i not in inv['ids']][:320]
    write(R/'RESERVATIONS1125.json',dict(status='RESERVED_BEFORE_CONTENT',required_steps=sorted(STEPS),audit={k:v for k,v in inv.items() if k not in ['ids','hashes']},reserved_ids=chosen,used_ids=[],filter_tests=tests,source_law='First four eligible prose sources in first80 reservations, no outcome redraw.',seeds=dict(control=list(range(1125100000,1125100004)),pilot=list(range(1125200000,1125200004)),pilot_null=list(range(1125250000,1125250004)),Eye_null=list(range(1125300000,1125300004)),gate=list(range(1125400000,1125400004)),gate_null=list(range(1125450000,1125450004)))))
    files=['scripts/m92_1120_'+x for x in ['models.py','census.cpp','cert.cpp','core.cpp','literal.cpp','solver.py','sources.py','measure.py']]
    files+=['scripts/m91_1114_models.py','scripts/m91w1117_core.py','scripts/m86_1084_nulls.py','scripts/m85_1079_nulls.py','scripts/m86_1084_source.py','scripts/rt1065_controls.py','scripts/c1k1_eye_frame933.py','scripts/fs1076_selector.py','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','results/free_select_1076_20261105/SELECTOR1076.json','results/free_select_1076_20261105/SCORER1076.json']
    prior=read(ROOT/'results/marathon92_1120_20261106/PINS1120.json')
    owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0]
    write(R/'PINS1125.json',dict(start_utc=START.isoformat(),hard_limit_seconds=12600,stage_deadlines=[900,3900,6000,9000,11400,12600],workers=1,threads=1,python=sys.executable,files=[pin(p) for p in files],framed_packet_sha256=PACKET_SHA,framing='933/959, remove c0; metadata only',owner_rule=owner,owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),selector_table_sha256=prior['selector_table_sha256'],A27_v3_sha256=prior['A27_v3_sha256'],Eye_packet_imports=0,owned=['scripts/dv1125_*','generated/dv1125/','results/derive_1125_20261106/','notes/DERIVE_20261106.md','notes/pending/step1125_IDEAS_ROWS.md']))
    (ROOT/'notes/DERIVE_20261106.md').write_text('# DERIVE — unknown codebook and derived charts, step1125\n\nStart 2026-11-06T13:45:36Z; 12,600 measured awake seconds. Stage0 pins and reservations; no Eye packet import.\n')
    (ROOT/'notes/pending/step1125_IDEAS_ROWS.md').write_text('# Step1125 lane3 handoff\n\nAn unknown codebook and its derived body charts are tested together against committed puzzle facts. Full Eye access remains conditional on controls, a powered pilot and a pushed freeze.\n')
    clock('stage0_complete',observations=inv['observations']);checkpoint('stage0 exact-path pins and source reservations')
if __name__=='__main__':main()
