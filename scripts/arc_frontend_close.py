"""Independent receipt recount, forecast, compact report and bulk manifest."""
from arc_frontend_common import *
from arc_frontend_check import check, input_plan
from arc_frontend_readability import readability
import statistics,collections

NEXT='Implement a compact finite-domain SAT version of the joint model, with active-swap exhaustive controls before another 60-second opening-refutation pilot.'

def next_task(p):
    h=p['per_arm']['H+E']
    if h['wrong_unsat'] and h['null_unsat']:
        return 'Extract contradiction cores from the refuted H+E cases, then validate a compact bank/label filter on fresh framed plants with true-witness retention.'
    return NEXT

def audit():
    clock('stage4_audit_before')
    old=read(D/'PINS.json')
    for h in old['files']+old.get('full_menu_other_clone_pins',[]):assert pin(h['path'])==h,h['path']
    fr=read(D/'FRONTEND_FREEZE.json')
    for h in [fr['protocol']]+fr['files']:assert pin(h['path'])==h,h['path']
    pf=read(D/'PILOT_CODE_FREEZE.json')
    for h in pf['files']+pf['readability_inputs']:assert pin(h['path'])==h,h['path']
    p=read(D/'PILOT.json');meta=read(D/'PILOT_INPUTS.json');seal=read(D/'PILOT_SEAL.json')
    assert len(p['rows'])==len(meta['jobs'])==len(seal['outputs'])==28
    for h in seal['outputs']:assert pin(h['path'])==h
    controls=read(D/'CONTROLS.json')
    for r in controls['supplied_key']+controls['faults']:
        if 'output' in r:assert pin(r['output']['path'])==r['output']
    gf=read(D/'GROUND_MEMBERSHIP_FREEZE.json');assert pin(gf['code']['path'])==gf['code']
    for arm,summary in p['per_arm'].items():
        rows=[r for r in p['rows'] if r['arm']==arm]
        assert summary['true_kept']==sum(r['kind']=='true' and r['status']!='UNSAT' for r in rows)
        assert summary['wrong_unsat']==sum(r['kind']=='wrong' and r['status']=='UNSAT' for r in rows)
        assert summary['null_unsat']==sum(r['kind']=='null' and r['status']=='UNSAT' for r in rows)
        assert summary['median_seconds']==statistics.median(r['launch_seconds'] for r in rows)
    frames=[]
    for r in meta['rows']:
        for kind in ('plant','null'):
            h=r[kind];assert pin(h['path'])==h
            z=read(h['path']);f=check(z['cipher']);assert f['passed'] and f['relations_passed']==18 and f['tree_passed']==36
            frames.append(dict(case=r['case'],kind=kind,**f))
    rejected=[]
    for cohort in range(meta['cohort']):
        texts=[read(G/'answers'/f'pilot_c{cohort}_plant{i}.json')['source']['pt'][0][:6] for i in range(4)]
        nulls=[read(G/'answers'/f'pilot_c{cohort}_null{i}.json')['source']['pt'][0][:6] for i in range(4)]
        reasons=[dict(case=i,identical_donor=texts[i]==texts[(i+2)%4],identical_null=texts[i]==nulls[i]) for i in range(4)]
        assert any(r['identical_donor'] or r['identical_null'] for r in reasons)
        rejected.append(dict(cohort=cohort,reasons=reasons,before_any_solver_call=True))
    write(D/'COHORT_SELECTION.json',dict(accepted=meta['cohort'],rejected=rejected,rule_frozen=True,solver_outcome_selection=False))
    # Independently rebuild the nuisance bound using a simple equality closure
    # written as replacement of class IDs rather than production union-find.
    recount=[]
    for row,job in zip(p['rows'],meta['jobs']):
        h=job['input'];assert pin(h['path'])==h;q=read(h['path'])
        lens=list(map(len,q['cipher']));off=[sum(lens[:i]) for i in range(len(lens))]
        ids=list(range(sum(lens)))
        def join(x,y):
            u,v=ids[x],ids[y]
            for j,w in enumerate(ids):
                if w==v:ids[j]=u
        for i,j,f in q['tree']:
            for t in range(f):join(off[i]+t,off[j]+t)
        for w in q['passages']:
            for t in range(w['length']):join(off[w['i']]+w['start']+t,off[w['j']]+w['other_start']+t)
        v={}
        for j,x in enumerate(sum(q['crib'],[])):
            if x>=0:
                assert ids[j] not in v or v[ids[j]]==x
                v[ids[j]]=x
        seen=set();fixed=set()
        for b,c in enumerate(q['cipher']):
            for t,face in enumerate(c[:4]):
                seen.add(face)
                if all(ids[off[b]+j] in v for j in range(t+1)):fixed.add(face)
        n,a=q['N'],q['A'];k=len(fixed);m=len(seen-fixed)
        banks=n*math.comb(n-a-1,a-1);base=banks*math.factorial(n)
        upper=banks*min(math.factorial(n-k),a**m*math.factorial(n-k-m))
        if row['status']!='UNSAT':
            assert str(upper)==row['nuisance_upper_count'] and str(base)==row['unconstrained_count']
            assert abs((math.log2(base)-math.log2(upper))-row['shrink_bits'])<1e-10
        recount.append(dict(id=row['id'],known_faces=k,unknown_faces=m,bound_matched=True))
    # Rebuild the final label without importing the production verdict.
    rr=p['rows'];o=[r for r in rr if r['arm']=='O6+E']
    if any(r['kind']=='true' and r['status']=='UNSAT' for r in rr):label='FAILED_CONTROL'
    elif sum(r['kind']=='wrong' and r['status']=='UNSAT' for r in o)>=3 and sum(r['kind']=='null' and r['status']=='UNSAT' for r in o)>=3:label='FRONTEND_REFUTES'
    elif any(sum(r['kind']=='true' and (r['shrink_bits'] or 0)>=30 for r in rr if r['arm']==a)>=3 for a in ('O6+E','H+E','E')):label='FRONTEND_PRUNES'
    else:label='FRONTEND_WALL'
    assert label==p['label']
    sourcecheck=[]
    for r in read(D/'CONTROLS.json')['supplied_key']:
        z=read(r['output']['path']);sourcecheck.append(dict(case=r['case'],readability=readability(z['plaintext'])))
    # This diagnostic explicitly does not alter the permitted source law,
    # pilot result, calibrated rule, nulls or recovery-gate status.
    write(D/'AUDIT.json',dict(passed=True,label_rebuilt=label,historical_and_frozen_pins_unchanged=True,
      framing=frames,bounds=recount,output_pins_verified=28,known_key_text_readability=sourcecheck,
      tiny_physical_key_counts=[r['full_key_count'] for r in read(D/'CONTROLS.json')['tiny']],
      source_quality_scope='Copied-field synthetic prose; v3 is report-only. Finnish is evaluated by the pinnedA27 English rule without recalibration.'))
    clock('stage4_audit_complete',label=label,framing=8,bounds=28,known_control_v3_accepted=sum(x['readability']['accepted'] for x in sourcecheck))

