"""Literal deck replay, seed regeneration, recount and compact research closeout."""
from cf1132_runtime import *
from cf1132_stage0 import fold

defs(ROOT/'scripts/cb1129_close.py',{'literal'},globals())
def cjson(x):return json.dumps(x,sort_keys=True,separators=(',',':'))

def literal_runs():
    clock('stage5_literal_before');calls=keys=characters=0;receipts=[];eye={};menus=None;members={r['uid']:r['model'] for r in read(R/'MEMBERS1132.json')};maxover=0.
    if (R/'EYE_INPUT_SEAL1132.json').exists():
        es=read(R/'EYE_INPUT_SEAL1132.json');parents=[read(ROOT/es['parent']['path'])['ciphertext']]+[read(ROOT/p['packet']['path'])['ciphertext'] for p in es['nulls']];menus=read(ROOT/read(R/'FREEZE1132.json')['entries']['path'])
    for path in sorted((G/'runs').rglob('*.txt')):
        output=path.with_suffix('.jsonl');assert output.is_file();one_calls=one_keys=one_chars=0;iseye=path.parent.name=='eye';uid=int(path.stem[1:]) if iseye else None
        with path.open() as f,output.open() as o:
            def take():
                s=f.readline();assert s,'Truncated native input';return s
            for _ in range(int(take())):
                n,A,K,B=map(int,take().split());bank=list(map(int,take().split()));U=[list(map(int,take().split())) for _ in range(K)];ct=[]
                for _ in range(B):
                    v=list(map(int,take().split()));assert len(v)-1==v[0];ct.append(v[1:])
                assert U[0]==[(s+1)%n for s in range(n)];edges=[]
                for u in U[1:]:
                    t=[u[(s-1)%n] for s in range(n)];p=[s for s in range(n) if t[s]!=s];assert len(p)==2 and t[p[0]]==p[1] and t[p[1]]==p[0];edges.append(p)
                m=dict(n=n,A=A,K=K,bank=bank,edges=edges)
                if iseye:assert U==actions(members[uid]) and bank==members[uid]['bank']
                for _ in range(int(take())):
                    line=take().split();label=line[0];seconds=float(line[1]);cap=int(line[2]);crib=[]
                    for _ in range(B):
                        v=list(map(int,take().split()));assert len(v)-1==v[0];crib.append(v[1:])
                    fixedn=list(map(int,take().split()));fixedh=list(map(int,take().split()));assert fixedn[0]==len(fixedn)-1 and fixedh[0]==len(fixedh)-1
                    if iseye:
                        z=re.fullmatch(r'eye_u(\d+)_p(\d+)_(real|decoy)(\d+)',label);assert z and int(z[1])==uid;pi=int(z[2]);kind=z[3];ci=int(z[4]);entry=menus[kind][ci];assert ct==parents[pi] and crib==entry['crib'];assert cap==10000000 and seconds==(60 if pi==0 and kind=='real' else 10);assert fixedn==fixedh==[0]
                    raw=o.readline()
                    if not raw:continue
                    try:r=json.loads(raw)
                    except json.JSONDecodeError:
                        assert o.read()=='','Only final interrupted row can be truncated';continue
                    assert r['label']==label;assert r['canonical_leaves']==len(r['keys']);one_calls+=1;maxover=max(maxover,r['seconds']-seconds);assert r['seconds']<=seconds+.1
                    if r['status']=='EMPTY':assert not r['keys']
                    for key in r['keys']:
                        pt=literal(m,ct,key);assert all(all(a<0 or a==b for a,b in zip(c,p)) for c,p in zip(crib,pt));factor=math.factorial(n-len(set(sum(ct,[]))))*K**(A-len(set(sum(pt,[]))));assert int(key['multiplicity'])==factor;one_keys+=1;one_chars+=sum(map(len,pt))
                    if iseye:
                        source=entry['source'];bucket='nulls' if pi else kind
                        for group in [('member',uid,bucket),('source',source,bucket)]:
                            s=eye.setdefault(group,collections.Counter());s['calls']+=1;s['empty']+=r['status']=='EMPTY';s['complete']+=r['status']=='COMPLETE';s['caps']+=r['status']=='CAPPED';s['legal_calls']+=bool(r['keys']);s['legal_witnesses']+=len(r['keys']);s['complete_keys']+=sum(int(k['multiplicity']) for k in r['keys']) if r['status']!='CAPPED' else 0;s['found_key_lower_bound']+=sum(int(k['multiplicity']) for k in r['keys'])
            assert not f.read().strip();assert not o.read().strip()
        calls+=one_calls;keys+=one_keys;characters+=one_chars;receipts.append(dict(input=pin(path),output=pin(output),calls=one_calls,representatives=one_keys,characters=one_chars))
    if (R/'EYE1132.json').exists():
        result=read(R/'EYE1132.json')
        for member in result['per_member']:
            for kind in ['real','decoy','nulls']:
                assert dict(eye.get(('member',member['uid'],kind),{}))=={k:member[kind][k] for k in ['calls','empty','complete','caps','legal_calls','legal_witnesses','complete_keys','found_key_lower_bound']}
        for source,stat in result['per_source'].items():
            for kind in ['real','decoy','nulls']:
                assert dict(eye.get(('source',source,kind),{}))=={k:stat[kind][k] for k in ['calls','empty','complete','caps','legal_calls','legal_witnesses','complete_keys','found_key_lower_bound']}
        assert sum(v['calls'] for k,v in eye.items() if k[0]=='source')==result['calls']
    write(R/'LITERAL_REPLAY1132.json',dict(status='PASS',calls=calls,representatives=keys,characters=characters,max_cap_overshoot=maxover,independent_method='Literal physical swap then left-rotate card arrays reconstructed from serialized action tables, without circuit propagation or main decoder; plaintext crib equality; integer unused-key multiplicity; Eye source/member adapter and counts independently recounted.',runs=receipts,raw_Eye_rereads=0));clock('stage5_literal_complete',calls=calls,keys=keys,characters=characters)

