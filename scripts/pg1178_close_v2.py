"""Reporting-only extension after1178F freeze; all scientific files remain pinned."""
from pg1178_common import *

def main():
    clock('stage5_start');check_pins();verified=[];chars=0
    for p in sorted((G/'outputs').glob('*.json')):
        if p.name.endswith(('.native.json','.resource.json')):continue
        o=read(p)
        if not isinstance(o,dict) or o.get('status')!='SAT' or not all(k in o for k in ('key','sigma','plaintext')):continue
        ip=G/'inputs'/p.name;assert ip.exists(),str(ip);spec=read(ip)
        assert independent.replay('POLEFIX17',o['key'],o['sigma'],o['plaintext'])==spec['ct']
        n=sum(map(len,spec['ct']));chars+=n;verified.append(dict(output=pin(p),input=pin(ip),characters=n,independent_exact=True))
    seals=[]
    for p in sorted(R.glob('SEAL_*.json')):
        x=read(p)
        for k in ('input','output'):
            if x.get(k):assert pin(ROOT/x[k]['path'])==x[k]
        seals.append(pin(p))
    write(R/'REPLAY1178.json',dict(returned_keys=len(verified),characters=chars,keys=verified,seals_verified=len(seals),independent_encrypter=pin(ROOT/'scripts/np1174_independent.py')))
    children=[json.loads(line) for line in (R/'CHILDREN1178.jsonl').read_text().splitlines()]
    native=[read(p) for p in (G/'outputs').glob('*.resource.json')]
    native += [read(p) for p in (G/'pinned/baseline_controls').glob('*.resource.json')]
    filters=[read(p) for p in (G/'logs').glob('*.prefilter.monitor.json')]
    allrows=children+native+filters;research=[x for x in allrows if not x.get('tag','').startswith('preflight_')]
    resources=dict(peak_recorded_rss_bytes=max([x['peak_rss_bytes'] for x in allrows]+[0]),research_peak_recorded_rss_bytes=max([x['peak_rss_bytes'] for x in research]+[0]),outer_reasons=dict(collections.Counter(x['reason'] for x in children)),native_reasons=dict(collections.Counter(x['reason'] for x in native)),prefilter_reasons=dict(collections.Counter(x['reason'] for x in filters)),all_recorded_children_reaped=all(x['reaped'] for x in allrows),max_numerical_workers=2,library_threads_per_worker=1,cap_per_child_gib=6,elapsed_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),start=START.isoformat(),deadline=DEADLINE.isoformat())
    resources['nice_requests_denied']=[name for name in ('gate_controller.log','pilot_controller.log') if (G/'logs'/name).exists() and 'setpriority: Operation not permitted' in (G/'logs'/name).read_text()]
    assert resources['all_recorded_children_reaped'];write(R/'RESOURCES1178.json',resources)
    frozen=read(R/'FREEZE1178F.json')
    for x in frozen['scripts']:assert pin(ROOT/x['path'])==x
    write(R/'FINAL_AUDIT_CODE1178.json',dict(scope='Reporting-only extension: original frozen science and reporting files remain byte-identical; no solver, filter, input, framing, budget, selection or verdict changed after Eye import',frozen_files_verified=len(frozen['scripts']),report_code=pin(Path(__file__))))
    inventory=read(G/'reservation_inventory.json');books=read(R/'SOURCES1178.json')['books']
    for b in books:
        assert b['book'] not in inventory['ids']
        for k in ('raw','normalized'):assert pin(ROOT/b[k]['path'])==b[k]
    write(R/'SOURCE_AUDIT1178.json',dict(books=[b['book'] for b in books],all_unreserved_at_snapshot=True,all_raw_and_normalized_pins_verified=True,continuous_source_tree='Exact36pair tree independently asserted by inherited source generator on every plant',inventory=pin(G/'reservation_inventory.json'),scope='Committed administrative reservation metadata at stage0; explicitly forbidden1176/1177 content and uncommitted metadata excluded'))
    regeneration=read(R/'REGENERATION_AUDIT1178.json');assert regeneration['status']=='PASS' and regeneration['gate_run_specs_verified']==8
    review=read(R/'TEXT_REVIEW1178.json');assert review['executor_reviewed'] is True
    texts=G/'outputs/RETURNED_TEXT1178.jsonl'
    if texts.exists():assert pin(texts)==review['artifact']
    else:assert review['returned']==0
    manifest=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not any(x in p.relative_to(G).parts for x in ('tmp','cache'))]
    write(R/'GENERATED_MANIFEST1178.json',dict(files=manifest,total_bytes=sum(x['bytes'] for x in manifest),regeneration='Restore frozen books/catalogue/native artifacts with /Users/vycdev/eyeloop/venv/bin/python scripts/pg1178_regenerate_v2.py. Then fresh-owned replay area only: pg1178_ladder.py; pg1178_gate.py; if passed pg1178_pilot.py then pg1178_pilot_v2.py and pg1178_stage4.py; optional pg1178_stagef.py; independent review then pg1178_close_v2.py. Original frozen artifacts must not be overwritten. Eye importer is guarded to one original source read; regeneration does not import the Eye packet.',dependencies=dict(python=sys.version,numpy=np.__version__,platform=sys.platform,compiler='Apple clang++ -O3 -std=c++17',solver='Unmodified1174 exact native puzzle phase-image propagator; libproc own-child supervision'),input_pins=pin(R/'PINS1178.json')))
    ladder=read(R/'LADDER1178.json');gate=read(R/'OWNER_GATE1178.json');pilot=read(R/'MENU_PILOT1178.json') if (R/'MENU_PILOT1178.json').exists() else None
    menu=read(R/'EYE_MENU1178.json') if (R/'EYE_MENU1178.json').exists() else None
    rdecode=read(R/'EYE_R1178.json') if (R/'EYE_R1178.json').exists() else None
    legality=read(R/'EYE_LEGALITY1178.json') if (R/'EYE_LEGALITY1178.json').exists() else None
    readable=review.get('readable',False)
    next_task=review.get('NEXT','Continue the unsubmitted frozen1178 menu remainder under lane3 ownership.' if menu and menu['status']!='COMPLETE' else 'Test a fresh ciphertext-only POLEFIX17 recovery cohort using an exact search forecast before proposing a longer run.')
    lines=['# POLEGATE — step1178, lane2','', '**Readable Eye text appeared.**' if readable else '**No readable Eye text appeared.**','',f'Start **{START.isoformat()}**; hard deadline **{DEADLINE.isoformat()}**. All elapsed time counts as awake on this owner-declared nonsleeping Mac. Closeout elapsed **{resources["elapsed_seconds"]:.1f}s**; at most two numerical workers, one library thread each,6GiB per child. All own recorded children are reaped. Shared IDEAS,README,AGENTS and research map are untouched.','', 'The POLEFIX17 decoder and native binary are unchanged from1174; only module output locations are redirected into generated/pg1178. The complete83-coordinate inverse naming remains hidden. No language score chooses a key. SAT requires a legal complete witness; independent physical re-encryption checks every returned body. A capped search is WALL/UNKNOWN at its stated horizon, never a model rejection.','', 'Eight fresh public English books were checked against committed reservation metadata and selected solely for continuous-prose exact36-pair opening-tree feasibility before keys/ciphertexts or recovery outcomes. Gate books4–7 were unused in the ladder. Each source body is a continuous normalized prose window; no joined text, Eye equality mask, copied core, flatness or no-double constraint is manufactured. All frozen source hashes verify.','', 'The crib rule is exactly1174 C12 with the length replaced: each body supplies min(Cn,OPEN[body]) letters, OPEN=[24,24,24,5,9,5,20,20,20]. R supplies no plaintext. This preserves the five-letter openings for bodies3and5; it does not add suffix knowledge.','', '|Fresh rung|Plant0 correct/status; seconds; nodes|Plant1 correct/status; seconds; nodes|Matched nulls|Disposition|','|---|---|---|---|---|']
    lines.insert(6, 'Scope: the frozen POLEFIX17/A27 bank, public charts and shared hidden83-symbol naming only; no broader alphabet, framing or cipher-family exclusion is claimed.')
    for row in ladder['rows']:
        values=[]
        for p in row['plants']:
            count=p.get('grade',{}).get('correct');values.append(f'{count if count is not None else p["status"]}; {p.get("seconds")}; {p.get("nodes")}')
        lines.append(f'|{row["rung"]}|{values[0]}|{values[1]}|{", ".join(x["status"] for x in row["nulls"])}|{row["status"]}|')
    lines+=['',f'**L-star={ladder["Lstar"]}**, weakest order R<C6<C8<C12. The C12 pair from1174 stands without regrading. Fresh R caps900s; C8/C6 caps600s; powered-rung nulls receive identical caps.','',f'Equal-budget owner gate **{gate["status"]}**: correct counts **{gate["correct"]}/1027**, {gate["successes"]}/4 successes; nulls **{gate["null_status"]}** ({gate["null_UNSAT"]} UNSAT, {gate["null_CAPPED"]} capped with no output).','', 'GATE_FREEZE1178 was pushed before gate generation. All eight input/output seals were committed before accuracy grading. At least3/4 must recover>=1007/1027 and exactly re-encrypt every body under a legal recovered key, jointly certifying every residual difference; all four matched nulls must be UNSAT or capped with no returned output. A3/4pass is marginal. This is single-executor procedural separation, not OS-enforced blinding.']
    if (R/'SUPPLEMENTAL_NULL1178.json').exists():lines+=['','First capped-null double-cap supplemental record: '+json.dumps(read(R/'SUPPLEMENTAL_NULL1178.json'))+'. The frozen gate verdict is unchanged.']
    if pilot and pilot['status']=='PASS':
        lines+=['',f'The final no-branch filter adds per-candidate phase-domain injective matching to the unchanged1174 fixed-point propagation and global matching. Every legal global naming restricts to an injective matching in each phase, so removing a candidate without one is sound. It retains all **{pilot["true_crib_survivals"]}/4** true gate cribs and compares **64 explicit wrong-crib faults** with full search: **{pilot["full_verdicts"]}**. Those faults change one letter for a same-clock repeated glyph; they are validation controls, not a representative wrong-opening rejection rate. Filter time **{pilot["per_entry_seconds"]:.6f}s/entry**, decoy survivors **{pilot["survivors"]}/64 ({pilot["survivor_rate"]:.6f})**. A filter survivor is not SAT.','', 'The initial inherited-root-only filter retained64/64decoys; all64full15s diagnostic calls capped. Those baseline outputs are preserved. The stronger filter also passes120exhaustive5-symbol/2-phase/3-map oracle comparisons against complete brute-force and unchanged-native solution sets, including6SATcases; no true witness is rejected. The64explicit fault comparisons all prove UNSAT independently.']
        if pilot['menu_size']==0:
            bound=read(R/'PILOT_BUDGET_BOUND1178.json')
            lines+=['',f'**No positive ordered menu prefix is feasible under the45minute sizing rule.** The required512parent-null entries alone forecast **{bound["parent_only_observed_pilot_forecast_seconds"]/60:.2f}minutes** even charging only the observed15s-capped pilot runtimes. Charging the600s full-call budget for unresolved survivors forecasts **{bound["parent_only_600s_charged_forecast_seconds"]/3600:.2f}hours**. This is a conditional planning forecast from synthetic inputs, not a runtime lower bound for the Eye. It is a genuine fixed-budget obstruction, not a model rejection.','',f'Executed menu size **0**. Truncation/dedup totals: `{pilot["unique_counts"]}`. The4096literal rows become3362distinct C8cribs (734merged); the equal decoy draft uses3362entries, and the two parent drafts each retain256entries. No required parent controls are silently removed to manufacture a fitting menu.']
        else:
            lines+=['',f'The measured45minute forecast selects raw prefix {pilot["raw_prefix_count"]}/4096 with {pilot["menu_size"]}distinct real cribs, equal decoys and256entries on each parent. Forecast {pilot["forecast_wall_seconds"]:.2f}s; truncation/dedup totals `{pilot["unique_counts"]}`.']
    elif pilot:lines+=['','Menu pilot: '+str(pilot['status'])+'. A ciphertext-only gate requires no opening menu.']
    else:lines+=['','Stage3/4 literal menu not authorized because the fresh gate did not pass.']
    if menu:
        if menu.get('draft_only'):
            lines+=['', 'FREEZE1178 records the infeasible menu disposition and was pushed before StageF. **Stage4 made no Eye import, prefilter or full crib call.** Its entire concrete menu is an unsubmitted long-job draft, with every entry UNRUN because the mandatory parent controls exceed the frozen45minute plan. Lane3 owns submission; no job was submitted. StageF later makes the sole original packet import under its own separate freeze.']
        else:
            lines+=['',f'FREEZE1178 was pushed before Eye access. Menu status {menu["status"]}; full-survivor calls use600s in every arm, with real/equal-decoy interleaving and two strict parent controls.']
        lines+=['', '|Arm (draft if unrun)|Declared entries|SAT|UNSAT|CAPPED|UNRUN|Full calls|','|---|---|---|---|---|---|---|']
        for arm,s in menu['arms'].items():
            c=s['verdicts'];lines.append(f'|{arm}|{s["total"]}|{c.get("SAT",0)}|{c.get("UNSAT",0)}|{c.get("CAPPED",0)}|{c.get("UNRUN",0)}|{s["full_calls"]}|')
        lines+=['',f'MENU_EXCESS={menu["MENU_EXCESS"]}. A higher real-menu SAT rate is only MENU_EXCESS, not recovered plaintext. Unrun entries have no negative result; REQUEST_DRAFT_1178_READY is unsubmitted and lane3 owns submission.']
    if rdecode:lines+=['',f'Single frozen ciphertext-only Eye decode at1800s: **{rdecode["result"]["status"]}**. Every returned decryption is read and independently replayed.']
    if legality:
        lines+=['','FREEZE1178F was pushed before this stage imported the cached/framed packet. Exact full free-naming legality uses900s per packet; optional prefix calls use equal30s caps.','', '|Horizon|Eye|Parent0|Parent1|Opening0|Opening1|iid0|iid1|','|---|---|---|---|---|---|---|']
        for h in (1027,98,255,512,768):
            ss=[]
            for kind in ('eye','parent0','parent1','conditioned0','conditioned1','iid0','iid1'):
                rr=[r for r in legality['rows'] if r['horizon']==h and r['kind']==kind];ss.append(rr[0]['status'] if rr else 'UNRUN')
            lines.append('|'+str(h)+'|'+'|'.join(ss)+'|')
        ranks=read(R/'FIRST_DEATH_RANKS1178.json');lines+=['','First-death intervals and rank ranges: '+str([(x['kind'],x['first_death_lower'],x['first_death_upper'],[x['rank_lower'],x['rank_upper']]) for x in ranks['rows']])+'. A missing upper bound is right-censoring; a capped horizon is never called death. Overlapping rank intervals do not identify an Eye-specific effect.']
    else:lines+=['','StageF not run: '+review.get('stageF_omission','time limit or readable-output stop, as recorded in stage clocks')+'.']
    lines+=['', 'Regeneration audit: four initial gate base-packet paths were reused for run specs containing the same ciphertext plus the frozen crib and600s budget. The original base bytes are reconstructed separately and match every original source hash exactly; all8actual sealed gate specs match the frozen ciphertext/crib/budget, with no supplied key or naming. No sealed run file or original receipt was replaced. The initial restore assertion exposed this filename alias; pg1178_regenerate_v2.py now handles both representations explicitly and passes8book/6base/8run-spec checks.']
    scope=read(R/'INPUT_SCOPE_DISCLOSURE1178.json')
    lines+=['', f'Input-scope disclosure: the stage0 filename substring included preservation-named and other reserve-labelled research receipts as well as reservation metadata: {scope["classification"]}. This was broader than reservation metadata. No referenced payload was followed; the conservative excluded-book set cannot make a reserved book fresh. The original inventory is preserved and no source/solver was tuned from receipt contents beyond excluded book IDs. Future inventories should use explicit reservation/reserve basenames.']
    lines+=['', 'Per-process nice -n10 requests for the gate and initial pilot were denied by the sandbox (Operation not permitted); execution retained inherited priority. No system/other-process priority or power setting was changed.']
    lines+=['',f'Independent replay verifies **{len(verified)} returned keys / {chars} characters**, and **{len(seals)}** input/output seals. Recorded child RSS peak **{resources["peak_recorded_rss_bytes"]/1024**2:.2f}MiB**, research-only peak **{resources["research_peak_recorded_rss_bytes"]/1024**2:.2f}MiB**; the former includes deliberate resource preflights. Outer reasons `{resources["outer_reasons"]}`, native `{resources["native_reasons"]}`, filter `{resources["prefilter_reasons"]}`. All recorded children reaped. Coordinator/source-preflight RSS is not comprehensively sampled, so this is a child-resource statement.','', 'The public framed packet SHA is92163ee3; the original source is imported once total, then only the local cached packet is reused. All nine structural facts were already exposed; no held-out-message claim or Eye-dependent solver/source/menu tuning is made. No protected1176/1177 content, private fixture, historical Eye answer, game/save/login, contact, external research post, unrelated process, system/power setting or event log is accessed. All task bulk/temp/cache writes stay in this repository. Public Gutenberg downloads require no login.','', '[Pins](../results/polegate_1178_20261107/PINS1178.json) · [Ladder](../results/polegate_1178_20261107/LADDER1178.json) · [Gate](../results/polegate_1178_20261107/OWNER_GATE1178.json) · [Replay](../results/polegate_1178_20261107/REPLAY1178.json) · [Resources](../results/polegate_1178_20261107/RESOURCES1178.json) · [Bulk manifest](../results/polegate_1178_20261107/GENERATED_MANIFEST1178.json)','', 'NEXT: '+next_task]
    (ROOT/'notes/POLEGATE_20261107.md').write_text('\n'.join(lines)+'\n')
    plain_summary=(f'POLEGATE powered {ladder["Lstar"]} and passed the equal-budget owner gate marginally with {gate["successes"]} of four exact texts and {gate["null_UNSAT"]} UNSAT nulls. '+('Readable Eye text appeared.' if readable else 'No readable Eye text appeared; the mandatory menu controls exceeded45minutes, and frozen legality results retain their stated finite-budget limits.'))
    pending=['# Step1178 — owned pending Tier1 rows','',plain_summary,'', '|Hypothesis|Expected observation / test|Result|Numerical evidence|','|---|---|---|---|']
    for row in ladder['rows']:pending.append(f'|POLEFIX17 hidden naming at {row["rung"]}|Two fresh continuous-prose plants plus equal-budget matched nulls if powered|UNCLEAR for puzzle solution; {row["status"]}|{[p.get("grade",{}).get("correct",p["status"]) for p in row["plants"]]}; caps{row.get("horizon")}s|')
    pending.append(f'|Equal-budget POLEFIX17 owner recovery gate|Freeze before generation; seal8outputs before grading|{gate["status"]}; synthetic calibration|{gate["successes"]}/4; {gate["correct"]}; nulls{gate["null_status"]}|')
    if pilot and pilot['status']=='PASS':pending.append(f'|Sound nonbranching POLEFIX17 menu filter|Inherited propagation and injection matching; true cribs plus64wrong cribs|Prerequisite passes; no cipher SIGNAL|4/4true; {pilot["survivors"]}/64survivors; {pilot["per_entry_seconds"]:.6f}s/entry|')
    if menu:pending.append(f'|Frozen1172opening menu under gated POLEFIX17|Equal decoys and2freshparentmenus|{"SIGNAL readable output" if readable else "UNCLEAR; no readable text"}|{str(menu["arms"])}|')
    if legality:pending.append('|Exact full free-naming POLEFIX17 Eye legality|900s Eye plus2parent/2opening/2iid; censored first-death ranks|UNCLEAR at capped horizons; exact UNSAT scoped only to stated model|'+str([(r['kind'],r['status']) for r in legality['rows'] if r['horizon']==1027])+'|')
    pending+=['','[Full report](../POLEGATE_20261107.md)']
    pending_path=ROOT/'notes/pending/step1178_IDEAS_ROWS.md';pending_path.parent.mkdir(parents=True,exist_ok=True);pending_path.write_text('\n'.join(pending)+'\n')
    clock('stage5_complete',returned_keys=len(verified),characters=chars);checkpoint('stage5 replay resources manifest report pending rows')
if __name__=='__main__':main()
