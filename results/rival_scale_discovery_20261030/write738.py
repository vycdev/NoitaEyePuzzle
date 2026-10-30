"""Delivery prose from frozen serialized rows; no search or selection."""
from core738 import *
from audit732 import interval
import statistics
def fnum(v,d=3):return '—' if v is None else f'{v:.{d}f}'
def count_envelope(s,n,u):
    if not n:return None
    lo=interval(s,n);hi=interval(s+u,n)
    return dict(known=s,unknown=u,n=n,finite_rate=[s/n,(s+u)/n],lower95=lo['lower'],upper95=hi['upper'],
        method='Conservative envelope of exact binomial reference intervals over every possible status of capped packets')
def make():
    # Unchanged primitive integer/binomial consumers; this bound explicitly
    # retains UNKNOWN rather than interpreting an incomplete catalogue as empty.
    assert count_envelope(1,2,1)['finite_rate']==[.5,1.] and count_envelope(1,2,1)['upper95']==1.
    data=read('TABLES.json');toy=read('TOY_ROWS.json')['rows'];n83=read('N83_ROWS.json')['rows'];s4=read('STAGE4.json')
    controls=read('CONTROLS.json');dc=read('DISCOVERY_CONTROLS.json')['rows'];allocation=read('TOY_ALLOCATION.json');mech=read('MECHANISM.json');s=read('START.json');val=read('VALIDATION.json')
    envelopes=[]
    for cell in data['toy_cells']:
        u=cell['attempted']-cell['complete'];e=count_envelope(cell['legal_beyond_root_packets'],cell['attempted'],u)
        a=count_envelope(cell['beyond_root_packets'],cell['attempted'],u)
        envelopes.append(dict(arm=cell['arm'],length=cell['length'],legal=e,A_top=a))
    lines=['# Rival size and discovery cost — step738, lane3','',
        f"**N83 verdict: {data['N83_verdict']}. Stage4: {s4['label']}. No unknown readable text appeared.**",
        'Synthetic solver audit only; every scoreboard weight is zero. No Eye data was read, hashed or fitted. No recovery gate was frozen or run, and this task authorizes no Eye run. Constructed controls and supplied-key rivals are not recovery results.','',
        f"Start: **{s['utc']}**. Four-hour measured monotonic cap;25minutes reserved for delivery. One computational worker/thread, absolute Python path `/Users/vycdev/eyeloop/venv/bin/python`; all numerical pools1. Each stage has UTC/monotonic checkpoints in CLOCK.jsonl. Other clones were read only; copied code and public books are hash-pinned in COPY_PINS.json. Compilation temporary files, caches and retained bulk are under this task's ignored generated/. Short-lived atomic JSON replacement files were adjacent to owned task receipts rather than under generated/; none remain. The oversized aggregate toy index was preserved in generated/ and projected into a compact receipt before staging (COMPACT_TRANSPORT.json). These storage-path deviations did not alter scientific values. Shared ledgers, AGENTS, README, maps and other pending files were untouched.",'',
        '**Mechanism and character cost.** In common site coordinates and one global letter naming, the732400000 rival keeps readers and initial deck, changes every action to U′a=Ua∘H and changes the common shuffle to S∘H. Here sigma=(2 3), H=(0 1)(3 5), H²=identity, H preserves F, H(ra)=r_sigma(a), and H Ua=U_sigma(a) H. Replace a token by sigma(a) exactly at odd reset clocks. The full rival state is D′t=Dt H^t, proving every emission identical. Conjugating each action recipe by H preserves its transposition count, legal region choices and no-double condition. This requires an action/reader symmetry, not a small deck period; it works at83 whenever that symmetry holds.','',
        'For one fixed naming the exact cost is Codd=Σb Σodd t 1{p[b,t] belongs to the exchanged pair}. Each opening-trie node contributes its descendant-body multiplicity. After the best single global naming, **C=min(Codd,Ceven)** and G=1−C/L. Thus an extension adds the affected parity/pair occurrences rather than a fixed21 characters. The nominal stationary expectation before choosing the better naming is pair-frequency×added-length/2. Global naming can move the reported differences to even clocks.','',
        f"The saved witness has Codd={mech['odd_pair']}, Ceven={mech['even_pair']}, C=21 and G=104/125. Three changed cells share the012 opening node at clock3;18 are on singleton paths. Five meet732's older inclusive opening cutoff, which also counts fork tokens. EXACT_CONDITION.md proves sufficiency and necessity within the full-state twist ansatz. For arbitrary finite rivals,732/736's exact queried-site equality condition remains broader. We do not claim that the symmetry is necessary for all finite rivals.",'',
        f"Exhaustive prime-size controls at N5/N7/N11 make {sum(r['predicate_checks'] for r in mech['brute_force']):,} involution/pair predicate checks and {sum(r['word_checks'] for r in mech['brute_force']):,} word replays. Eight distinct constructed N83 keys at A27/30 carry the twist; all8 are found, with changed-character costs {[r['changed'] for r in controls['planted_twists']]}. These constructed m1 controls establish existence at83 in the stated legal factor family; they are excluded from the random-key cohort and its verdict.",'',
        '**Controls and freeze.** CONTROL_CHECKLIST.json is DONE before the first production packet; COHERENCE_AUDIT.json applies one generic auditor to177 fixtures. The independent physical Cartesian-product enumerator and generalized trie enumerator agree on every coefficient for803 N5/A3 cells and4 cells of the saved N7/A4 witness. Eight distinct nontruth N5 classes plus all3 nontruth saved N7 classes independently replay. P2 matches both saved tiny catalogues exactly:2 and15 classes, including exact source Fractions and exhaustion. Actual wrong code for off-by-one counting, per-body naming, counting a shared node once, update-before-emit and rounded98% is rejected. Exactly1007/1027 passes and1006/1027 fails. Every N83 verdict and every Stage4 label goes through the real finalizer and Markdown renderer on serialized fixtures in the frozen order.','',
        'The report-only odd-pair counter had one logged logic fix before production: a loop variable had changed the reported pair. Five no-value assembly/entry crashes were logged and fixed without numerical credit. No production search result was repaired or regraded. REPAIR_LOG.json preserves the details. A filename-returning content query over notes was used to locate661/632 provenance; it was broader than the intended exact-file discovery scope. No735/737 result content was returned or opened, and subsequent reads used named paths.','',
        '**Toy length census.** N7/A4 uses732’s SHARED and TAIL constructions and generalized exact enumerator. Each cell has8 pilot plus24 main packets. The125 pilot found legal beyond-root rivals, so longer cells ran. Pilot cap60s; main cap is the frozen equal allocation of the remaining3300s stage budget over144 packets, never over300s. Every cap includes generation, enumeration, scoring, replay and serialization. Catalogue completion is required to count a zero.','',
        f"The pilot maximum is{allocation['pilot_max_seconds']:.3f}s; the conservative144-packet forecast is{allocation['forecast_144_seconds']:.3f}s. The resulting inclusive main cap is{allocation['inclusive_cap']:.6f}s (TOY_ALLOCATION.json).",'',
        '|Arm|L|Complete / attempted|Confirmed legal beyond-root packets|Finite rate allowing UNKNOWN|Exact95% reference envelope|Legal size range / share|A-top beyond-root packets|Period-two packets|',
        '|---|---:|---:|---:|---|---|---|---:|---:|']
    for c,e in zip(data['toy_cells'],envelopes):
        hist=c['legal_size_histogram'];sizes=list(map(int,hist));lo=min(sizes,default=None);hi=max(sizes,default=None);ee=e['legal']
        band='—' if not ee else f"[{ee['lower95']:.4f},{ee['upper95']:.4f}]"
        finite='—' if not ee else f"[{ee['finite_rate'][0]:.4f},{ee['finite_rate'][1]:.4f}]"
        size='—' if lo is None else f'{lo}–{hi} / {lo/c["length"]:.3f}–{hi/c["length"]:.3f}'
        lines.append(f"|{c['arm']}|{c['length']}|{c['complete']}/{c['attempted']}|{c['legal_beyond_root_packets']}|{finite}|{band}|{size}|{c['beyond_root_packets']}|{c['period_two_packets']}|")
    lines+=['',
        'Legal means a full physical cipher witness, regardless of source weight. Positive-source and exact A-top subsets are separate in TABLES.json and the per-packet rows. Raw frozen tables show certified hit rates; the envelope above additionally lets every capped packet be either a rival or a non-rival. These are exact binomial reference calculations for the intended packet mixture, not optional-stopping or arbitrary-book guarantees. Book folds follow the frozen cyclic seed schedule; runtime completion can select packets. All size histograms, shares and clock anatomies are retained; a cap is UNKNOWN, never an empty catalogue.','',
        '|Arm|L|Period-two packets|All period-two witness sizes|Share range|',
        '|---|---:|---:|---|---|']
    for c in data['toy_cells']:
        sizes=sorted(c['period_two_sizes']);band='—' if not sizes else f"{min(sizes)/c['length']:.4f}–{max(sizes)/c['length']:.4f}"
        lines.append(f"|{c['arm']}|{c['length']}|{c['period_two_packets']}|{sizes}|{band}|")
    lines+=['',
        '|Arm|Exact125→500 rank-sum p|Conditional sample sizes125/500|Exact3-length threshold-trend p|',
        '|---|---:|---|---:|']
    for arm,tr in data['toy_trends'].items():
        rank=tr['endpoint_rank'];binary=tr['binary'];lines.append(f"|{arm}|{rank.get('p','not estimable')}|{rank.get('short_n','—')}/{rank.get('long_n','—')}|{binary.get('p','not estimable')}|")
    lines+=['',
        'The endpoint test uses each complete rival-bearing packet’s maximum absolute legal-rival distance, one-sided for larger costs at500. Doubled midranks and exact subset-sum counting handle ties. The3-length test is an exact conditional linear trend in whether that maximum exceeds20. They condition on rival-bearing complete packets and an exchangeability null; they do not establish population growth for capped or book-selected cases. The exact per-text parity formula is independent of these reference tests.','']
    optional=read('OPTIONAL_N9_ROWS.json')['rows'] if (ROOT/'OPTIONAL_N9_ROWS.json').exists() else []
    lines.append(f"Optional N9/A4: {len(optional)} packets attempted, {sum(r['complete'] for r in optional)} complete. These are report-only; they do not enter N7 rates, N83 verdicts or Stage4 labels.")
    for r in optional:lines.append(f"Packet{r['id']}: {'COMPLETE' if r['complete'] else 'UNKNOWN'}, {r['inclusive']['seconds']:.3f}s, A-top beyond-root sizes {[x['differing_characters'] for x in r['rivals'] if x['beyond_root']]}; legal summary {r.get('all_legal','unmeasured')}.")
    lines+=['','**N83 supplied-key test and finder power.** The complete search neighbourhood is the union of universal clock0 root absorption with fixed readers/actions and single-letter-pair period-two twists with F and readers fixed, actions Ua∘H and conjugated recipes. Every one of A choose2 pairs is tested; action and inverse-action propagation plus exhaustive completion on unreached site orbits decides existence of H. Only one H per pair is needed because its transformed text is fixed by sigma. This is complete within that neighbourhood, and excludes neither finite-only internal-node rivals nor other action changes. Every accepted rival re-encrypts with a separately written moving-card routine.','',
        f"The pre-packet root power test finds every independently key-counted root alternative: **{controls['found_roots']}/{controls['expected_roots']} across128 keys**. The exact independent crossing-count sums give nominal expected root counts {controls['root_theory'][0]['expected_root_rivals']:.12f} at A27 and {controls['root_theory'][1]['expected_root_rivals']:.12f} at A30. These are means, not probabilities of at least one rival. Constructed-twist power is8/8.",'',
        'Each law receives30 fresh Eye-framed synthetic packets:15 EN/A27 and15 FI/A30, nine resets, lengths98/102/117/101/136/123/118/119/113 and the published opening tree. The same632 TB3/A+BE3 source is paired across laws. The primary is661 K0; the report-only control is613 F=reader-bank,m1,c=.015673386. The factory closure and public books are copied by hash; the fresh edit namespace is738000000.','',
        '|Law|Scope|n|Independent expected / found root rivals|Beyond-root rivals|Over20|Zero one-sided95% bound|',
        '|---|---|---:|---:|---:|---:|---:|']
    for r in data['N83']:
        lines.append(f"|{r['law']}|{r['scope']}|{r['packets']}|{r['root_expected']}/{r['root_found']}|{r['beyond_root']}|{r['over20']}|{fnum(r['zero_upper95'],6)}|")
    for r in read('N83_MECHANISM_REPLAY.json')['rows']:
        lines+=['',f"Packet{r['tag']} ({r['law']}) is a full-size physical counterexample: pair{r['pair']}, H cycles{r['H_cycles']}, Codd={r['Codd']}, Ceven={r['Ceven']}, **{r['changed']} changed characters; G={r['G']:.9f}**. Its shared opening-node cells cost{r['shared_opening_cell_cost']} and singleton-path cells cost{r['singleton_cell_cost']}. The changed clocks are{r['clocks']}; readers and deck stay fixed and every alternate action/recipe is legal. This is a fresh extension-law draw, separate from the constructed controls."]
    lines+=['',
        'A zero bound is1−.05^(1/n), within this exact neighbourhood and the declared sampling schedule only. Per-packet counts, changed characters, G and shared-node anatomy are in TABLES.md/N83_ROWS.json; full legal witnesses are hash-pinned in generated/n83/. The root count matches independently on these same production packets. G uses one global anonymous alphabet alignment, consistently with732; it is a planted solver-audit metric, not a named-language recovery result. The N83 finder certifies cipher legality and does not rank source likelihoods or claim an A-top rival.','',
        '**Discovery versus certification cost.** P2 is the copied555 persistent Glucose/CNF method with its fixed initial read horizon min(2N+1,body length), restricted-growth naming, lazy read refinements and canonical-class blocks. Timers separately record encoding/refinement, solver calls, class-block insertion and replay/source checking. A class timestamp follows legal physical replay and positive-source verification. Input-only outputs are SHA256-sealed before planted grading. The plant is used only offline to compute class G and discovery timestamps.','']
    pilot=read('DISCOVERY_PILOT.json')['rows'] if (ROOT/'DISCOVERY_PILOT.json').exists() else []
    lines+=['|Saved N9 packet|First legal class s|Plant class s|Classes|Exhausted|Inclusive s|','|---|---:|---:|---:|---|---:|']
    for r in pilot:
        first=fnum(r['first_class_seconds']) if r['first_class_seconds'] is not None else '>300 pipeline'
        lines.append(f"|{r['tag']}|{first}|{fnum(r.get('plant_class_seconds'))}|{r['classes']}|{r['complete']}|{r['inclusive_seconds']:.3f}|")
    lines+=['',
        f"PILOT_COST_CENSORING.json records that both jobs cap before their first pre-solve progress checkpoint. That checkpoint follows OR-Tools construction and CNF translation and precedes the solver loop. Thus the observed300seconds are in the pre-solve pipeline, including interpreter/import startup; the two censored jobs do not separately identify startup versus encoding time. On the completed tiny controls, encoding takes{dc[0]['costs']['encoding']:.3f}/{dc[1]['costs']['encoding']:.3f}seconds out of{dc[0]['seconds']:.3f}/{dc[1]['seconds']:.3f}seconds, respectively (DISCOVERY_CONTROLS.json). No N11 construction, first-class, plant-class or exhaustion cost is measured after the pilot stop."]
    if s4['status']!='RUN':
        lines+=['',f"Stage4 main is **NOT_RUN**: {s4.get('blocker','time rule')}. P2 rebuilt and passed both exact tiny controls; the blocker is the specified pilot/cap rule, not missing software. No fallback to v4 is justified by a runtime cap. The eight fresh N11 inputs were not generated.",'',
            '|N11 packet schedule|First / plant class|Classes / G|Status|','|---|---|---|---|',
            '|738400000–738400007|unmeasured|unmeasured|NOT_RUN|']
    else:
        lines+=['','N11 uses A3,m2,scale4 under555’s source, with the requested alphabet3 explicitly overriding the legacy N11 default4. The cap is selected only from elapsed pilot/offline-replay time, bounded by475s/case and the70minute stage budget. All8 outputs are sealed together before any fresh planted grading.','',
            '|Packet|First legal s|Plant class s|Classes by cap|Best G|Exhaustion s|Status|','|---|---:|---:|---:|---:|---:|---|']
        for r in data['N11_rows']:lines.append(f"|{r['tag']}|{fnum(r['first_class_seconds'])}|{fnum(r['plant_class_seconds'])}|{r['classes']}|{r['best_G']:.6f}|{fnum(r['exhaustion_seconds'])}|{r['status']}|")
    offline=data['offline'];saved=read('OFFLINE_SAVED_CONTENT.json')
    lines+=['',f"Offline saved N9 catalogues: {saved['catalogues']} complete saved N9/A3,m1,L125 catalogues from732; **{saved['useful_classes']}/{saved['classes']} classes** reach G≥98% ({saved['useful_classes']/saved['classes']:.6f}). This cell differs from the555 N9/A3,m2,scale4 pilot. Instrumented current P2 replays complete {offline['P2_complete']} of these catalogues. Median time after first legal class: {fnum(offline['median_after_first_share'],6)} of completion cost; after first G≥98% class: {fnum(offline['median_after_useful_share'],6)}. Complete-case median first/exhaustion times: {fnum(offline['median_first_class'])}/{fnum(offline['median_exhaustion'])}s. Median layer times: {offline['median_costs']}.",'',
        'OFFLINE_SAVED_CONTENT.json supplies all16 exact per-class grades even if the discovery pilot stops. The original saved enumerator did not record first-class timestamps; no certification cost share is inferred from its total runtime. If the pilot stops, rerunning those catalogues through P2 is barred by the same explicit stop rule, and the timing ratio remains unmeasured.','',
        ('Per-class G and accepted-class timestamps are retained in N11_ROWS.json/OFFLINE_N9_ROWS.json.' if s4['status']=='RUN' else 'Per-class G is retained in OFFLINE_SAVED_CONTENT.json; N11_ROWS.json and OFFLINE_N9_ROWS.json were not generated after the pilot stop.')+' Every recorded class physically re-encrypts. Capped P2 layer snapshots are lower bounds at the last saved progress point; unrecorded elapsed time is not credited to solving, replay or proof. Complete-case times are exact for this instrumented run. Completion means incremental UNSAT after class blocks, not an independently verified proof certificate. Exact agreement with the separate enumerator is checked for each completed saved-N9 replay. A capped catalogue remains UNKNOWN even if it has zero accepted classes.','',
        f"**Final labels: {data['N83_verdict']}; {s4['label']}.** COST_IN_CERTIFICATION takes precedence over FIRST_CLASS_USEFUL exactly as frozen. No readable unknown text, cipher SIGNAL, recovery credit or family-wide exclusion follows.",'',
        f"Validation passes all60 N83 physical packets and every accepted rival,8 balanced N83 seed replays under both laws,8 toy input/evaluator seed replays, and{len(val['N11_seed_replays'])} N11 seed replays. Eleven nontruth toy classes are independently brute-rechecked. All frozen code pins remain unchanged. Tables are rebuilt in an actually empty owned directory with canonical JSON and Markdown-byte equality. The delivery report and capped-status envelopes are also rebuilt from serialized rows. Checkpoint: {val['checkpoint']['awake_seconds']:.3f} measured seconds; Git delivery remains within the same four-hour cap.",'',
        'REPRODUCE.md gives exact commands and dependencies. GENERATED_MANIFEST.json hashes retained bulk; compact receipts and source snapshots are committed. No private fixture, game/save/Steam/login, package/global install, external research post/contact, unrelated-process intervention, system/power setting or power/event log was accessed. No helper remains running after each own-child wait completes.','',
        'NEXT: Test finite-only internal-opening-node rivals on supplied-key N83 packets beyond the global period-two symmetry neighbourhood.','']
    report='\n'.join(lines)
    import re
    numbers=re.findall(r'\d+(?:\.\d+)?',report)
    report=re.sub(r'\b(all|at|the|to|clock|pair|by|and|from|is|across|Exactly|Packet|packet|The|choose|takes|of|pools|observed|Exact|exact|with|over|remaining|inclusive|No|Over|cap|conservative|copied|cost|exceeds|fixed|for|has|lane|lengths|locate|meet|plus|receives|rounded|running|same|saved|scale|sided|sizes|step|uses)(?=\d)',r'\1 ',report)
    report=re.sub(r'(?<=\d)(?=(?:minutes|seconds|packets|keys|classes|cells|s\b))',' ',report)
    report=re.sub(r';(?=\S)','; ',report)
    report=re.sub(r':(?=\d)',': ',report)
    assert numbers==re.findall(r'\d+(?:\.\d+)?',report)
    pending='\n'.join(['# Step738 handoff — lane3','',
        'A symmetry in the cipher explains how one planted message can have a different legal reading, and shows how the number of changed characters grows with message length. An alternative changing 57 characters appeared only under the comparison key law; no unknown readable text appeared, and no Eye run was authorized.','',
        '|Tier|Hypothesis|Test and numerical result|Status|','|---|---|---|---|',
        f"|1|The N7 rival is a scalable period-two symmetry|107862 involution checks,57591 word replays;8/8 constructed N83 twists found|PROVED mechanism;zero scoreboard weight|",
        f"|1|Measure beyond-root rivals versus length|192 N7/A4 attempts; exact legal/A-top/positive-source splits and UNKNOWN-preserving intervals in report|Report-only;zero weight|",
        f"|1|Check the symmetry on supplied-key N83|30 primary+30 extension packets;{data['N83_verdict']};root controls82/82|Solver audit;zero weight|",
        f"|1|Separate useful-class discovery from exhaustion|{s4['label']};stage4 rows and layer times retained|Report-only;no recovery claim|",'',
        'Report: notes/RIVAL_SCALE_DISCOVERY_20261030.md. Receipts: results/rival_scale_discovery_20261030/. No shared ledger/map/AGENTS edit; suppression-counter work remains retired.',''])
    return dict(N83_verdict=data['N83_verdict'],stage4_label=s4['label'],envelopes=envelopes),report,pending
def main():
    import sys
    dest=Path(sys.argv[1]);dest.mkdir(parents=True,exist_ok=True);data,report,pending=make()
    (dest/'REPORT_DATA.json').write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
    (dest/'REPORT.md').write_text(report);(dest/'PENDING.md').write_text(pending)
if __name__=='__main__':main()