def forecast():
    clock('stage4_forecast_before')
    p=read(D/'PILOT.json');o=[r for r in p['rows'] if r['arm']=='O6+E'];w=[r for r in o if r['kind']=='wrong'];nu=[r for r in o if r['kind']=='null']
    ref=sum(r['status']=='UNSAT' for r in w);nr=sum(r['status']=='UNSAT' for r in nu)
    t=sum(r['launch_seconds'] for r in w)/4
    f=dict(label=p['label'],alphabet=27,guesses=4096,wrong_guesses_assuming_true_in_menu=4095,workers=2,
      ceiling_seconds_per_guess=60,capped_pass_hours=4096*60/7200,measured_wrong_mean_seconds=t,
      measured_wrong_median_seconds=statistics.median(r['launch_seconds'] for r in w),
      plugin_pass_hours=4096*t/7200,wrong_refuted=ref,wrong_n=4,null_refuted=nr,null_n=4,
      wrong_refutation_rate=ref/4,null_refutation_rate=nr/4,
      plugin_surviving_or_unresolved_wrong_guesses=4095*(1-ref/4),
      plugin_surviving_wrong_if_all_entries_wrong=4096*(1-ref/4),
      finite_exhaustive_refutation_forecast_supported=False,
      forecast_limit='A capped pass is not exhaustive refutation. Four planted wrong cribs are not a representative4096-menu sample; survivors include UNKNOWN, not only SAT.',
      gate_written=p['label']=='FRONTEND_REFUTES',eye_run=False,request_written=False)
    hh=[r for r in p['rows'] if r['arm']=='H+E']
    htimes=[r['launch_seconds'] for r in hh if r['status']=='UNSAT']
    f['H_header_diagnostic']=dict(wrong_unsat=sum(r['kind']=='wrong' and r['status']=='UNSAT' for r in hh),
      null_unsat=sum(r['kind']=='null' and r['status']=='UNSAT' for r in hh),
      median_proven_refutation_seconds=statistics.median(htimes) if htimes else None,
      per_language={lang:{kind:sum(r['language']==lang and r['kind']==kind and r['status']=='UNSAT' for r in hh)
        for kind in ('wrong','null')} for lang in ('en','fi')},
      separate_from_O6_menu=True)
    write(D/'FORECAST.json',f)
    if f['gate_written']:
        (D/'GATE924.md').write_text('''# Frozen I_ARC crib gate924

Synthetic only; no REQUEST or actual Eye run. Retain FRONTEND.md, its exact code/model/framing/source/readability pins and60s ceiling. Four new framed plants EN/FI/EN/FI at seeds925030000+i, paired independent different-prose nulls at925730000+i, all18 ciphertext relations and36 opening-tree comparisons checked first. No key component is supplied to the front end. Each plant has a fixed64-entry OPEN_SHARED_6 menu: its true opening inserted at index SHA256(case,925)%64 among63 distinct wrong same-language openings drawn before solving from the frozen source books, seeds925040000+i. Nulls use the identical paired menu. No tuning after generation.

Seal every full output for all plants and nulls before answer grading. Every wrong/null menu entry must be UNSAT, with no UNKNOWN. For each surviving true entry require a verified complete nuisance witness; complete actions through916 KP_LABELS using only that recovered labels/bank/origin, within the same frozen per-entry allowance. If a surviving entry has no certified nuisance witness, or completion caps, the gate fails; an unresolved assignment is never supplied as a true key. Independently verify legal key and exact re-encryption of all nine bodies. At least3/4 plants require>=98% correct text and every residual difference certified within the legal ciphertext-equivalence class; unique-text models require exact recovery. Matched nulls must have no readable accepted text under pinned917A27. A failed or UNKNOWN entry cannot authorize an Eye run. Book/source and finite-source limitations remain explicit. The next task builds/checkpoints this gate as a separate long job under new owner direction.
''')
    else:assert not (D/'GATE924.md').exists()
    clock('stage4_forecast_complete',hours=f['capped_pass_hours'],surviving_wrong=f['plugin_surviving_or_unresolved_wrong_guesses'],gate=f['gate_written'])
    return f