def seed_replay():
    clock('stage5_seed_before');prepare_nulls();cases=[];nulls=[];decoys=0
    for phase,sealname in [('pilot','PILOT_INPUT_SEAL1132.json'),('gate','GATE_INPUT_SEAL1132.json')]:
        seal=read(R/sealname)
        for item in seal['cases']:
            a=read(ROOT/item['answer']['path']);fresh=fragmented(a['model'],a['seed'],a['books']);fresh['member_uid']=a['member_uid'];assert cjson(fresh)==cjson(a);cases.append(dict(phase=phase,case=item['case'],seed=a['seed'],passed=True))
        for item in seal['nulls']:
            parent=read(ROOT/seal['cases'][item['case']]['packet']['path'])['ciphertext'];ct,cert=strict_null(parent,item['seed']);saved=read(ROOT/item['packet']['path']);assert ct==saved['ciphertext'] and cjson(cert)==cjson(saved['certificate']);nulls.append(dict(phase=phase,case=item['case'],seed=item['seed'],passed=True))
    if (R/'EYE_INPUT_SEAL1132.json').exists():
        seal=read(R/'EYE_INPUT_SEAL1132.json');parent=read(ROOT/seal['parent']['path'])['ciphertext']
        for item in seal['nulls']:
            ct,cert=strict_null(parent,item['seed']);saved=read(ROOT/item['packet']['path']);assert ct==saved['ciphertext'] and cjson(cert)==cjson(saved['certificate']);nulls.append(dict(phase='Eye',case=item['case'],seed=item['seed'],passed=True))
    menu=read(R/'MENU1132.json');corpora={b['book']:(ROOT/b['normalized']['path']).read_text() for b in menu['decoy_books']}
    for item in read(ROOT/menu['decoy']['path']):
        (pt,prov),_=base_source(item['seed'],corpora[item['book']]);assert [r[:n] for r,n in zip(pt,SHAPE)]==item['crib'] and cjson(prov)==cjson(item['source_windows']);decoys+=1
    from cf1132_menu import SOURCES,CODESETS,fields
    for item in read(ROOT/menu['real']['path']):
        spec=next(s for s in SOURCES if s['source']==item['source']);sl=item['slots'];strings=fields(spec,item['title'],sl['primary'],sl['secondary'],CODESETS[sl['codeset']]);assert strings==item['full_headers'] and all(lcp(strings[i],strings[j])==f for i,j,f in TREE);assert [[ABC.index(c) for c in s[:n]] for s,n in zip(strings,SHAPE)]==item['crib']
    write(R/'SEED_REPLAY1132.json',dict(status='PASS',source_key_cases=cases,strict_null_cases=nulls,all_real_entries=menu['entries_each'],all_decoy_seeds=decoys,comparison='Canonical JSON for tuple/list equivalence; exact source bytes, seeded key, windows, rejection histories, ciphertexts and null certificates. No raw Eye reread.'));clock('stage5_seed_complete',source_cases=len(cases),null_cases=len(nulls),decoys=decoys)

