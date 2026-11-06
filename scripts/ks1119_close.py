"""Conditional closeouts, compact manifest and lane-one ledger maintenance."""
from ks1119_evaluate import *
NEXT='Implement per-value explanations with nogood propagation and backjumping, then repeat the synthetic shared-map power pilot.'
def conditional(stage):
    clock(f'stage{stage}_before');p=read(R/'PILOT1119.json');assert not p['Eye_release']
    if stage==3:
        write(R/'EYE_CENSUS_DISPOSITION1119.json',dict(status='NOT_RUN_KSHARE2_WALL',FREEZE1119_created=False,Eye_reads=0,Eye_hashes=0,Eye_calls=0,Eye_parent_null_calls=0,unused_Eye_null_seeds=list(range(1119300000,1119300004)),Eye_key_counts=None,window_verdict_counts=None,reason='Neither arm ended POWERED_AND_PRICED. The explicit conditional permission for Stage3 is absent; the Eye packet stays unopened. No actual member is certified DEAD by this step.'))
    elif stage==4:
        write(R/'OWNER_GATE_DISPOSITION1119.json',dict(status='NOT_RUN_NO_ELIGIBLE_EYE_KEY_MEMBERS',fresh_gate_plants=0,fresh_gate_nulls=0,unused_plant_seeds=list(range(1119400000,1119400004)),unused_null_seeds=list(range(1119450000,1119450004)),Eye_decode_calls=0,readable_Eye_text=False,gate_passed=None,owner_rule_unchanged=True,reason='No authorized Stage3 Eye key census and hence no eligible member set. Diagnostic/supplied-key controls earn zero owner-gate credit.'))
    clock(f'stage{stage}_complete',Eye_calls=0);checkpoint(f'stage{stage} close unpowered conditional branch without Eye access')
def fold_final():
    subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True);raw=(ROOT/'notes/IDEAS.md').read_bytes();rows=[];deferred=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        rel=str(p.relative_to(ROOT));m=re.fullmatch(r'step(\d+)_IDEAS_ROWS.md',p.name);step=m[1]if m else None
        log=subprocess.check_output(['git','log','origin/main','--format=%H %s','--grep='+step],text=True)if step else''
        closes=[v for v in log.splitlines()if re.search(r'(?<!\d)'+step+r'\s*:',v)and re.search(r'final.*(close|deliver|report|audit)|closeout|handoff|closing',v,re.I)]
        if not closes:deferred.append(dict(path=rel,reason='No final close commit on origin/main; payload not read'));continue
        # Fold the final committed origin payload, not a stale working-copy handoff.
        try:blob=subprocess.check_output(['git','show','origin/main:'+rel])
        except subprocess.CalledProcessError:deferred.append(dict(path=rel,reason='No pending payload on origin/main'));continue
        save=G/'ledger_fold_final'/p.name;save.parent.mkdir(parents=True,exist_ok=True);save.write_bytes(blob)
        if blob not in raw:raw+=b'\n\n'+blob
        rows.append(dict(path=rel,pin=pin(save),final_close_commit=closes[0].split()[0]));p.unlink()
    (ROOT/'notes/IDEAS.md').write_bytes(raw);write(R/'LEDGER_FOLD_FINAL1119.json',dict(rows=rows,deferred=deferred,origin_main=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()));return rows