def report():
    p=read(D/'PILOT.json');f=read(D/'FORECAST.json');c=read(D/'CONTROLS.json');a=read(D/'AUDIT.json');fr=read(D/'FRONTEND_FREEZE.json')
    statuses=collections.Counter(r['status'] for r in p['rows']);h=p['per_arm']['H+E'];nxt=next_task(p)
    unknown_readable=not p['no_unknown_readable_plaintext']
    first='Readable unknown-key synthetic text appeared.' if unknown_readable else 'No unknown readable plaintext appeared.'
    lines=['# I_ARC label/reader front end — step924, lane3','',
      f"**{p['label']}.** {first} The selected exact JOINT SMT front end returns {statuses['SAT']} SAT, {statuses['UNSAT']} UNSAT and {statuses['UNKNOWN']} UNKNOWN in 28 fresh pilot calls. Complete supplied-key/witness controls reproduce their planted synthetic text; they earn no unknown-key recovery credit.",
      '', 'The task served step 921’s 4,096-entry OPEN_SHARED_6 opening-crib menu under I_ARC. All solver inputs were synthetic; no raw Eye ciphertext or messages.json was read, hashed or fitted. No REQUEST file or small_key_gate long-job directory was accessed. The recovery gate and all historical sources remain unchanged.',
      '', 'The exact pinned 867/916 repaired-source R0 replay returns1,027/1,027 characters and the supplied actions, with independent re-encryption. Two historical repaired controls and all8 fresh plant/null packets pass 18/18 ciphertext passage relations and 36/36 exact opening-tree comparisons before solving. Source construction includes the preceding three letters, avoiding 920’s invalid framing.',
      '', 'FRONTEND.md and its SHA256 freeze precede fresh control/pilot plants. Two throwaways compare a first-four-emission necessary filter (PURE4) with JOINT: every legal action and card path, merged header/passage plaintext classes, direct initial-label constraints, and a safe quotient only for absent face names. All 8 throwaway calls are UNKNOWN; the >=10-bit power alternative passes. JOINT wins the declared complete-model tie-break. Most full-size packets expose every face, so absent-name symmetry breaking supplies little or no practical reduction.',
      '', 'The certified nuisance baseline is 471.935381 bits, counting physical initial decks, reader subset and cyclic origin while existentially projecting actions and text. The bound uses only the first four pre-swap emission constraints: known rolling indices fix face positions relative to each bank; unknown indices permit at most27 positions. It does not prove any bank/origin marginal reduction. PRUNES therefore describes guaranteed label-space restriction, not identified key bits, bank recovery or search feasibility.',
      '', '| Arm | True kept / complete SAT | Wrong UNSAT | Null UNSAT | Median total seconds | True shrink bits |',
      '|---|---:|---:|---:|---:|---:|']
    for arm in ('O6+E','H+E','E'):
        r=p['per_arm'][arm];bits=f"{r['shrink_min']:.6f}" if r['shrink_min']==r['shrink_max'] else f"{r['shrink_min']:.6f}–{r['shrink_max']:.6f}"
        neg=f"{r['wrong_unsat']}/4 | {r['null_unsat']}/4" if arm!='E' else '— | —'
        lines.append(f"| {arm} | {r['true_kept']}/4 / {r['true_sat']}/4 | {neg} | {r['median_seconds']:.3f} | {bits} |")
    htime=f['H_header_diagnostic']['median_proven_refutation_seconds']
    lines += ['', f"Kept means not refuted; it does not mean a complete key was found. H+E independently refutes {h['wrong_unsat']}/4 wrong and {h['null_unsat']}/4 null cases; its proven refutations have median {htime:.3f}s." if htime is not None else '\nKept means not refuted; it does not mean a complete key was found.',
      'This longer-header result is separate from the six-letter menu criterion and does not authorize GATE924. Unique bank/origin recovery is not established in E-only. Per-run nodes, build/search times, physical nuisance upper counts, censoring, class commitments and input/output hashes are in PILOT.json. All 28 outputs were sealed before answer grading.',
      '', f"A27 menu forecast: one4096-guess pass at60s on two workers costs {f['capped_pass_hours']:.3f}h ({f['plugin_pass_hours']:.3f}h using the four wrong-case mean times). The pilot refutes {f['wrong_refuted']}/4 wrong guesses; the conditional plug-in forecast leaves {f['plugin_surviving_or_unresolved_wrong_guesses']:.0f} of4095 wrong guesses surviving or unresolved. This supplies no finite exhaustive-refutation forecast. GATE924.md was {'written' if f['gate_written'] else 'not written'}; no Eye long job or recovery-gate credit follows.",
      '', 'Controls: twelve complete N6–N8/A2–A3 catalogues agree in both independent counters and the front end, including physical unused-name and action multiplicities. The observations are length 4, so these catalogue counts concern the pre-action regime; they do not establish long active-swap search completeness. Four full-size controls verify the true labels, reader bank, origin, actions and every internal path against all unchanged model assertions. Wrong letter and shifted crib evaluate UNSAT and reach FAILED_CONTROL through the real final-label function; a dropped equality class fails the real input commitment check.',
      '', 'Engineering qualification: a supplied-key/latent-text query and a supplied-key/full-text query both time out, not UNSAT. Two overstrict harness SAT assertions stop those diagnostics; both UNKNOWN outputs and code commitments are retained. For the required membership claim, a separate verifier supplies the complete internal physical witness and grounds every original assertion; it changes no model clause or pilot constraint. A Python-integer array-index adapter crash in that new verifier occurs before any membership comparison, is fixed, and uses fresh seeds. The final4/4 ground checks pass; no search success is credited to them. MEMBERSHIP_AMENDMENT.json, GROUND_BUILD_REPAIR.json and the freeze receipts preserve this history.',
      '', f"The copied-field source is916’s repaired segmented public prose on books2701/98 EN and 13580/13593 FI, disjoint from916/919/920/921. The pinned917 A27 final predicate accepts {sum(x['readability']['accepted'] for x in a['known_key_text_readability'])}/4 supplied-witness control texts. This report-only source-quality check changes no source selection or pilot grading; Finnish is not recalibrated. There are {statuses['SAT']} complete unknown-key pilot candidates to score.",
      '', f"Start UTC 2026-11-02T17:30:57Z. Numerical accounting through report: {used():.3f}s ({used()/60:.3f} machine minutes), including build, startup, capped calls, failed diagnostics and controls; pilot {p['numerical_seconds']:.3f}s. CLOCK.jsonl records each stage and case. One serial numerical worker, library thread limits 1, at most its idle controller; no helper pool or other-process intervention. All task bulk/temp/cache writes stay under this clone’s ignored generated storage. The early explicit syntax compile's task-owned script caches were removed; subsequent runs disable bytecode writes.",
      '', 'AUDIT.json independently rebuilds the nuisance bound, final label and geometry; all historical and solver/protocol pins and 28 sealed outputs are unchanged. Bulk has a committed SHA256/size manifest and exact commands in REPRODUCE.md. Shared ledgers, AGENTS.md, README.md, maps and other pending files remain untouched. No external posting/contact, game/save/login, settings/power/event-log access, global install, other-clone write or unrelated-process action occurs.',
      '', 'NEXT: '+nxt, '']
    text='\n'.join(lines)
    # Plain word spacing in rendered prose; preserve numeric precision in JSON.
    for old,new in [('step924','step 924'),('lane3','lane 3'),('all28','all 28'),('all8','all 8'),('all18','all 18'),('all36','all 36'),('under I_ARC','under I_ARC'),('costs34','costs 34'),('of4095','of 4095'),('on two','on two'),('one4096','one 4096'),('at60s','at 60s'),('books2701','books 2701'),('from916','from 916'),('by916','by 916'),('is916','is 916'),('pinned917','pinned 917'),('repaired-source R0 replay returns1','repaired-source R0 replay returns 1'),('baseline is471','baseline is 471'),('at most27','at most 27'),('the final4','the final 4'),('final4','final 4'),('final label and28','final label and 28'),('pilot{','pilot {')]:text=text.replace(old,new)
    (ROOT/'notes/ARC_FRONTEND_20261102.md').write_text(text)
    pending=ROOT/'notes/pending/step924_IDEAS_ROWS.md'
    pending.write_text(f"Step 924 built an exact joint I_ARC label/reader/action front end and verified repaired framing on all synthetic packets; the 28 calls return {statuses['SAT']} SAT, {statuses['UNSAT']} UNSAT and {statuses['UNKNOWN']} UNKNOWN. The six-letter arm refutes no wrong or null crib, while the longer header refutes {h['wrong_unsat']}/4 wrong and {h['null_unsat']}/4 null cases; the result is {p['label']} and no gate or Eye job is authorized.\n\n| Tier | Idea / scope | Result | Evidence |\n|---|---|---|---|\n| 1 | I_ARC OPEN_SHARED_6 label/reader front end; joint exact SMT, 18 passage classes, unknown actions/labels/bank/origin | {p['label']}; O6 true kept 4/4, wrong/null UNSAT 0/4 each; H wrong UNSAT {h['wrong_unsat']}/4, null {h['null_unsat']}/4; true-header nuisance shrink >=30 bits. E-only no proven unique bank/origin; no readable unknown text, gate or Eye fit. | notes/ARC_FRONTEND_20261102.md; results/arc_frontend_20261102/PILOT.json, CONTROLS.json, FORECAST.json, AUDIT.json |\n\nNEXT: {nxt}\n")
    # No shared ledger, map or AGENTS write occurs here.
    clock('report_complete',label=p['label'],numerical_seconds=used())

def manifest():
    listing=G/'MANIFEST.jsonl';h=hashlib.sha256();total=count=0
    with listing.open('w') as f:
        for p in sorted(G.rglob('*')):
            if not p.is_file() or p==listing:continue
            z=pin(p);z['path']=str(p.relative_to(G));line=canon(z)+'\n';f.write(line);h.update(line.encode());count+=1;total+=z['bytes']
    write(D/'GENERATED_MANIFEST.json',dict(files=count,bytes=total,ordered_manifest_sha256=h.hexdigest(),ignored_listing=str(listing.relative_to(ROOT)),bulk_ignored=True))

if __name__=='__main__':
    timed('postseal_recount',audit);forecast();report();manifest()