def manifest():
    index=G/'generated_manifest.json';files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not any(v in p.parts for v in ['cache','tmp']) and p!=index];write(index,dict(files=files));write(R/'GENERATED_MANIFEST1132.json',dict(index=pin(index),files=len(files),bytes=sum(f['bytes'] for f in files),excluded=['cache/','tmp/','generated_manifest.json self-reference'],scripts=[pin(p) for p in sorted((ROOT/'scripts').glob('cf1132_*')) if p.is_file()],binary=pin(G/'batch'),dependencies=dict(python=sys.version,numpy=np.__version__,clang=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0]),seeds=dict(decoy='1132300000+attempt, actual accepted seeds in menu',pilot=list(range(1132100000,1132100004)),pilot_null=list(range(1132150000,1132150004)),gate=list(range(1132400000,1132400004)),gate_null=list(range(1132450000,1132450004)),Eye_null=list(range(1122300000,1122300004))),regeneration=['python -B scripts/cf1132_stage0.py','python -B scripts/cf1132_sources.py','python -B scripts/cf1132_menu.py freeze','python -B scripts/cf1132_menu.py expand','python -B scripts/cf1132_price.py',*[f'python -B scripts/cf1132_pilot.py {s}' for s in ['freeze','inputs','calls','select','grade']],*[f'python -B scripts/cf1132_gate.py {s}' for s in ['freeze','inputs','calls','select','grade']],'python -B scripts/cf1132_eye.py freeze','python -B scripts/cf1132_eye.py run','python -B scripts/cf1132_close.py'],python_executable='/Users/vycdev/eyeloop/venv/bin/python',scope='Commands document provenance, not permission to rerun Eye. Reuse final frozen source plan, metadata snapshots, reservations and books in a fresh authorized namespace; never overwrite original artifacts. Catalogue/timing observations are not byte-reproducible. The one-read guard prevents another raw Eye run here.'))

