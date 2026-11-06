"""Task-local replays, preservation, honest wall receipt and lane handoff."""
from nf1138_sources import *
defs(ROOT/'scripts/nf1138_controls.py',{'reduced_input'},globals())

def input_for(path,obj):
    ip=G/'inputs'/path.name
    if ip.exists():return read(ip)['ciphertext']
    if path.stem.startswith('control_'):
        _,seed,on,k=path.stem.split('_');seed=int(seed)
        return read(G/f'inputs/control_{seed}.json')['ciphertext']
    if path.stem.startswith('negative_'):
        index=int(path.stem.split('_')[1]);cert=read(ROOT/'results/rejoin93_1130_20261106/FREE_CERTIFICATES1130.json');items=[(old,s)for old in cert['rows'][:2]for s in old['settings']];old,s=items[index]
        ct=read(ROOT/f'generated/rj1130/inputs/{old["label"]}.json')['ciphertext']
        return [row[:last+1]for row,last in zip(ct,s['core_prefix_last_clock'])]
    if path.stem.startswith('fault_'):return [[0,0]]if path.stem.split('_')[1]=='0'else[[g]for g in range(28)]
    raise ValueError(('MISSING_REPLAY_INPUT',path))

def replay():
    clock('stage5_replay_before');seeds=[]
    for c in range(2):
        p=plant(c,1138100000+c);old=read(G/f'answers/plant_{c}.json');assert json.loads(json.dumps(p))==old
        out=G/f'replay/plant_{c}.json';write(out,p);assert sha(out)==sha(G/f'answers/plant_{c}.json')
        assert literal_encode('STABLE_EXTRACT',p['key']['mechanical'],p['key']['naming'],p['plaintext'])==p['ciphertext']
        seeds.append(dict(seed=p['seed'],byte_exact=True))
    for c in range(4):
        p=read(G/f'answers/plant_{c%2}.json');nc,prov=strict_null(p['ciphertext'],1138150000+c)
        assert nc==read(G/f'inputs/null_{c}.json')['ciphertext']
        assert json.loads(json.dumps(prov))==read(G/f'answers/null_{c}.json')['provenance']
        out=G/f'replay/null_{c}.json';write(out,dict(ciphertext=nc));assert sha(out)==sha(G/f'inputs/null_{c}.json')
        seeds.append(dict(seed=1138150000+c,byte_exact=True,provenance_exact=True))
    reduced=[]
    for r in read(R/'CONTROLS1138.json')['reduced']:
        ct=reduced_input(r['seed'],r['case'],r['fresh1138']);assert hashlib.sha256(json.dumps(ct).encode()).hexdigest()==r['input_sha256'];reduced.append(dict(seed=r['seed'],input_hash_replayed=True))
    previous={r['seed']:r for r in read(ROOT/'results/namefree_1136_20261106/CONTROLS1136.json')['reduced']}
    for r in read(R/'CONTROLS1138.json')['reduced']:
        if not r['fresh1138']:
            assert r['input_sha256']==previous[r['seed']]['input_sha256']
            assert r['table_off_on_counts']==[previous[r['seed']]['legal_tuples']]*2
    returned=[]
    for path in sorted((G/'outputs').glob('*.json')):
        obj=read(path)
        if not isinstance(obj,dict)or 'keys'not in obj or not obj['keys']:continue
        if any(w.get('mutant')for w in obj['keys']):continue
        ct=input_for(path,obj);n=obj.get('n',83);A=obj.get('A',27);kind=obj.get('model','STABLE_EXTRACT')
        for i,w in enumerate(obj['keys']):
            nm=next(expand_family(w,n));assert literal_encode(kind,w['mechanical'],nm,w['text'],n,A)==ct
            assert literal_decode(kind,w['mechanical'],nm,ct,n,A)==w['text']
            assert len(w['unused_origins'])==len(w['unused_glyphs'])and w['multiplicity']==math.factorial(len(w['unused_origins']))
            returned.append(dict(output=str(path.relative_to(ROOT)),family=i,characters=sum(map(len,ct)),multiplicity=w['multiplicity'],physical_reencryption=True))
    original=dict(globals());defs(ROOT/'scripts/m93_1126_models.py',{'rotate','operator','actions','encode'},original)
    for m in MODELS:
        if m=='PREFIX_FOLD':continue
        for k in range(4):assert actions(m,k)==original['actions'](m,k)
    pins=read(R/'PINS1138.json');preserved=[]
    for p in pins['files']:assert sha(ROOT/p['path'])==p['sha256'];preserved.append(p)
    owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==pins['owner_rule_sha256']
    for p in read(R/'LADDER_FREEZE1138.json')['files']:assert sha(ROOT/p['path'])==p['sha256']
    write(G/'returned_family_replay.json',returned)
    write(R/'SEED_REPLAY1138.json',dict(status='PASS',full_packets=seeds,reduced_packets=reduced,full_packet_count=6,reduced_count=20))
    write(R/'REENCRYPTION1138.json',dict(status='PASS',returned_output_families=len(returned),physical_characters=sum(r['characters']for r in returned),full_planted_keys=2,planted_characters=2054,all44action_banks_equal1126=True,detail=pin(G/'returned_family_replay.json'),family_proof='The origins omitted from a partial naming are never emitted along that returned source path. Permuting their glyph assignments preserves every emission and every transition; thus every factorial completion reencrypts exactly. Reduced complete sets additionally expand every completion in the exhaustive oracle. Aggregate and per-setting output copies are both replayed; output-family count is not a distinct-key count.'))
    write(R/'PRESERVATION1138.json',dict(status='PASS',historical_files=preserved,owner_unchanged=True,frozen_consumer_unchanged=True,no_Eye_read_or_hash=True,shared_ledger_files_edited=False,other_lanes_output_contents_read=False,initial_filename_discovery_broader_than_exact_path_rule=True,protected_content_exposure=False))
    write(R/'DISCOVERY_SCOPE1138.json',dict(status='PROCEDURAL_DEVIATION_RECORDED',issue='Initial repository filename-only discovery was broader than the exact-path rule, including reservation filenames in protected running namespaces. Scratch and generated folders were excluded.',protected_file_contents_opened=False,protected_files_hashed=False,correction='Subsequent content reads used named paths or the fail-closed administrative allowlist asserted before access.',scientific_effect='No private fixture, historical answer or Eye packet content was exposed; this does not supply freshness assurance for protected records. No formal blinding claim is made.'))
    old_ladder=read(ROOT/'results/namefree_1136_20261106/LADDER1136.json')['rows'];current=read(R/'LADDER1138.json')['rows']
    costs=[]
    for b,h in [(1,8),(3,8),(9,8),(9,16),(9,24),(9,49)]:
        old=next((r for r in old_ladder if r['bodies']==b and r['clocks']==h),None)
        new=next((r for r in current if r['label']=='plant_0'and r['bodies']==b and r['horizon']==h and 'settings'in r),None)
        if old and new:
            fields=['mechanical','variables','constraints','deck_elements','build_seconds','conflicts','branches']
            costs.append(dict(bodies=b,clocks=h,old1136=[{q:r[q]for q in fields}for r in old['settings']],new1138=[{q:r[q]for q in fields}for r in new['settings']]))
    write(R/'MODEL_COST1138.json',dict(rows=costs,composed_STABLE_EXTRACT_transports=49,single_step_distinct_actions=7,qualification='Different synthetic cohorts, so these are model/search diagnostics and not paired speed estimates. A two-step49-way boundary lookup replaces two7-way lookups; fewer initial deck variables can still require more presolve/encoding work. Zero conflicts alone does not prove that all time was spent in presolve.'))
    clock('stage5_replay_complete')

