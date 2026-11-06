"""Fail-closed exact administrative audit; never import the Eye packet."""
from m93_1126_common import *
STEPS={1004,*range(1006,1127)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','kc1106','kclass','lt1105','lettertick','kt1110','nt1113','nametree','ktier','tt1111','pc1118','ks1119','1118','1119','1066','1122','1123','1124','cs1122','fs1123','fs1124','/generated/','/raw/','/truth/','/answers/']
TAGS=['RESERV','SOURCE','BOOK','CORPUS','USAGE','SELECTION','FRESHNESS','MODELS','FREEZE','PROTOCOL','PINS','SELECTOR','SCORER']
def allowed(p):
    return len(Path(p).parts)==3 and p.startswith('results/') and not any(v in p.lower() for v in DENY) and bool(re.search('|'.join(TAGS),Path(p).name,re.I)) and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I) and any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p) for n in STEPS)
def audit():
    prior=read(ROOT/'generated/dv1125/freshness_inventory.json')
    candidates={r['path'] for r in prior['files']}
    for directory,step in [('marathon92_1120_20261106',1120),('widen_1121_20261106',1121),('derive_1125_20261106',1125),('marathon93_1126_20261106',1126)]:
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
    tests={'results/x/RESERVATIONS1066.json':False,'results/fs1124/RESERVATIONS1124.json':False,'results/cs1122/RESERVATIONS1122.json':False,'results/fs1123/RESERVATIONS1123.json':False,'results/m69_queue_1082/RESERVATIONS1082.json':False,'results/derive_1125_20261106/RESERVATIONS1125.json':True,'results/x/EYE_SOURCE1100.json':False}
    assert all(allowed(p)==v for p,v in tests.items())
    inv=audit();chosen=[i for i in range(27000,80000) if i not in inv['ids']][:320]
    write(R/'RESERVATIONS1126.json',dict(status='RESERVED_BEFORE_PROSE_CONTENT',required_steps=sorted(STEPS),audit={k:v for k,v in inv.items() if k not in ['ids','hashes']},reserved_ids=chosen,used_ids=[],filter_tests=tests,source_law='First two eligible prose sources from IDs0:80; next four from80:160 for gate. Source preflight only; no outcome redraw.',seeds=dict(pilot='1126200000+100*d+case',pilot_null='1126250000+100*d+case',Eye_null=list(range(1126300000,1126300004)),gate='1126400000+100*d+case',gate_null='1126450000+100*d+case')))
    files=['scripts/m91w1117_census.cpp','scripts/m91w1117_solver.py','scripts/m91w1117_core.py','scripts/m91w1117_models.py','scripts/m92_1120_models.py','scripts/m92_1120_solver.py','scripts/dv1125_model.py','scripts/dv1125_controls.py','scripts/m86_1084_nulls.py','scripts/m85_1079_nulls.py','scripts/rt1065_controls.py','scripts/m81_1054_model.py','scripts/m91_1114_source.py','scripts/c1k1_eye_frame933.py','scripts/fs1076_selector.py','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','results/free_select_1076_20261105/SELECTOR1076.json','results/free_select_1076_20261105/SCORER1076.json','results/unarydeath_1100_20261106/UNARY_SCREEN1100.json','results/derive_1125_20261106/CORE_INPUTS1125.json']
    owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0]
    cores=read(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json');assert cores['union_size']==241 and cores['certificate_count']==26
    lane2=ROOT.with_name('NoitaEyePuzzle-lane2');external=[]
    for rel in ['scripts/cd1089_solver.py','scripts/cd1089_models.py','scripts/cd1089_common.py','results/cribdeck_1089_20261106/PINS1089.json']:
        p=lane2/rel;external.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p),read_only=True))
    missing=[p for p in files if not (ROOT/p).exists()];files=[p for p in files if (ROOT/p).exists()]
    write(R/'PINS1126.json',dict(start_utc=START.isoformat(),hard_limit_seconds=12600,stage_deadlines=[1200,3600,6600,9000,11100,12600],workers=1,threads=1,python=sys.executable,files=[pin(p) for p in files],missing_optional_pins=missing,external_readonly=external,framed_packet_sha256=PACKET_SHA,framing='933/959, c0 removed; metadata only',owner_rule=owner,owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),selector_table_sha256=TABLE_SHA,A27_v3_sha256=V3_SHA,certified_core_facts=241,certificates=26,Eye_packet_imports=0,owned=['scripts/m93_1126_*','generated/m93_1126/','results/marathon93_1126_20261106/','notes/MARATHON93_20261106.md','notes/pending/step1126_IDEAS_ROWS.md']))
    novelty()
    (ROOT/'notes/MARATHON93_20261106.md').write_text('# Marathon93 — small puzzle mechanisms, step1126\n\nStart 2026-11-06T14:07:43Z; hard limit12,600 measured awake seconds. Stage0 pins and fail-closed reservations completed without Eye packet access.\n')
    (ROOT/'notes/pending/step1126_IDEAS_ROWS.md').write_text('# Step1126 lane3 handoff\n\nMarathon93 screens new small puzzle mechanisms outside the cumulative-ring, hidden-map deck, LETTER_TICK and form-menu lines. Full Eye access remains conditional on a powered pilot and a pushed freeze.\n')
    clock('stage0_complete',observations=inv['observations']);checkpoint('stage0 pins source reservations and novelty inventory')