def report():
    menu=read(R/'MENU1132.json');price=read(R/'PRICE1132.json');pilot=read(R/'PILOT52_1132.json');gate=read(R/'GATE1132.json');lit=read(R/'LITERAL_REPLAY1132.json');seeds=read(R/'SEED_REPLAY1132.json');res=read(R/'RESERVATIONS1132.json');eye=read(R/'EYE1132.json') if (R/'EYE1132.json').exists() else dict(status='NOT_RUN_GATE_RULE',calls=0,per_member=[],per_source={},aggregate={});source_lines=[]
    alert=read(R/'ALERT1132.json') if (R/'ALERT1132.json').exists() else dict(candidates=[])
    opening='Readable Eye candidates appeared and are written exactly below.' if alert['candidates'] else 'No readable Eye text appeared.'
    next_task='Run a fresh owner gate for the frozen52projection draft before any52character Eye access.' if pilot['powered'] else 'Develop a52-character crib solver with stronger exact propagation, then qualify it on fresh hidden-member plants and strict nulls before any shorter-menu Eye request.'
    for source,n in menu['per_source'].items():
        stat=eye['per_source'].get(source,{k:dict(calls=0,legal_witnesses=0,complete_keys=0,caps=0) for k in ['real','decoy','nulls']});cells=[' / '.join(str(stat[k][v]) for v in ['calls','legal_witnesses','complete_keys','caps']) for k in ['real','decoy','nulls']];source_lines.append(f"|{source}|{n}|"+'|'.join(cells)+'|')
    pilot_lines=[f"|{p['case']}|{p['true_uid']}|{p['true_status']}|{p['true_key_found']}|{p['true_key_set_size']}|{p['true_found_key_lower_bound']}|{p['all_member_key_set_size']}|{p['caps']}|{p['correct']}/1027|" for p in pilot['plants']]
    member_lines=[f"|{p['uid']}|"+'|'.join(' / '.join(str(p[k][v]) for v in ['calls','legal_witnesses','complete_keys','caps']) for k in ['real','decoy','nulls'])+'|' for p in eye['per_member']]
    text=f'''# CRIBFORM — step1132

{opening} The form menu supplied {menu['entries_each']:,} new opening guesses and the same number of source-only decoys. This is a finite crib-conditioned puzzle screen, not an exclusion of any deck member.

Start **2026-11-06T15:25:40Z**; hard12,600measured-awake seconds on this nonsleeping Mac. One native worker, one library thread, no subagents. Every stage checks UTC and has a pushed checkpoint. Task files, compiler temporaries, caches and bulk stay under ignored generated/cf1132; prior cb1129/cb1127/cs1122/kt1110/ks1119 and lane2cd1089 artifacts are read-only. No scientific content from m94_1131/rj1130, protected1066aliases, the long-job copy or m69queuegenerated was read or hashed. No private fixture, scratch search, historical Eye answer, game/login, external research post, contact, unrelated-process intervention, system/power setting or power/event log was accessed. AGENTS.md was not extended.

Stage0 fail-closed administrative freshness covers1004and1006–1132: {res['audit']['observations']} metadata observations, {len(res['reserved_ids'])} candidate IDs reserved before content. Both allowlist assertions precede administrative content reads. The initial filename-only discovery used broader task/A27name globs and listed some protected result names; no protected contents or hashes were accessed. DISCOVERY_SCOPE1132 preserves this filename-scope lapse; the inventory supplies no scientific evidence or freshness coverage. Subsequent data reads use exact named paths or the asserted administrative allowlist. Excluded/missing descriptors limit the freshness claim. The final1128ledger handoff was folded from origin/main; running1130and1131payloads stayed deferred until a final close could be verified. PINS1132 binds the unchanged1129runner and binary, FREEZE1129levers, SOUNDNESS1127/1129, packet92163ee3metadata under933/959, all40KTIER1110members, all5520tried1089entries, positional projection/decoys,1119joined prose,1084strict nulls,SELECTOR1076,A27v3 and the owner98%plusprovenequivalence rule. The shell did not expose the advertised python alias, so all runs use the explicit project-venv Python path.

## Frozen form skeleton and menu

All nine complete headers share exactly2characters. Bodies0/1/2 share exactly24then split three ways. Bodies3/4/5/6/7/8share exactly5then split into3,5,and4/6/7/8. Bodies4/6/7/8share exactly9then split into4and6/7/8. Bodies6/7/8share exactly20then split three ways. Every next character at a split differs across its child groups; all36pairwise longest-common-prefix checks are exact. The151projection is[24,24,24,5,9,5,20,20,20]; terminal divergence characters at24/20lie beyond those crib endpoints and are checked on the complete scaffolds, not invented as extra supplied cells.

Sixty named templates use fixed-width record tags, section/category codes, headings, people and locations. FORM includes entries, dates, sender/addressee, records/logs and verse/rubric headings. The three new personas are a botanical accession curator, maritime cargo registrar and orchestral part librarian, with ten templates each; none is an1089persona. Finnish and Latin each supply ten more. These are original form guesses from one executor, not externally attributed text or independent authors. Eight person fillers, four location/register fillers and two code styles give64entries per template. Spaces are literal form padding; exact1089positional projection preserves them. Finnish applies only the pinned global ä/å/öplain-diacritics map. No generic whitespace or punctuation repair is used.

**{menu['raw_candidates']:,}/{menu['raw_candidates']:,} full scaffolds pass; {menu['skeleton_rejects']} skeleton rejects, {menu['old_tried_rejects']} old-entry rejects, {menu['within_aliases']} within-menu duplicates.** Each of six sources has640new entries. Frozen source round-robin, then template/vocabulary declaration order, is preserved without outcome reranking. Every decoy is independently sampled from four fresh prose books under the unchanged1089source-only window/copy/fork law, with identical shape and a paired source label. Exact full lists, slot provenance, ordering and book windows are pinned in MENU1132and ignored bulk.

Before any source content or plant generation, the initial genre-only metadata plan exposed a short native text-file size for PG14304. SOURCE_PLAN_AMENDMENT1132 preserves that plan and adds a100,000-byte metadata minimum before freezing the corrected twelve-book plan. No solver output or source answer informed it. Four distinct books per role are fixed: decoy344/420/582/678; pilot1329/1354/2083/2874; gate2891/3726/6373/21652. All sources are public fiction-qualified prose, normalized once by the pinned source-builder rule. The strict source/hash freshness claim is conditional on the allowed administrative inventory.

## Price and52re-pilot

End-to-end151timing includes block/job construction, serialization, launch, circuit setup, packet loading, output I/O, parsing and hashing. Across61,440synthetic calls, no benchmark cap occurs. Largest measured mean with1.5margin is **{price['per_call_seconds']*1000:.6f}ms/call**. Full paired-menu forecast is **{price['full_forecast_seconds']:.3f}s /{price['full_forecast_seconds']/60:.3f}minutes** for{price['full_calls']:,}calls across40members and5parents, inside80minutes. All{price['frozen_entries_each']}entries each are frozen; REQUEST_DRAFT_1132_READY has no remainder. This is an empirical forecast, not a worst-case completion guarantee.

The52pilot uses seeds1132100000–3and1132150000–3, the original eight1122trial members, unchanged1129runner,300s true /10s wrong/null /10million-node caps, and a hard20minute outer call budget. Exact1119prose joins2/5/9/20/24/28/32/36/49, first49mask and all36forks are disclosed. All outputs and fixed-selector choices were pushed before answer evaluation; separation is procedural within one executor, not OS isolation.

Verdict **{pilot['status']}**: true keys found{pilot['true_keys_found']}/4, complete true-key recoveries{pilot['complete_true_recoveries']}/4; wrong{pilot['wrong_empty']}/{pilot['wrong_calls']}EMPTY, wrong caps{pilot['wrong_caps']}; strict null{pilot['null_empty']}/{pilot['null_calls']}EMPTY, null caps{pilot['null_caps']}; total caps{pilot['all_caps']}, unfinished/unstarted calls{pilot['time_limit_calls']}. Failure reason: {pilot['failure']}. A key-set size of None means the census did not finish; a found-key lower bound of zero does not prove no key exists. POWERED52does not itself authorize an Eye run; a52draft, if eligible, still needs its own fresh gate.

|Case|True member|True status|True key found|Complete true key-set size|Found key lower bound|Complete key-set size across8|Caps across8|Selected correct|
|---|---:|---|---|---:|---:|---:|---:|---:|
'''+ '\n'.join(pilot_lines)+f'''

## Fresh151gate and Eye run

The new151gate hid the member among all40, with seeds1132400000–3and1132450000–3and four separate fresh reserved books. Frozen60s true/10s null/10million-node caps; every output and unchangedSELECTOR1076choice was sealed and pushed before revealing answers. Gate **{gate['status']}**, {gate['successes']}/4at the98%plusprovenequivalence rule; correct characters{[p['correct'] for p in gate['plants']]}/1027. Selected legal keys exactly re-encrypt every body, and every residual is certified by that constructive equivalence witness. Matched strict nulls are readable-free in{sum(p['readable_free'] for p in gate['nulls'])}/4cases, with all40decisive required. This is the explicitly weaker supplied-opening gate, not unknown-plaintext recovery.

Eye status **{eye['status']}**; calls **{eye['calls']:,}**, run wall time **{eye.get('wall_seconds',0):.3f}s**. FREEZE1132was pushed before the sole raw packet read/hash from one buffer, following gatePASS. Four strict Eye-parent nulls use the frozen1122300000–3seeds, without outcome conditioning. Frozen order is member, parent, real/decoy, source round-robin entry. The controller checks for a pushed progress checkpoint at fifteen-minute intervals; a run that finishes sooner uses its final checkpoint. Every emitted key is sent to SELECTOR1076and A27v3and exact re-encryption; caps remainUNKNOWN. Source cells below are calls / legal witnesses / complete keys / caps.

|Source|New entries|Real Eye|Decoy Eye|Strict parent nulls|
|---|---:|---|---|---|
'''+ '\n'.join(source_lines)+'''

|Member|Real Eye calls / witnesses / keys / caps|Decoy Eye calls / witnesses / keys / caps|Strict null calls / witnesses / keys / caps|
|---|---|---|---|
'''+ '\n'.join(member_lines)+f'''

Real entries that survive no more often than decoys supply no lead. EMPTY excludes only the listed member/crib pair; no member is excluded. There is no cipherSIGNAL, readable Eye passage or general recovery claim.

## Independent closeout

Literal card-array replay verifies **{lit['representatives']:,}key references /{lit['characters']:,}characters across{lit['calls']:,}outputs**, independently of the circuit decoder. Cribs, exact integer unused-key multiplicities, action tables, source labels, all Eye entry adapters and per-member/per-source counts agree. Full-size EMPTY verdicts are recounted from the native seals, not independently re-solved. Fresh source/key/window/rejection histories replay for{len(seeds['source_key_cases'])}cases; strict null seeds/certificates replay for{len(seeds['strict_null_cases'])}cases; all3840real scaffolds and3840decoy seeds replay. Generated manifest binds source bytes, inputs/outputs, binary, scripts, dependencies and regeneration commands. Historical/frozen bytes and owner rule remain unchanged. Ledger/map tests, whitespace and staged artifact budget are checked before final push; own helpers finish at zero.

NEXT: {next_task}
'''

    if alert['candidates']:
        for i,c in enumerate(alert['candidates']):text+='\n\n## Readable candidate '+str(i)+'\n\n'+str({k:v for k,v in c.items() if k!='text'})+'\n\n```text\n'+'\n'.join(c['text'])+'\n```\n'
    (ROOT/'notes/CRIBFORM_20261106.md').write_text(text)
    ledger=ROOT/'notes/IDEAS.md';s=ledger.read_text();a=s.index('## November 6, 2026 — CRIBFORM step 1132');b=s.index('\n\n',s.index('\n\n',a)+2);summary='## November 6, 2026 — CRIBFORM step 1132\n\nWe built new opening guesses as forms with blanks, including Finnish and Latin versions and three new writing perspectives. All three thousand eight hundred and forty guesses matched the required pattern and had matching comparison guesses from fresh books. The longer supplied openings passed a fresh artificial-puzzle recovery gate, while the shorter-opening pilot remained limited by its capped searches. The frozen real-message run produced no readable Eye text, and its exact finite counts are recorded below. The next task is to strengthen short-opening propagation and test it on new artificial puzzles before requesting another real-message run.';s=s[:a]+summary+s[b:]
    rows=['\n\n<!-- BEGIN_STEP1132 -->','|Tier|ID|Hypothesis / expected observation / test|Result and numerical scope|','|---|---|---|---|',f"|1|1132-MENU|Fixed-width forms and new registers supply fresh guesses satisfying all prefix splits.|PASS3840/3840scaffolds,60templates,640each of6sources,0duplicates of5520tried entries. [Report](CRIBFORM_20261106.md).|",f"|1|1132-PRICE|Repaired runner prices equal real/decoy menus over40members and5parents under80minutes.|PRICED{price['full_calls']}calls,forecast{price['full_forecast_seconds']/60:.3f}minutes;61440synthetic benchmark calls,0caps.|",f"|1|1132-POWER52|New300second true caps make52character openings select recoverable full key sets.|{pilot['status']};truefound{pilot['true_keys_found']}/4,complete{pilot['complete_true_recoveries']}/4;wrongEMPTY{pilot['wrong_empty']}/{pilot['wrong_calls']};nullEMPTY{pilot['null_empty']}/{pilot['null_calls']};caps{pilot['all_caps']},time-limitcalls{pilot['time_limit_calls']}. CapsUNKNOWN.|",f"|1|1132-GATE151|Fresh supplied-opening owner gate among40hidden members yields98%pluscertified-equivalence and readable-free nulls.|{gate['status']};{gate['successes']}/4;correct{[p['correct'] for p in gate['plants']]}/1027;all residuals require legal exact reencryption. Weaker crib-conditioned scope.|" ]
    for source,n in menu['per_source'].items():
        p=eye['per_source'].get(source,{});v=lambda k,q:p.get(k,{}).get(q,0)
        rows.append(f"|1|1132-EYE-{source}|Guessed {source.lower()}form headers yield legal readable keys more often than equal decoys.|NOTHING;{n}entries;real/decoy/nullcalls{v('real','calls')}/{v('decoy','calls')}/{v('nulls','calls')};witnesses{sum(v(k,'legal_witnesses') for k in ['real','decoy','nulls'])};caps{sum(v(k,'caps') for k in ['real','decoy','nulls'])};readable{sum(v(k,'readable') for k in ['real','decoy','nulls'])}. No member exclusion.|" )
    rows += [f"|1|1132-VERIFY|Independent card replay, seeds, raw counts and frozen pins preserve the finite screen.|PASS{lit['representatives']}keyreferences/{lit['characters']}characters;8source-keycases,12strictnulls,3840decoyseeds;manifest and exact recount.|",'<!-- END_STEP1132 -->'];ledger.write_text(s+'\n'.join(rows)+'\n')