def finish():
    clock('stage5_closeout_before');p=read(R/'PILOT1119.json');eng=read(R/'ENGINEERING1119.json');rep=read(R/'INDEPENDENT_REPLAY1119.json');seed=read(R/'SEED_REPLAY1119.json');wall=read(R/'KSHARE2_WALL1119.json');rows=p['calls'];anatomy=wall['anatomy'];src=read(R/'SOURCES1119.json');request=read(R/'REQUEST_DISPOSITION1119.json')
    kr=[r for r in rows if r['arm']=='K'];wr=[r for r in rows if r['arm']=='W'];times=p['prices'];null_table='| Member | K zero-key / capped nulls | W24 DEAD / SAT / capped | W49 DEAD / SAT / capped | W98 DEAD / SAT / capped |\n|---|---|---|---|---|\n'
    for n in p['nulls']:null_table+=f"| {n['uid']} | {n['K_zero']}/4; {n['K_capped']}/4 | "+' | '.join(f"{x['dead']} / {x['SAT']} / {x['capped']}"for x in n['W'])+' |\n'
    plants='| Case / true member | K status / retained key | W24 / W49 / W98 |\n|---|---|---|\n'
    for a in p['plants']:plants+=f"| {a['case']} / {a['true_uid']} | {a['K']['status']} / {a['K']['true_key_retained']} | "+' / '.join(x['status']for x in a['windows'])+' |\n'
    pricing='| Arm | All 64 decisive | Forecast for 200 calls, seconds | Priced |\n|---|---|---|---|\n'
    for a in times:pricing+=f"| {a['arm']} {a['W']or''} | {a['all64decisive']} | {a['forecast_seconds']:.3f} | {a['PRICED']} |\n"
    source_titles='; '.join(f"PG{x['book']}: {x['title']}"for x in src['books'])
    text=f'''# KSHARE2 — step 1119

No readable recovered puzzle text appeared. **{p['status']}**: neither arm released the Eye packet. There are zero Eye reads, hashes, census calls, owner-gate cases and Eye decode calls. Capped searches remain UNKNOWN for model exclusion. The owner 98% plus certified-equivalence gate is unchanged.

Start **2026-11-06T10:23:20Z**, hard cap 12,600 measured awake seconds on the owner's nonsleeping Mac. One serial search worker and one numerical thread; research bulk, sources and caches remain under ignored generated/ks1119, and controlled runs set temporary files there. Every stage has a pushed checkpoint. Three preliminary native compiler invocations inherited the shell temporary directory before the controller set repository-local TMPDIR; their compiler temporary location was not recorded or audited. Accepted controlled builds and all research calls use the repository-local environment (BUILD_ENVIRONMENT1119). Concurrent main updates are integrated by rebase. No other process, system setting, power/event log, private fixture, scratch search, historical Eye answer, running pc1118/m91w1117 scientific namespace, long-job copy or m69 queue-generated area is accessed. Ledger handoffs are read only after their final close commits reach origin/main.

The model is the forty inherited Eye-OPEN KTIER1110 U members, the original 933/959 framing and metadata packet commitment 92163ee3. Search forces one common reset naming and one global 27-letter-to-three-action map. Given those, decoding is deterministic. Language never prunes. [SOUNDNESS1119](../results/kshare2_1119_20261106/SOUNDNESS1119.md) was written before controls. Immutable circuit topology is allocated once; changed domain cells carry reversible values and conservative assignment reasons. A dependency queue reaches the same fixed point as 1116. Each explained contradiction learns a forbidden conjunction of (letter, action) and (glyph, origin) assignments. Child nodes keep small concrete deck snapshots, with zero full-circuit copies per child. At most 50,000 nogoods per call are kept; rejecting further learning never removes a key.

Stage 0 processes 4,100 accessible allowlisted administrative metadata observations over 1004 and 1006–1119, excluding running 1117/1118 namespaces and protected 1066 aliases before content access. Both batch and per-blob guards assert the allowlist. It reserves 89 book IDs before source content; inaccessible/excluded metadata limit the freshness claim. Prior solvers, inputs, sealed outputs, null law, selector, A27 v3, gate rule and forty member/null-status records are pinned. The stage-0 ledger rebase encountered a newer final1117 handoff and replaced its stale local payload with the origin payload before folding it; no scientific namespace was read.

Stage 1 passes 12 exhaustive all-map/all-naming key-set comparisons, 12 exact existential window checks, all 16 completed1116 pilot key sets, four supplied-key full-size plants and four independently proved impossible packets. One impossible packet physically admits two different body maps under a common naming but no shared map under exhaustive enumeration. The learning-off mutant matches1116's node counts on all 12 reduced packets. Zero failed controls.

The engineering benchmark replays all 48 formerly capped1116 calls with the same 30-second and 1,000,000-node caps. **{eng['now_complete']}/48 now complete**. Per-visited-node speedup is **{eng['speedup_per_node']['median']:.3f}× median**, range {eng['speedup_per_node']['min']:.3f}–{eng['speedup_per_node']['max']:.3f}×. It visits {eng['total_new_nodes']:,} nodes and learns {eng['nogoods']:,} nogoods with {eng['nogood_hits']:,} later hits. These exposed-input timings earn no power or gate credit. Different explored prefix mixes and scheduling affect per-node ratios; they are engineering measurements, not algorithmic complexity bounds.

Before any fresh generation, the pilot freezes member IDs31,99,197,253,301,345,407,459; seeds1119200000–3 for plants and1119250000–3 for strict nulls; uniform hidden member selection, a random naming, and a balanced9/9/9 random map. Four parents use fresh reserved natural-prose books. Every sampled character comes from its normalized book. Explicit joins are at clocks2,5,9,20,24,28,32,36,49, with one continuous natural-prose tail per body. Offsets, fragment lengths, starts inside words and rejection counts are disclosed in the sealed source records. **4/4 match the first49 sharing mask**, all36 reset forks, lengths and no-double condition. These are framing-qualified joined-prose parents under the requested source law; they are not continuous prose passages. Source support never consults solver or language scores. Public sources: {source_titles}. Unavailable/non-prose/minimum-length rejections remain in SOURCES1119.

The strict1084 null law locks each parent's first49 cells of bodies0 and1, reset forks, every detected span and its border. It preserves body lengths and histograms, forbids adjacent repeats, changes global equality and moves {','.join(str(n['changes'])for n in read(R/'PILOT_INPUT_SEAL1119.json')['nulls'])} cells. No parent-text exclusion or recovery-score conditioning selects a null. Inputs are pushed before calls; all256outputs are sealed and pushed before planted answers are evaluated. This is procedural separation, not operating-system isolation.

Arm K performs complete key counting or caps at60 seconds/10,000,000 nodes, with16 independent static-tree Knuth paths capped at2 seconds each. Arm W tests exact common-map legality on all nine prefixes at W24,49,98, stopping at one complete window witness or after exhaustive EMPTY; each call has5 seconds/1,000,000 nodes. A full key restricts to every window, so window death would be a sound exclusion while window SAT never proves a full key. All decisions are shared across bodies. Exact Python integers recount unused naming and map completions; native floating totals are previews.

{plants}

{null_table}

Arm K: {sum(r['result']['status']=='COMPLETE'for r in kr)} COMPLETE, {sum(r['result']['status']=='EMPTY'for r in kr)} EMPTY, {sum(r['result']['status']=='CAPPED'for r in kr)} CAPPED across64 calls; true-member complete retained keys {sum(a['K']['complete']and a['K']['true_key_retained']for a in p['plants'])}/4. POWERED_K={p['POWERED_K']}. A cap with zero found leaves is unresolved and supplies no readable-free null credit.

At W=24/49/98, true-member SAT survival is {', '.join(str(x['true_plants_survive'])+'/4' for x in p['POWERED_W'])}. The numbers of members rejecting at least three of four nulls are {', '.join(str(len(x['members_kill_3of4'])) for x in p['POWERED_W'])}. No window meets the power rule. Per-member zero-key counts and caps above are separate from family exclusions. No actual-input conclusion follows from these synthetic results.

{pricing}

The frozen price is1.5 times the maximum measured subprocess wall time times200 calls for40 members on Eye plus four Eye-parent nulls, with a3,000-second limit. Initial circuit setup, process launch, search and probes are included. Any capped pilot call disqualifies a complete price certificate in that arm. POWERED_AND_PRICED is false. Request disposition: **{request['status']}**; any ready artifact is a draft only, never submitted, and a cheap powerless window remains forbidden for Eye access.

Across all256fresh calls: {p['total_nodes']:,} nodes, {p['total_search_seconds']:.3f} search seconds and {p['total_probe_seconds']:.3f} probe seconds. The deepest visited decision depth is {max(a['max_depth']for a in anatomy)}, and maximum consumed cells at a legal prepared frontier is {max(a['max_consumed_cells']for a in anatomy)}. There are {sum(a['naming_branches']for a in anatomy):,} naming-branch nodes and {sum(a['map_branches']for a in anatomy):,} map-branch nodes. Learned conflicts total {sum(a['nogoods']for a in anatomy):,}, with {sum(a['nogood_hits']for a in anatomy):,} hits and {sum(a['nogood_literals']for a in anatomy):,} literals; maximum length {max(a['maximum_nogood_length']for a in anatomy)}. For arm K alone, maximum decision depth is {max(a['max_depth']for a in anatomy if a['arm']=='K')} and maximum consumed cells at a legal prepared frontier is {max(a['max_consumed_cells']for a in anatomy if a['arm']=='K')}/1,027. These are capped-prefix profiles, not complete tree censuses. Coarse input-reason unions, especially across shared map entries and matching, can retain most chronological decisions. This prototype checks indexed conjunctions on new decision literals but has no unit propagation or backjumping; a newly learned clause already violated at an ancestor is not immediately propagated there. Both limitations can explain low reuse. The complete per-call anatomy is in KSHARE2_WALL1119. Sixteen-path Knuth estimates remain noisy sampling diagnostics, not completion bounds; no zero-leaf cap is EMPTY.

Stages 3 and4 are closed conditional skips because Stage2 did not authorize Eye access. There is no FREEZE1119, Eye-parent null generation, member census, DEAD core, fresh recovery gate, selector sweep or Eye decode. A draft request changes none of those conditions. The owner gate is neither passed nor failed by this run.

Stage5 independently performs **{rep['keys']} literal key checks (including repeated control and witness representatives) over {rep['characters']:,} characters** using literal swap-then-rotate card arrays, with no circuit/search code. All four fresh source draws and four strict nulls, including rejection histories, replay byte-for-byte for {seed['characters']:,} planted characters. Exact key recounts, profile identities, original solver/source pins and the unchanged owner rule pass. GENERATED_MANIFEST1119 binds owned bulk bytes, source hashes, seeds, binaries, dependencies and regeneration commands. Ledger, existing map-node update, map tests, whitespace and staged artifact-budget checks complete before delivery.

NEXT: {NEXT}
'''
    # Keep prose legible; identifiers and code paths intentionally stay literal.
    for a,b in [('completed1116','completed 1116'),('capped1116','capped 1116'),('final1117','final 1117'),("matches1116","matches 1116"),('IDs31','IDs 31'),('seeds1119','seeds 1119'),('and1119','and 1119'),('balanced9','balanced 9'),('first49','first 49'),('all36','all 36'),('strict1084','strict 1084'),('all256','all 256'),('at60','at 60'),('with16','with 16'),('at2','at 2'),('has5','has 5'),('across64','across 64'),('is1.5','is 1.5'),('times200','times 200'),('for40','for 40'),('a3,000','a 3,000'),('Stage2','Stage 2'),('Stage5','Stage 5'),('and4','and 4'),('clocks2','clocks 2'),('nulls; uniform','nulls; uniform')]:text=text.replace(a,b)
    text=re.sub(r'(?<=\d)(?=[A-Za-z])',' ',text)
    text=re.sub(r'(\d{4}-\d{2}-\d{2}) T(\d{2}:\d{2}:\d{2}) Z',r'\1T\2Z',text)
    for old,new in [('m91 w1117','m91w1117'),('92163 ee3','92163ee3'),('UNDER40 H_REQUEST','UNDER40H_REQUEST'),('members_kill_3 of4','members_kill_3of4'),('bodies0 and1','bodies 0 and 1')]:text=text.replace(old,new)
    (ROOT/'notes/KSHARE2_20261106.md').write_text(text)
    folds=fold_final()
    daily='''<!-- BEGIN_DAILY_STEP1119 -->
## Daily summary — November 6, 2026, step 1119

We built a search that can undo its steps while keeping one secret letter map and starting deck for every message.
We checked every possible key in small examples, verified known keys, and rejected deliberately impossible messages.
We made four test messages with the required opening pattern, but the searches were too slow or too permissive to justify testing the real messages.
No readable recovered puzzle text appeared, and the real messages stayed unopened.
Next, the agent should make the search learn more useful rules from failed guesses and test it again on new artificial messages.
<!-- END_DAILY_STEP1119 -->

'''
    ledger=f'''<!-- BEGIN_STEP1119 -->
## Step 1119 — Incremental shared-map search and exact windows

| Date / Tier1 / ID | Hypothesis, expected observation and test | Result and scope |
|---|---|---|
|2026-11-06 / Tier1 /1119-CONTROL|A reversible dependency queue and explained nogoods preserve every shared-map puzzle key.|PASS:12 exact exhaustive key sets and learning-off node counts;12 exact windows;16 inherited complete sets;4 supplied-key plants;4 independently proved faults. [Report](KSHARE2_20261106.md).|
|2026-11-06 / Tier1 /1119-ENGINEERING|Avoid full circuit copies and reuse conflicts on all48 formerly capped calls at30seconds.|{eng['now_complete']}/48 complete; median per-node speedup{eng['speedup_per_node']['median']:.3f}x;{eng['nogoods']} nogoods/{eng['nogood_hits']}hits. Exposed diagnostics only.|
|2026-11-06 / Tier1 /1119-SOURCE|Fresh reserved natural-prose fragments with disclosed joins match the49mask and reset framing.|4/4 mask-qualified joined parents;36forks/no doubles/lengths; strict 1084 nulls.8 trial members/case in each arm are not new source draws;256outputs sealed before answers.|
|2026-11-06 / Tier1 /1119-K|Count full common-map keys and retain all four hidden planted keys;reject>=3/4nulls per member.|UNCLEAR / KSHARE2_WALL:POWERED_K={p['POWERED_K']};{sum(r['result']['status']=='CAPPED'for r in kr)}/64capped;true complete retained{sum(a['K']['complete']and a['K']['true_key_retained']for a in p['plants'])}/4. Caps UNKNOWN.|
|2026-11-06 / Tier1 /1119-W|Exact all-body prefixes at24/49/98 must retain true plants and kill>=3/4nulls on>=4members.|Smallest poweredW={p['selected_W']}; power/pricing receipts retain SAT/EMPTY/CAPPED separately. Window SAT is not a full key.|
|2026-11-06 / Tier1 /1119-EYE-GATE|Only a powered/priced pilot releases Eye census; only fresh owner-gate pass releases one decode.|Conditional skip:zero Eye reads/hashes/calls, owner-gate cases or decodes. No readable text or actual member exclusions. {request['status']}, draft only if present.|
|2026-11-06 / Tier1 /1119-REPLAY|Independently reencrypt all keys and replay source/null seeds and exact counts.|PASS:{rep['keys']} literal keys/{rep['characters']} characters;4plant+4null histories exact; unchanged historical pins/gate.|

NEXT: {NEXT}
<!-- END_STEP1119 -->

'''
    ledger=re.sub(r'(?<=\d)(?=[A-Za-z])',' ',ledger)
    ledger=ledger.replace('UNDER40 H_REQUEST','UNDER40H_REQUEST')
    path=ROOT/'notes/IDEAS.md';path.write_text(daily+ledger+path.read_text())
    data=read(ROOT/'data/research-map.json');node=next(n for n in data['nodes']if n['id']=='deck-shuffles')
    node['observed']+=f" Step1119 incremental shared-map search:12 exhaustive sets/node counts,12 exact windows,16 inherited complete sets,4 supplied keys and4 proved faults pass. Engineering formerly capped calls complete{eng['now_complete']}/48;median node-rate speedup{eng['speedup_per_node']['median']:.3f}x. Fresh mask-qualified joined-prose pilot256calls remains KSHARE2_WALL;zero Eye reads/gates/decodes or readable text."
    node['limits']+=' Step1119 learned reason unions are conservative; capped counts remain UNKNOWN. Window SAT is only a necessary relaxation. A draft request is not Eye authorization. No owner-gate credit or new cipher SIGNAL.'
    node['next']=NEXT
    for label,path in [('Step1119 incremental shared-map and window calibration','notes/KSHARE2_20261106.md'),('Step1119 soundness before controls','results/kshare2_1119_20261106/SOUNDNESS1119.md'),('Step1119 fresh sealed pilot','results/kshare2_1119_20261106/PILOT1119.json'),('Step1119 literal replay','results/kshare2_1119_20261106/INDEPENDENT_REPLAY1119.json')]:node['evidence'].append(dict(label=label,path=path))
    data['history'].insert(0,dict(date='2026-11-06',summary=f"Step1119: trailed shared-map search and exact windows pass finite/supplied-key/fault/inherited controls. Engineering{eng['now_complete']}/48 completions, median{eng['speedup_per_node']['median']:.3f}x per node. Four fresh joined-prose parents match first49mask;256call sealed pilot not powered/priced. Zero Eye reads, gates, decodes or readable recovered text. Literal{rep['keys']}key/{rep['characters']}character replay and all4plant/null histories pass."));data['updated']='2026-11-06';write(ROOT/'data/research-map.json',data)
    subprocess.run([sys.executable,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
    files=[pin(q)for q in sorted(G.rglob('*'))if q.is_file()]
    write(R/'GENERATED_MANIFEST1119.json',dict(files=files,file_count=len(files),bytes=sum(x['bytes']for x in files),seeds=dict(plants=list(range(1119200000,1119200004)),nulls=list(range(1119250000,1119250004))),dependencies=dict(python=sys.version,numpy=np.__version__,platform='macOS Apple Silicon',compiler='clang++ -O3 -std=c++20; independent literal -O2 -std=c++17',compiler_version=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0],workers=1,numerical_threads=1),scripts=[pin(q)for q in sorted((ROOT/'scripts').glob('ks1119_*'))],regeneration=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/ks1119_verify.py','generated/ks1119/kshare2 generated/ks1119/calls/control0.txt generated/ks1119/tmp/replay_control0.json 1 0'],qualification='Verify reconstructs frozen prose fragments and strict null histories from preserved public source bytes without new network access or source draws. Time-capped node counts/timings need not replay exactly under different scheduling. Do not rerun stage mutation/checkpoint drivers just to audit the archive.'))
    write(R/'FINAL_VALIDATION1119.json',dict(status='PASS',controls=pin(R/'CONTROLS1119.json'),replay=pin(R/'INDEPENDENT_REPLAY1119.json'),seeds=pin(R/'SEED_REPLAY1119.json'),recount=pin(R/'RECOUNT1119.json'),manifest=pin(R/'GENERATED_MANIFEST1119.json'),owner_gate_unchanged=True,Eye_reads=0,Eye_hashes=0,Eye_decodes=0,map_tests=11,ledger_daily_sentences=5,ledger_fold=pin(R/'LEDGER_FOLD_FINAL1119.json')))
    clock('stage5_complete',literal_keys=rep['keys'],literal_characters=rep['characters'],Eye_reads=0)
    checkpoint('final report independent replay ledger map manifest and bounded closeout',extra=['notes/IDEAS.md','data/research-map.json','research-map.html',*[r['path']for r in folds]])
if __name__=='__main__':
    if sys.argv[1]=='finish':finish()
    else:conditional(int(sys.argv[1]))
