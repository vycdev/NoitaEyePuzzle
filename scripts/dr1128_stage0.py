"""Step1128 fail-closed administrative reservations and premise pins."""
import sys
sys.dont_write_bytecode = True
from dr1128_common import *
STEPS={1004,*range(1006,1129)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','kc1106','kclass','lt1105','lettertick','kt1110','nt1113','nametree','ktier','tt1111','1066','cb1127','m93_1126','cribbatch_1127','marathon93_1126','derive2_1128','/generated/','/raw/','/truth/','/answers/']
TAGS=['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION','FRESHNESS','MODELS','FREEZE','PROTOCOL','PINS','SELECTOR','SCORER']
def allowed(p):
    return len(Path(p).parts)==3 and p.startswith('results/') and not any(v in p.lower() for v in DENY) and bool(re.search('|'.join(TAGS),Path(p).name,re.I)) and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I) and any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p) for n in STEPS)
def audit():
    prior=read(ROOT.with_name('NoitaEyePuzzle-lane3')/'generated/dv1125/freshness_inventory.json')
    paths={r['path'] for r in prior['files']}
    # Filename inventory only; all content is filtered before batch access.
    names=subprocess.check_output(['git','ls-files','results/*/RESERVATIONS*.json','results/*/PILOT_SOURCES*.json','results/*/SOURCES*.json','results/*/BOOK*.json','results/*/FRESHNESS*.json'],text=True,cwd=ROOT).splitlines()
    paths.update(names);safe=sorted(p for p in paths if allowed(p));assert all(allowed(p) for p in safe)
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
    clock('stage0_before')
    inv,ids=audit();reserved=[i for i in range(26000,80000) if i not in ids][:320]
    write(R/'RESERVATIONS1128.json',dict(status='RESERVED_BEFORE_CONTENT',required_steps=sorted(STEPS),audit=inv,prior_used_or_reserved_ids=sorted(ids),reserved_ids=reserved,used_ids=[],books=[],qualification='Freshness covers accessible exact administrative paths only; protected or absent descriptors supply no assurance. 1126/1127 active namespaces are denied. This step reserves before any prose read.',seeds=dict(control=list(range(1128100000,1128100004)),pilot=list(range(1128200000,1128200004)),pilot_null=list(range(1128250000,1128250004)),Eye_null=list(range(1128300000,1128300004)),gate=list(range(1128400000,1128400004)),gate_null=list(range(1128450000,1128450004)))))
    prior=read(ROOT/'results/derive_1125_20261106/PINS1125.json');paths=[p['path'] for p in prior['files']]
    paths += subprocess.check_output(['git','ls-files','scripts/dv1125_*','results/derive_1125_20261106/*.json'],cwd=ROOT,text=True).splitlines()
    paths += ['scripts/fs1124_harness.py','scripts/fs1124_worker.py','scripts/fs1124_common.py','scripts/m92_1120_models.py','results/marathon92_1120_20261106/EYE_CENSUS1120.json']
    owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0]
    write(R/'PINS1128.json',dict(start_utc=START.isoformat(),hard_limit_seconds=12600,stage_deadlines=[900,4200,6000,8700,11100,12600],workers=1,threads=1,python=sys.executable,files=[pin(p) for p in sorted(set(paths))],framed_packet_sha256=PACKET_SHA,framing='933/959 remove c0; pinned metadata only; no packet read/hash',P_D_rule='P=[0,D[0],...,D[26],ascending nonzero complement]; G1 orders tail, G2 frees it; identity before49, body b uses P^b afterwards',owner_rule=owner,owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),selector_table_sha256=prior['selector_table_sha256'],A27_v3_sha256=prior['A27_v3_sha256'],Eye_packet_imports=0,owned=['scripts/dr1128_*','generated/dr1128/','results/derive2_1128_20261106/','notes/DERIVE2_20261106.md','notes/pending/step1128_IDEAS_ROWS.md']))
    (ROOT/'notes/DERIVE2_20261106.md').write_text('# DERIVE2, step1128\n\nStart 2026-11-06T14:31:11Z; 12,600 measured awake seconds. Stage0 pins and reservations completed; no Eye import.\n')
    (ROOT/'notes/pending/step1128_IDEAS_ROWS.md').write_text('# Step1128 lane2 handoff\n\nThe corrected derived-chart master is being requalified. No Eye import or decode has occurred.\n')
    clock('stage0_complete',records=inv['records']);checkpoint('stage0 pins and fail-closed reservations')
if __name__=='__main__':main()