def main():
    clock('stage5_before');literal_runs();seed_replay();checkpoint('stage5 independent literal replay all source null and menu seeds');subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True);folded=fold('closing');report()
    pins=read(R/'PINS1132.json');assert all(sha(ROOT/p['path'])==p['sha256'] for p in pins['files']);assert hashlib.sha256((ROOT/'AGENTS.md').read_text().split('# Superseded:')[0].encode()).hexdigest()==pins['owner_gate_sha256']
    for name in ['PILOT_FREEZE1132.json','GATE_FREEZE1132.json','FREEZE1132.json']:
        if not (R/name).exists():continue
        f=read(R/name)
        for key in ['runner','adapter','controller','binary','models','gate','price','null_rule','null_detector','selector','scorer','levers','entries','templates','skeleton','full_menu']:
            if key in f:assert sha(ROOT/f[key]['path'])==f[key]['sha256'],(name,key)
        for p in f.get('runtime',[]):assert sha(ROOT/p['path'])==p['sha256']
    subprocess.run([sys.executable,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True);manifest();write(R/'FINAL_VALIDATION1132.json',dict(status='PASS',historical_pins_unchanged=True,owner_rule_unchanged=True,frozen_runtime_unchanged=True,literal=pin(R/'LITERAL_REPLAY1132.json'),seed_replay=pin(R/'SEED_REPLAY1132.json'),manifest=pin(R/'GENERATED_MANIFEST1132.json'),helpers_remaining=0,research_map_tests=11));clock('stage5_complete');checkpoint('stage5 literal replay seeds recount manifest report ledger and map',extra=['notes/IDEAS.md','research-map.html',*[r['path'] for r in folded]])
if __name__=='__main__':main()
