"""Fail-closed exact administrative audit; never import the Eye packet."""
from nf1138_common import *
STEPS={1004,*range(1006,1139)}
DENY=['m95_1137','marathon95_1137','1137','cn1134','cribname_1134','cy1135','coresynth_1135','1134','1135','joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','kc1106','kclass','lt1105','lettertick','kt1110','nt1113','nametree','ktier','tt1111','pc1118','ks1119','1118','1119','1066','1122','1123','1124','1127','1128','1129','cb1127','cb1129','dr1128','cs1122','fs1123','fs1124','/generated/','/raw/','/truth/','/answers/']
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
        for step in range(1130,1139):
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
    from nf1138_models import actions,MODELS
    clock('stage0_before')
    inv=audit();chosen=[i for i in range(38000,80000)if i not in inv['ids']][:160]
    write(R/'RESERVATIONS1138.json',dict(status='RESERVED_BEFORE_CONTENT',required_steps=sorted(STEPS),audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},reserved_ids=chosen,used_ids=[],source_law='Fresh local random synthetic alphabet packets, no public prose needed for legality power. IDs reserved only for conditional owner gate.',seeds=dict(plants=[1138100000,1138100001],strict_null=list(range(1138150000,1138150004)),Eye_null=list(range(1138300000,1138300004)),gate=list(range(1138400000,1138400004)),gate_null=list(range(1138450000,1138450004)))))
    files=['notes/NAMEFREE_20261106.md','notes/MARATHON93_20261106.md','notes/REJOIN93_20261106.md','scripts/nf1136_common.py','scripts/nf1136_models.py','scripts/nf1136_circuit.py','scripts/nf1136_controls.py','scripts/nf1136_ladder.py','scripts/nf1136_sources.py','scripts/rj1130_sources.py','scripts/m86_1084_nulls.py','results/namefree_1136_20261106/CONTROLS1136.json','results/namefree_1136_20261106/LADDER1136.json','results/rejoin93_1130_20261106/FREE_CERTIFICATES1130.json','results/rejoin93_1130_20261106/REJOIN1130.json']
    owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0]
    status=ROOT/'results/lettertick_1105_20261106/RUNNER_STATUS_FINAL1105.json'
    write(R/'LONG_JOB_STATUS1138.json',dict(read_only=True,administrative_receipt=pin(status),status=read(status),running_job_or_clone_or_bulk_access=False,qualification='Historical status receipt only; no live process audit or result collection.'))
    write(R/'PINS1138.json',dict(start_utc=START.isoformat(),hard_limit_seconds=12600,stage_deadlines=[900,4200,7200,9000,11400,12600],workers=1,threads=1,files=[pin(p)for p in files],action_tables=[dict(model=m,mechanical=k,sha256=hashlib.sha256(json.dumps(actions(m,k),separators=(',',':')).encode()).hexdigest(),distinct=len(set(actions(m,k))))for m in MODELS if m!='PREFIX_FOLD'for k in range(4)],framed_packet_metadata_sha256=PACKET_SHA,no_Eye_read=True,owner_rule=owner,owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),owned=['scripts/nf1138_*','generated/nf1138/','results/namefree2_1138_20261106/','notes/NAMEFREE2_20261106.md','notes/pending/step1138_IDEAS_ROWS.md']))
    (ROOT/'notes/NAMEFREE2_20261106.md').write_text('# NAMEFREE2 — step1138\n\nStart 2026-11-06T17:35:57Z; 12,600 second cap. Synthetic-only until a powered ladder and pushed FREEZE1138.\n')
    (ROOT/'notes/pending/step1138_IDEAS_ROWS.md').write_text('# Step1138 lane3 handoff\n\nAn exact prefix compatibility table is being checked for the free-naming puzzle circuit. Synthetic power controls precede any Eye legality run.\n')
    clock('stage0_complete',observations=inv['observations']);checkpoint('stage0 pins, freshness and reservations')
if __name__=='__main__':main()
