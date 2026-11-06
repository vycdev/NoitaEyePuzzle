"""Fail-closed exact administrative paths, reservations before any prose."""
from m95_1137_common import *
STEPS={1004,*range(1006,1138)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','1066','/generated/','/raw/','/truth/','/answers/']
def allowed(p):
    return len(Path(p).parts)==3 and p.startswith('results/') and not any(s in p.lower() for s in DENY) and bool(re.fullmatch(r'RESERVATIONS\w*\.json',Path(p).name,re.I)) and any(re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p) for n in STEPS)
def audit():
    # Names come from previously asserted administrative indexes, not a
    # recursive search of research output or private directories.
    prior=read(ROOT/'results/cribname_1134_20261106/RESERVATIONS1134.json')
    older=read(ROOT/'results/edgemask_1133_20261106/RESERVATIONS1133.json')
    ids=set(older['prior_used_or_reserved_ids'])|set(older['reserved_ids'])|set(prior['reserved_ids'])|set(prior['used_ids'])
    candidates=set(prior['audit']['exact_candidate_paths'])
    for folder,n in [('cribname_1134_20261106',1134),('edgemask_1133_20261106',1133),('coresynth_1135_20261106',1135),('namefree_1136_20261106',1136)]:
        candidates.add(f'results/{folder}/RESERVATIONS{n}.json')
    safe=sorted(p for p in candidates if allowed(p));rows=[];coverage=set();hashes=set();heads=[];seen=set()
    def walk(x,key=''):
        if isinstance(x,dict):
            for k,v in x.items():walk(v,k.lower())
        elif isinstance(x,list):
            if any(s in key for s in ['book','used_ids','reserved_ids','source_ids','reserved_or_used','candidate_ids','retired_used']):ids.update(int(v) for v in x if isinstance(v,(str,int)) and str(v).isdigit())
            for v in x:walk(v,key)
        elif isinstance(x,int) and key in ['book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id']:ids.add(x)
        elif isinstance(x,str):
            ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_|A30_)(\d{3,6})',x)));hashes.update(re.findall(r'\b[0-9a-f]{64}\b',x))
    for lane in range(1,16):
        root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}')
        if not (root/'.git').exists():continue
        refs=['HEAD','origin/main'] if lane==1 else ['HEAD']
        for ref in refs:
            head=subprocess.check_output(['git','rev-parse',ref],cwd=root,text=True).strip();heads.append(dict(lane=lane,ref=ref,head=head))
            assert all(allowed(p) for p in safe)
            raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n' for p in safe).encode());pos=0
            for p in safe:
                assert allowed(p),'ALLOWLIST_BEFORE_CONTENT'
                end=raw.index(b'\n',pos);header=raw[pos:end];pos=end+1
                if header.endswith(b' missing'):continue
                size=int(header.split()[-1]);data=raw[pos:pos+size];pos+=size+1;h=hashlib.sha256(data).hexdigest()
                rows.append(dict(lane=lane,head=head,path=p,sha256=h,bytes=size));coverage.update(n for n in STEPS if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',p))
                if h not in seen:
                    seen.add(h);walk(json.loads(data))
    write(G/'freshness_inventory.json',dict(files=rows,ids=sorted(ids),hashes=sorted(hashes),heads=heads))
    reserved=[b for b in range(52000,80000) if b not in ids][:320]
    write(R/'RESERVATIONS1137.json',dict(status='RESERVED_BEFORE_SOURCE_CONTENT',reserved_ids=reserved,used_ids=[],required_steps=sorted(STEPS),prior_used_or_reserved_ids=sorted(ids),observations=len(rows),unique_blobs=len(seen),covered_steps=sorted(coverage),missing_or_protected_steps=sorted(STEPS-coverage),exact_candidate_paths=safe,protected=DENY,heads=heads,inventory=pin(G/'freshness_inventory.json'),qualification='Only accessible committed metadata assures freshness; missing/protected steps are disclosed. Running1135/1136: reservation metadata only, never scientific results. Explicit used_ids parsed recursively.',seeds=dict(pilot=list(range(1137100000,1137100002)),pilot_null=list(range(1137150000,1137150004)),Eye_null=list(range(1137300000,1137300004)),gate=list(range(1137400000,1137400004)),gate_null=list(range(1137450000,1137450004)))))
def fold(label):
    raw=(ROOT/'notes/IDEAS.md').read_bytes();rows=[];deferred=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        step=int(re.search(r'step(\d+)',p.name)[1]);rel=str(p.relative_to(ROOT))
        log=subprocess.check_output(['git','log','origin/main','--format=%H %s','--grep='+str(step)],text=True)
        closes=[s for s in log.splitlines() if re.search(r'final.*(close|deliver|report|audit|verification)|closeout|handoff|closing|stage5',s,re.I)]
        if not closes:deferred.append(dict(path=rel,reason='Not final on origin/main; payload unread'));continue
        blob=subprocess.check_output(['git','show','origin/main:'+rel]);dest=G/'ledger_folds'/label/p.name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(blob)
        if blob not in raw:raw+=b'\n\n'+blob
        rows.append(dict(path=rel,final_commit=closes[0].split()[0],saved=pin(dest)));p.unlink()
    if rows:(ROOT/'notes/IDEAS.md').write_bytes(raw)
    write(R/f'LEDGER_FOLD_{label.upper()}1137.json',dict(rows=rows,deferred=deferred))
    return rows
def main():
    clock('stage0_before');audit()
    files=['scripts/ud1100_screen.py','scripts/ud1100_checker.py','scripts/m81_1054_model.py','scripts/m81_1054_screen.py','scripts/em1133_core.py','scripts/em1133_masksat.py','scripts/ks1119_sources.py','scripts/m86_1084_nulls.py','scripts/rt1065_screen.py','scripts/rt1065_native.cpp','scripts/fs1076_selector.py','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','scripts/c1k1_eye_frame933.py','results/unarydeath_1100_20261106/UNARY_SCREEN1100.json','results/derive_1125_20261106/CORE_INPUTS1125.json','results/edgemask_1133_20261106/PINS1133.json','results/free_select_1076_20261105/SELECTOR1076.json','results/free_select_1076_20261105/SCORER1076.json','results/coresynth_1135_20261106/GRAMMAR1135.json','results/coresynth_1135_20261106/GRAMMAR1135.md']
    core=read(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json');assert len(core['union_facts'])==241
    owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0]
    write(R/'PINS1137.json',dict(start_utc=START.isoformat(),hard_limit_seconds=12600,stage_deadlines_seconds=[900,3000,6000,8400,11100,12600],files=[pin(p) for p in files],packet_sha256_metadata_only=PACKET_SHA,framing='933/959 opener-stripped nine independently reset bodies',Eye_reads=0,Eye_hashes=0,owner_rule=owner,owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),core_facts=241,certificates=26,workers=1,threads=1,owned=['scripts/m95_1137_*','generated/m95_1137/','results/marathon95_1137_20261106/','notes/MARATHON95_20261106.md','notes/IDEAS.md','data/research-map.json','research-map.html','final pending ledger handoffs']))
    folded=fold('initial')
    (ROOT/'notes/MARATHON95_20261106.md').write_text('# Marathon95 — step1137\n\nStart2026-11-06T17:07:40Z; hard12,600charged seconds. One serial worker/thread. Stage0 reservations and pins complete; Eye reads/hashes0.\n')
    if folded:
        subprocess.run([PY,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
    clock('stage0_complete',folded=len(folded))
    checkpoint('stage0 pins reservations and final handoffs',extra=['notes/IDEAS.md','research-map.html',*[r['path'] for r in folded]])
if __name__=='__main__':main()