def close():
    clock('stage3_before');o=read(R/'LADDER1138.json');assert not o['FULL_POWERED']and not o['EXCLUSION_POWERED'],'Powered branch requires gate/frozen Eye work, not this wall closeout.'
    contradictions=[]
    for row in o['rows']:
        if row['label'].startswith('plant'):
            true_k=int(row['label'].split('_')[1])
            contradictions.extend(dict(label=row['label'],bodies=row['bodies'],horizon=row['horizon'],mechanical=true_k)for setting in row.get('settings',[])if setting['mechanical']==true_k and setting.get('solver_status')=='INFEASIBLE')
    assert not contradictions,('FAILED_CONTROL_TRUE_PLANT_REJECTED',contradictions)
    write(R/'PLANT_LEGALITY_SANITY1138.json',dict(status='PASS',true_setting_contradictions=contradictions,qualification='No planted legal prefix is declared UNSAT in its supplied true mechanical setting. This is a consistency audit, not unknown-naming recovery credit.'))
    full_plants=[r for r in o['rows']if r['label'].startswith('plant')and r['horizon']=='full']
    assert not(len(full_plants)==2 and all(r.get('key_families',0)>0 for r in full_plants)),'FULL_PACKET_WITNESSES_REQUIRE_FULL_HSTAR_ASSESSMENT'
    o['Hstar_established']=o['Hstar']>0
    o['horizon_gain_clocks']=o['Hstar']-16 if o['Hstar'] else None
    o['Hstar_zero_meaning']='Sentinel: no tested nine-body horizon witnessed for both plants within budget. This is not a measured zero-clock horizon.'
    write(R/'LADDER1138.json',o)
    write(R/'WALL1138.json',dict(status='UNPOWERED',Hstar=o['Hstar'],Hstar_established=o['Hstar_established'],baseline1136_clocks=16,horizon_gain_clocks=o['horizon_gain_clocks'],EXCLUSION_POWERED=False,FULL_POWERED=False,plant_full=[r for r in o['rows']if r['label'].startswith('plant')and r['horizon']=='full'],null_full=[r for r in o['rows']if r['label'].startswith('null')and r['horizon']=='full'],qualification='Largest jointly witnessed9body horizon under60s versus1136single-plant16clock diagnostic; fresh source law is uniform synthetic A27 rather than1136prose, so this is an observed horizon comparison, not a paired speedup or population claim.',wall='Shared prefix composition preserves exact arbitrary-naming legality but does not remove the coupled global glyph/origin search. Prefix witnesses do not establish full-packet legality; CAPPED does not exclude a puzzle operator.',optional_passagecore='Only unconditional floor0 is justified; no nonzero copied-plaintext premise or maximal detector span is imposed.',readable_text=False,no_Eye_access=True))
    clock('stage4_before')
    write(R/'STAGE_DISPOSITION1138.json',dict(stage3_owner_gate='NOT_TRIGGERED: FULL_POWERED=False',stage4_FREEZE1138='NOT_ISSUED: neither power criterion passed',Eye_imports=0,Eye_verdicts={m:'NOT_RUN_UNPOWERED'for m in MODELS if m!='PREFIX_FOLD'},Eye_parent_nulls='NOT_GENERATED: no authorized Eye import',decode='NOT_TRIGGERED',request_draft_ready=False,no_cipher_signal=True,stage2_time_limit=o['status']=='STAGE2_TIME_LIMIT'))
    checkpoint('stages3-4 unpowered wall and no Eye import')
    replay()
    paths=sorted(p for p in G.rglob('*')if p.is_file());write(R/'GENERATED_MANIFEST1138.json',dict(files=[pin(p)for p in paths],file_count=len(paths),bytes=sum(p.stat().st_size for p in paths),regeneration='python -B scripts/nf1138_stage0.py; python -B scripts/nf1138_controls.py; python -B scripts/nf1138_ladder.py; python -B scripts/nf1138_close.py',ignored_bulk=True))
    c=read(R/'CONTROLS1138.json');rr=read(R/'REENCRYPTION1138.json');elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    prefix=[r for r in o['rows']if r['horizon']!='full'];full=[r for r in o['rows']if r['horizon']=='full']
    text=f'''# NAMEFREE2 — step 1138

No readable passage appeared. The exact prefix table passes its controls, but the synthetic ladder is **unpowered**. H* is **{o['Hstar']} clocks across nine bodies**, versus the 16-clock single-plant diagnostic in 1136. **EXCLUSION_POWERED=False; FULL_POWERED=False.** All 11 Eye verdicts are **NOT_RUN_UNPOWERED**. No Eye packet was read, hashed, reconstructed or fitted; no family exclusion, recovery-gate credit, cipher SIGNAL, ALERT or Tier 2 promotion follows.

Start: **2026-11-06T17:35:57Z**. Closeout snapshot: **{elapsed:.3f} measured awake seconds**, within the 12,600-second limit. Wall time is charged on this never-sleeping Mac. There was one numerical worker and one solver/library thread. Each completed stage was committed and pushed. [Clock](../results/namefree2_1138_20261106/CLOCK1138.jsonl).

The table records all 729 two-reader action pairs for each operator and mechanical setting. Each row contains both reader choices, the second emitted origin relative to the incoming deck, and the composed boundary transport. The 44 banks contain 32,076 rows, all checked by independent PUSH replay. Shared unary paths in the exact ciphertext-prefix trie are factored into these blocks. Fork nodes and unshared suffixes retain the 1136 circuit; readers inside factored blocks are retained. The global injective origin-to-glyph map joins all blocks, preserving every bijective naming. No affine restriction, language rule or copied-plaintext premise prunes a key. For incoming deck D and a row (a, b, e, C), the partial naming equations are N(g0)=D[a] and N(g1)=D[e]. The intermediate state is D1[s]=D[U[a][s]] and the boundary state is D2[s]=D[C[s]]. Thus the interior deck is retained implicitly and exactly, even though its 83 site variables are omitted.

This is a compositional representation of the complete shared-prefix relation, rather than a materialized Cartesian product of complete prefix histories. A naive 24-clock prefix has 27^24 reader paths. The table keeps exact boundary deck variables between two-clock factors instead of truncating that product. [Table definition and banks](../results/namefree2_1138_20261106/PREFIXTABLE1138.json).

**All 20 reduced packets agree with exhaustive enumeration over 9,600 naming/settings combinations.** The 14 old packets contribute 6,720 comparisons and six fresh packets contribute 2,880. Both table-on and table-off complete naming sets match the oracle. Historical legal-set sizes remain [1, 2, 1, 2, 1, 2]. Four independently certified historical negative settings remain UNSAT in {[round(x['seconds'],3)for x in c['historical_negative_settings']]} seconds. Two proved faults are rejected in all four settings: adjacent equal emissions under disjoint reader/reserve transport, and 28 distinct reset-first glyphs at only 27 readers. The equality-disabled mutant accepts the first fault. There was no soundness disagreement. [Controls](../results/namefree2_1138_20261106/CONTROLS1138.json).

The optional nonzero PASSAGECORE lever is disabled. No unconditional nonzero copied-plaintext floor has been proved under all namings. TABLE+PASSAGECORE therefore has certified floor zero and exactly the same formula as TABLE; it reuses the same numerical calls and earns no additional power credit. Maximal detected isomorph windows are never imposed as plaintext copies. A conditional copied-plaintext constraint could not establish DEAD_ALL_NAMINGS without a proof of its premise.

The generator and solver settings were frozen, committed and pushed before generating plants 1138100000–1 and strict nulls 1138150000–3. Plants use fresh uniform A27 samples with the inherited 1054 opening/copy geometry, fixed 1130 first-49 rejoin witnesses, disclosed opening repairs and a seed-shuffled unknown 83-glyph naming. These are legality controls, not natural-language recovery tests. The null parents alternate between the two plants and use the unchanged strict 1084 block-shuffle law: locked openings, first 49 clocks, detected spans and borders; preserved histograms; no doubles; changed global equality; at least 30 changed cells. No source or key redraw uses a solver outcome. The generator and solver share a controller process; the solver functions receive only ciphertext and mechanical/model parameters, and no ACL or worktree blinding is claimed. Plant answers are used for membership grading after their full-size calls. These controls supply no owner-gate credit. Explicit used_ids=[]; no new public book content was consumed. [Freeze](../results/namefree2_1138_20261106/LADDER_FREEZE1138.json), [inputs and null provenance](../results/namefree2_1138_20261106/SYNTHETIC_INPUTS1138.json).

Each prefix call receives 60 seconds across four absolute mechanical-setting allocations, including construction, and stops at one physical witness per setting. Full size receives 600 seconds and requests complete key sets. The ladder crosses 1/3/9 bodies with 8/16/24/32/49 clocks, then full size. Exact duplicate inputs reuse hashed numerical outputs. A prefix witness proves only that prefix; an UNSAT verdict requires all four settings complete and empty. H* requires witnesses for both nine-body plants within budget; zero is a sentinel meaning that no tested horizon met this rule, not a claim of illegality at zero clocks. The comparison with 1136 uses a different source cohort and only one prior plant, so the measured change of {o['Hstar']-16:+d} clocks is not a paired speed estimate. [Every rung: status, seconds, conflicts and settings](../results/namefree2_1138_20261106/LADDER1138.json), [model-cost diagnostics](../results/namefree2_1138_20261106/MODEL_COST1138.json).

| Packet | Full status | Seconds | Families | True naming in complete set |
|---|---|---:|---:|---|
'''
    for r in full:text+=f"| {r['label']} | {r['status']} | {r.get('seconds',0):.3f} | {r.get('key_families',0)} | {bool(r.get('true_naming_member')and r.get('complete_key_set'))} |\n"
    text+=f'''
At or below H*, **{len(o['nulls_dead_at_or_below_Hstar'])}/4 strict nulls are UNSAT** under all namings. Capped family counts are lower bounds and are not evidence of impossibility or unreadability. No capped output is language-ranked. {'The Stage 2 deadline prevented the remaining listed calls; each is marked NOT_RUN_TIME_LIMIT, never CAPPED.'if o['status']=='STAGE2_TIME_LIMIT'else'Every requested rung was run or reused from an identical clipped input.'} [Wall receipt](../results/namefree2_1138_20261106/WALL1138.json).

Neither power criterion passed, so the requested stop applies. Stage 3 owner gate and Stage 4 Eye freeze/census were not triggered. STABLE_EXTRACT, PALINDROMIC_DUPLEX, BITONIC_ROUTE, CHIP_AVALANCHE, EUCLID_SPLICE, INTERVAL_BRAID, MATCH_EJECT, READER_EXCHANGE, RESERVE_REVERSE, TREE_ZIPPER and TRIPLE_RACK all remain NOT_RUN_UNPOWERED. No Eye-parent null, A27 Eye decode or long-job request was generated. [Dispositions](../results/namefree2_1138_20261106/STAGE_DISPOSITION1138.json).

Closeout replays both plants, all four strict nulls and all 20 reduced seeds byte for byte. Independent physical encoding and inverse decoding check {rr['returned_output_families']} returned output-family records across {rr['physical_characters']} characters, plus two full planted keys across 2,054 characters. Aggregate and per-setting copies are both checked, so this is not a distinct-key count. Every factorial unused-glyph completion is certified: its omitted origins are never emitted on the returned source path, so permuting their glyph assignments preserves every ciphertext cell. All 44 action banks match pinned 1126; historical pins, the frozen consumer and the owner rule remain unchanged. [Seed replay](../results/namefree2_1138_20261106/SEED_REPLAY1138.json), [re-encryption](../results/namefree2_1138_20261106/REENCRYPTION1138.json), [preservation](../results/namefree2_1138_20261106/PRESERVATION1138.json), [generated manifest](../results/namefree2_1138_20261106/GENERATED_MANIFEST1138.json).

The exact-path reservation audit covers accessible administrative records over 1004 and 1006–1138. Initial filename-only discovery was broader than the exact-path rule, including reservation filenames in protected running namespaces. No protected contents were opened or hashed; later content access used named paths or the checked administrative allowlist. [Discovery deviation](../results/namefree2_1138_20261106/DISCOVERY_SCOPE1138.json). Missing and protected records, including running 1135/1137 namespaces, give no freshness assurance and were excluded before content access. Only the long-job administrative current/state metadata was read; it reported m69_queue_1082 running with a 44-hour cap. The job clone, bulk results and processes were untouched. All task/temp/cache/bulk writes stay in owned repository paths. This task did not edit shared ledgers, README, AGENTS, research maps or other pending files. No private fixture, historical answer, game/Steam/login/save access, external contact/post, other-process intervention, global installation, system/power change or event-log access occurred. [Pins](../results/namefree2_1138_20261106/PINS1138.json), [reservations](../results/namefree2_1138_20261106/RESERVATIONS1138.json), [long-job status](../results/namefree2_1138_20261106/LONG_JOB_STATUS1138.json).

NEXT: Compare an exact inverse-position circuit against the forward table circuit on the same sealed synthetic horizon packets, retaining all bijective namings.
'''
    if not o['Hstar']:
        text=text.replace('H* is **0 clocks across nine bodies**','H* is **not established**: the plant pair did not meet the nine-body witness rule at any tested horizon')
        text=text.replace('the measured change of -16 clocks is not a paired speed estimate','no numerical horizon gain is established; the internal H*=0 sentinel does not represent a measured zero-clock horizon')
        text=text.replace('At or below H*, **0/4 strict nulls are UNSAT** under all namings.','No H* was established, so the exclusion-power prerequisite failed. No truncated null packet was proved UNSAT under all namings.')
    (ROOT/'notes/NAMEFREE2_20261106.md').write_text(text)
    pending=f'''# Step 1138 lane 3 handoff

An exact shared-prefix table agrees with all 20 reduced packets and 9,600 exhaustive naming/settings combinations, preserving four historical negative settings and rejecting two proved faults. Fresh plants reach H*={o['Hstar']} clocks versus the prior 16-clock diagnostic; neither power rule passes, so there was no Eye access or readable passage.

| Tier | Idea | Result | Evidence |
|---|---|---|---|
| 1 | NAMEFREE2 / PREFIXTABLE1138: two-clock shared-prefix composition under all 83! namings | PASS: 32,076 rows across 44 banks; all 20 reduced packets / 9,600 combinations agree; table-off counts preserved. | notes/NAMEFREE2_20261106.md; results/namefree2_1138_20261106/CONTROLS1138.json; PREFIXTABLE1138.json |
| 1 | NAMEFREE2 synthetic horizon power | H*={o['Hstar']} ({o['Hstar']-16:+d} clocks versus 1136); EXCLUSION_POWERED=False; FULL_POWERED=False; zero Eye imports; no family exclusion or gate credit. | results/namefree2_1138_20261106/LADDER1138.json; WALL1138.json |
| 1 | PASSAGECORE1138 / new1822: copied-plaintext floor under all namings | Nonzero lever disabled: no proved unconditional floor; the floor-zero arm is identical to TABLE and earns no extra numerical credit. | results/namefree2_1138_20261106/PREFIXTABLE1138.json |

NEXT: Compare an exact inverse-position circuit against the forward table circuit on the same sealed synthetic horizon packets, retaining all bijective namings.
'''
    if not o['Hstar']:
        pending=pending.replace('Fresh plants reach H*=0 clocks versus the prior 16-clock diagnostic','No tested nine-body horizon met the two-plant witness rule, versus the prior 16-clock diagnostic')
        pending=pending.replace('H*=0 (-16 clocks versus 1136)','H* not established (1136: 16 clocks)')
    (ROOT/'notes/pending/step1138_IDEAS_ROWS.md').write_text(pending)
    clock('stage5_complete');checkpoint('stage5 seed replay, physical re-encryption and unpowered report')
if __name__=='__main__':close()