def novelty():
    paths=[ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json',*sorted((ROOT/'notes').glob('*MARATHON*')),ROOT/'notes/M91WHOLE_20261106.md',ROOT/'notes/WIDEN_20261106.md',ROOT/'notes/DERIVE_20261106.md']
    paths=list(dict.fromkeys(paths));texts={str(p.relative_to(ROOT)):p.read_text() for p in paths if p.exists()}
    groups={
      'cumulative_ring_charts_and_codebooks':r'cumulative.ring|JUMP|derived.chart|codebook',
      'hidden_map_KTIER_LETTER_TICK':r'KTIER|LETTER_TICK|hidden.map|letter.tick',
      'deck_and_rack_actions':r'RAIL3|SD_SWAP|FOLD4|GRAYEJECT|APERTURECLIP|keyword.*rack|CL.actions|A4',
      'context_and_memory':r'QROW|TRIROW|WORDAGE|GAPLEASE|LOCALRANK|VOICE2|context|finite.memory|ancestry',
      'nonlinear_graph_and_groups':r'CARILLON|ANNEAL|RETE|VAULT|graph.embedding|AFFINE83|DIHEDRAL83|WALL9|PGL',
      'source_and_form_models':r'form.menu|form.template|source.law|heavy.repet|crib.menu|natural.opening',
      'coding_and_other':r'ANS|arithmetic.cod|Huffman|de.Bruijn|Feistel|sorting.network|riffle|queue|stack|hash|turtle|transpos'
    }
    hits={}
    for group,q in groups.items():
        rows=[]
        for p,t in texts.items():
            for m in re.finditer(q,t,re.I):
                a=t.rfind('\n',0,m.start())+1;b=t.find('\n',m.end());line=t[a:b if b>=0 else len(t)]
                rows.append(dict(path=p,line=t.count('\n',0,m.start())+1,excerpt=line[:450]))
        hits[group]=dict(total_hits=len(rows),examples=rows[:18])
    write(G/'novelty_full.json',dict(files=[pin(ROOT/p) for p in texts],groups=hits))
    write(R/'NOVELTY1126.json',dict(scope='Local normalized mechanism novelty only, not worldwide originality. Full exact ledger and map plus every earlier marathon note searched. Proposals must credit nearest families and cannot rename a gauge or rerun an old consumer.',files=[pin(ROOT/p) for p in texts],families=hits,forbidden=['cumulative ring with public or codebook-derived charts','KTIER hidden-map deck members','LETTER_TICK members','old form menu on old consumer'],packet_imports=0))
if __name__=='__main__':main()
