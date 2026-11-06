"""Fail-closed exact administrative audit; never import the Eye packet."""
from nf1136_common import *
STEPS={1004,*range(1006,1137)}
DENY=['cn1134','cribname_1134','cy1135','coresynth_1135','1134','1135','joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','kc1106','kclass','lt1105','lettertick','kt1110','nt1113','nametree','ktier','tt1111','pc1118','ks1119','1118','1119','1066','1122','1123','1124','1127','1128','1129','cb1127','cb1129','dr1128','cs1122','fs1123','fs1124','/generated/','/raw/','/truth/','/answers/']
TAGS=['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION','FRESHNESS','MODELS','FREEZE','PROTOCOL','PINS','SELECTOR','SCORER']
def allowed(p):
    return len(Path(p).parts)==3 and p.startswith('results/') and not any(v in p.lower() for v in DENY) and bool(re.search('|'.join(TAGS),Path(p).name,re.I)) and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I) and any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p) for n in STEPS)
def audit():
    prior=read(ROOT/'generated/rj1130/freshness_inventory.json')
    candidates={r['path'] for r in prior['files']}
    for directory,step in [('marathon92_1120_20261106',1120),('widen_1121_20261106',1121),('derive_1125_20261106',1125),('marathon93_1126_20261106',1126)]:
        candidates.update(f'results/{directory}/{tag}{step}.json' for tag in ['RESERVATIONS','PINS','PILOT_SOURCES','LANGUAGE'])
    for d in (ROOT/'results').iterdir():
        if not d.is_dir() or any(x in str(d).lower() for x in DENY): continue
        for step in range(1130,1137):
            if re.search(r'(?<!\d)'+str(step)+r'(?!\d)',d.name):
                candidates.update('results/'+d.name+'/'+tag+str(step)+'.json' for tag in ['RESERVATIONS','PINS','PILOT_SOURCES','SOURCE','FREEZE','PROTOCOL'])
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
    from nf1136_models import actions,MODELS
    clock('stage0_before')
    inv=audit();chosen=[i for i in range(36000,80000)if i not in inv['ids']][:160]
    write(R/'RESERVATIONS1136.json',dict(status='RESERVED_BEFORE_CONTENT',required_steps=sorted(STEPS),audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},reserved_ids=chosen,used_ids=[],source_law='First two eligible English continuous-prose books among first80IDs; inherited fetch criteria >25000 normalized characters, nonverse/reference title, >=.45 long-line fraction. No outcome redraw. Next80 for gate.',seeds=dict(pilot=[1136100000,1136100001],pilot_null=[1136150000,1136150001],Eye_null=list(range(1136300000,1136300004)),gate=list(range(1136400000,1136400004)),gate_null=list(range(1136450000,1136450004)))))
    files=['notes/REJOIN93_20261106.md','scripts/m93_1126_models.py','scripts/m93_1126_engine.py','scripts/rj1130_models.py','scripts/rj1130_free_sat.py','results/rejoin93_1130_20261106/REJOIN1130.json','results/rejoin93_1130_20261106/FREE_CONTROLS1130.json','results/rejoin93_1130_20261106/FREE_PILOT1130.json','results/rejoin93_1130_20261106/FREE_EYE1130.json','scripts/c1k1_eye_frame933.py','scripts/m86_1084_nulls.py','scripts/m85_1079_nulls.py','scripts/rt1065_controls.py','scripts/rt1065_screen.py','scripts/rt1065_native.cpp','results/free_select_1076_20261105/SELECTOR1076.json','results/free_select_1076_20261105/SCORER1076.json']
    tables=[dict(model=m,mechanical=k,sha256=hashlib.sha256(json.dumps(actions(m,k),separators=(',',':')).encode()).hexdigest(),distinct=len(set(actions(m,k))))for m in MODELS if m!='PREFIX_FOLD'for k in range(4)]
    owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0]
    write(R/'PINS1136.json',dict(start_utc=START.isoformat(),hard_limit_seconds=12600,stage_deadlines=[900,4500,7200,9600,11700,12600],workers=1,threads=1,files=[pin(p)for p in files],action_tables=tables,framed_packet_metadata_sha256=PACKET_SHA,no_Eye_read=True,selector_table_sha256=TABLE_SHA,A27_v3_sha256=V3_SHA,owner_rule=owner,owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),owned=['scripts/nf1136_*','generated/nf1136/','results/namefree_1136_20261106/','notes/NAMEFREE_20261106.md','notes/pending/step1136_IDEAS_ROWS.md']))
    diag=[]
    for label in ['free_pilot_STABLE_EXTRACT_0','free_pilot_STABLE_EXTRACT_1','free_pilot_null_STABLE_EXTRACT_0','free_pilot_null_STABLE_EXTRACT_1','free_Eye_STABLE_EXTRACT']:
        p=ROOT/'generated/rj1130/outputs'/(label+'.json');o=read(p)
        diag.append(dict(label=label,receipt=pin(p),status=o['status'],keys=o['keys'],seconds=o['seconds'],settings=o['settings']))
    write(R/'DIAGNOSIS1130.json',dict(rows=diag,diagnosis='Old solver proposes full83x83permutations, replays until illegal, and learns necessary prefix nogoods. No direct transition circuit. Candidate counts and shortest-body depths measure overhead; completed negative settings do not imply packet completion. No rerun or Eye input access.'))
    (ROOT/'notes/NAMEFREE_20261106.md').write_text('# NAMEFREE — step1136\n\nStart2026-11-06T16:37:12Z;12600second cap. Synthetic-only until conditional Stage4.\n')
    (ROOT/'notes/pending/step1136_IDEAS_ROWS.md').write_text('# Step1136 lane3 handoff\n\nA direct card-origin equality circuit tests arbitrary naming for the Marathon93puzzle operators. Controls and a frozen synthetic pilot precede any Eye input.\n')
    clock('stage0_complete',observations=inv['observations']);checkpoint('stage0 pins, reservations and old-arm diagnosis')
if __name__=='__main__':main()
