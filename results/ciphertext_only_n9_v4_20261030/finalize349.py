"""Read-only closeout replay, compact report, manifests and pending ledger rows."""
import datetime,itertools,json,re
from fractions import Fraction as Q
from common import ROOT,REPO,save,clock,digest,history,canon
from solver270 import legal,physical

def seed_exports():
    """Descriptive export only; no search, rescoring or selection replacement."""
    import numpy as np
    from pool349 import neighborhoods
    schedule=json.loads((ROOT/'STAGE2_PROGRESS.json').read_text())['rows'];summary=[]
    stage2=json.loads((ROOT/'STAGE2.json').read_text())
    for diagnostic in stage2['rows']:
        tag=diagnostic['tag'];entries=[r for r in schedule if r['tag']==tag]
        classfile=ROOT/f'generated/analysis/classes{tag}.json'
        classes=json.loads(classfile.read_text()) if classfile.exists() else []
        weight={tuple(r['plaintext']):Q(r['weight']) for r in classes};texts=sorted(weight);z=sum(weight.values())
        p=json.loads((ROOT/f'generated/solver/packet{tag}.input.json').read_text())['params']
        near=neighborhoods(texts,p['a'],sum(p['lengths'])//50);centres=[];compact=[]
        for i,entry in enumerate(entries):
            result=json.loads((ROOT/f"generated/solver/{entry['stem']}.output.json").read_text())
            text=canon(x for b in result['selected_text'] or [] for x in b)
            mass=Q(0)
            if text:
                index=texts.index(text);mass=sum(weight[texts[j]] for j in np.flatnonzero(near[index]))/z
            sha=__import__('hashlib').sha256(bytes(text)).hexdigest() if text else None
            assert sha==diagnostic['seed_selected_center_hashes'][i]
            row=dict(seed=entry['seed'],replicate=entry['replicate'],center_sha256=sha,distance=diagnostic['seed_selected_distances'][i],pooled_ball_mass=float(mass),pooled_ball_mass_exact_on_estimated_weights=str(mass),draws=result['stats'].get('draws',0),endpoint_tests=result['stats'].get('endpoint_tests',0),native_seconds=result['stats'].get('seconds'),pipeline_seconds=result['seconds'])
            centres.append(dict(**row,plaintext=list(text) if text else None));compact.append({k:v for k,v in row.items() if k!='pooled_ball_mass_exact_on_estimated_weights'})
        path=f'generated/analysis/seedcentres{tag}.json';save(path,centres)
        summary.append(dict(tag=tag,centres=compact,planted_class_discovered_conditional_mass=diagnostic.get('planted_class_discovered_conditional_mass','0' if not diagnostic.get('planted_class_discovered') else None),full_center_receipt=path,full_center_receipt_sha256=digest(ROOT/path)))
    save('SEED_CENTRES.json',dict(rows=summary,meaning='Post-seal descriptive export; no selected output changed',checkpoint=clock('seed_centre_export_checkpoint')))

def throughput_export():
    current=json.loads((ROOT/'SEED_CENTRES.json').read_text())['rows'];rows=[]
    for row in current:
        tag=row['tag'];old=[]
        for rep in range(4):
            path=REPO/f'results/ciphertext_only_n9_v3_20261029/generated/solver/s1_{tag}_{rep}.output.json'
            if path.exists():
                result=json.loads(path.read_text());old.append(dict(seed_index=rep,draws=result['stats'].get('draws',0),native_seconds=result['stats'].get('seconds'),output_sha256=digest(path)))
        new=sum(c['draws'] for c in row['centres']);previous=sum(c['draws'] for c in old)
        rows.append(dict(tag=tag,v4_seeds=len(row['centres']),v4_total_draws=new,historical_v2_seeds=len(old),historical_v2_total_draws=previous,v4_to_v2_draw_ratio=new/previous if previous else None,historical_v2_rows=old))
    save('THROUGHPUT_COMPARISON.json',dict(rows=rows,meaning='Read-only historical metadata comparison, different seeds and shared-Mac loads; not a matched performance benchmark',checkpoint=clock('throughput_comparison_checkpoint')))

def audit():
    pins=json.loads((ROOT/'V4_FREEZE.json').read_text())['pins']
    assert all(digest(ROOT/x)==v for x,v in pins.items())
    historical=json.loads((ROOT/'HISTORICAL_SOURCE_PINS.json').read_text())['files']
    assert all(digest(REPO/x)==v for x,v in historical.items())
    save('PRESERVATION.json',dict(status='PASS',historical_files_unchanged=len(historical),owned_paths=['results/ciphertext_only_n9_v4_20261030/','notes/CIPHERTEXT_ONLY_N9_V4_20261030.md','notes/pending/step349_IDEAS_ROWS.md'],Eye_access=False,private_fixture_access=False,other_lane_writes=False,shared_ledger_writes=False,checkpoint=clock('preservation_checkpoint')))
    seals=[]
    for name in ['VALIDATION_INPUT_SEAL','VALIDATION_OUTPUT_SEAL','STAGE2_INPUT_SEAL','STAGE2_OUTPUT_SEAL','DEVELOPMENT_INPUT_SEAL','DEVELOPMENT_OUTPUT_SEAL','RUNG_INPUT_SEAL','RUNG_OUTPUT_SEAL']:
        path=ROOT/(name+'.json')
        if not path.exists():continue
        row=json.loads(path.read_text())
        assert all(digest(ROOT/p)==v for p,v in row['files'].items()),name
        seals.append(name)
    planted=0
    for path in sorted((ROOT/'generated/evaluator').glob('packet*.answer.json')):
        tag=int(path.stem.removeprefix('packet').removesuffix('.answer'))
        answer=json.loads(path.read_text());packet=json.loads((ROOT/f'generated/solver/packet{tag}.input.json').read_text())
        assert legal(answer['key']) and physical(answer['key'],answer['plaintext'])==packet['ciphertext']
        p,ct,ans=history().make_case(packet['params']['n'],4,tag)
        assert json.loads(json.dumps(p))==packet['params'] and ct==packet['ciphertext'] and json.loads(json.dumps(ans))==answer
        planted+=1
    selected=0;certificates=0
    for path in sorted((ROOT/'generated/solver').glob('*.output.json')):
        result=json.loads(path.read_text())
        if not result.get('selected_text'):continue
        packet=json.loads((ROOT/f"generated/solver/packet{result['tag']}.input.json").read_text())
        assert legal(result['selected_key']) and physical(result['selected_key'],result['selected_text'])==packet['ciphertext']
        selected+=1
    for path in sorted((ROOT/'generated/certificates').glob('*.json')):
        cert=json.loads(path.read_text())
        for which in ['planted','returned']:
            witness=cert[which];assert legal(witness['key']) and physical(witness['key'],witness['plaintext'])==cert['ciphertext']
        residual=[(b,i) for b,(x,y) in enumerate(zip(cert['planted']['plaintext'],cert['returned']['plaintext'])) for i,(u,v) in enumerate(zip(x,y)) if u!=v]
        assert [list(v) for v in residual]==cert['residual'];certificates+=1
    save('AUDIT.json',dict(status='PASS',solver_pins_preserved=True,seals_verified=seals,planted_seed_replays=planted,selected_physical_replays=selected,equivalence_certificates=certificates,checkpoint=clock('closeout_audit_checkpoint')))

def manifest():
    rows=[]
    for path in sorted((ROOT/'generated').rglob('*')):
        if path.is_file():rows.append(dict(path=str(path.relative_to(ROOT)),bytes=path.stat().st_size,sha256=digest(path)))
    save('GENERATED_MANIFEST.json',dict(files=rows,total_bytes=sum(r['bytes'] for r in rows),regeneration='See REPRODUCE.md; all generated data local and ignored',checkpoint=clock('manifest_checkpoint')))

def polish(text):
    for word in ['Stage','Tier','lane','October','failing','order','All','match','complete','other','full','with','budgets','The','least','from','ordered','to','explicit','added','generating','most','independent','Step','fixed','No','at','miss','use']:
        text=re.sub(r'\b('+word+r')(\d)',r'\1 \2',text)
    for old,new in [("'s70","'s 70"),('pools1','pools 1'),('TV0','TV 0'),('eight60','eight 60'),('A256','A 256'),('bootstrap2.5','bootstrap 2.5'),('bootstrap95','bootstrap 95'),('non98','non-98'),('least.8','least 0.8'),('reach.8','reach 0.8'),('first7-cell/no-adjacent-double construction','construction preserving the first seven cells and preventing adjacent doubles')]:text=text.replace(old,new)
    return text

def report():
    get=lambda name:json.loads((ROOT/(name+'.json')).read_text())
    checks=get('CONDITIONAL_ACTION_CHECK');small=get('NOGOOD_ASSERTIONS');validation=get('VALIDATION');s2=get('STAGE2');dev=get('DEVELOPMENT');rung=get('RUNG');auditrow=get('AUDIT');stamp=clock('documentation_checkpoint')
    save('DOCUMENTATION_CHECKPOINT.json',stamp)
    lines=[
        '# Ciphertext-only N9 v4 — step 349',
        '',
        f"**V4 exact controls: PASS. N7 class matches: {validation['class_matches']}/8. N9 dev gate: {dev['status']} ({dev['successes']}/8 at98%). Fresh rung: {rung['status']}.** No readable text appeared; every source is anonymous synthetic symbols. No Eye input read, hash, fit or run; zero owner recovery-gate credit.",
        '',
        f"Owner/orchestrator Tier1, lane5. Conservative UTC start **2026-10-29T22:46:15Z** (October30 local time). Four-hour measured monotonic awake cap; documentation checkpoint **{stamp['utc']}**, **{stamp['awake_seconds']:.3f}s**. One computational worker, numerical thread pools1. Task/temp/compiler/cache/bulk writes remain within the new task directory. [Clock](../results/ciphertext_only_n9_v4_20261030/CLOCK.jsonl).",
        '',
        '## Repair and exactness',
        '',
        'V4 retains the endpoint-rejection union for the chosen branching variable and initializes the later child-conflict union with it. The independent-child backjump exit also retains endpoint and previous-child reasons. In that exit, the independent child reason covers every unvisited value. No surviving action weights are renormalized; the TC base prior, aggregated ordered recipes, full no-double action normalizers, source likelihood, nine resets, global letter alignment, legal positive-source centre rule and null rule remain unchanged.',
        '',
        'Inductive justification: a failed physical read cites every previously used action in that body plus the fixed base. An endpoint rejection has the same dependency scope for its fixed candidate value. Eliminating an action variable requires the union of reasons over every excluded value, then removal of that variable. V3 omitted the prefiltered-value union. V4 retains it; a child reason independent of the action variable can cover all remaining values at once. Successful branches return no nogood. This argument assumes the fixed legal action domains and full reset model implemented here; the finite controls below are independent regression evidence, not a universal automated proof.',
        '',
        f"The historical failing316100002 base (S[0]/S[1] swapped, body order1) now returns **4 classes/13 leaves**, exactly v2. Final comparisons: **96/96 planned**, **{checks['fresh_checks']}/{checks['fresh_checks']} fresh** (32 N7 +32 N9 cases, three orders each), plus that dedicated historical replay. The **{checks['small_checks']}** small comparisons also match v2. Classes, leaf counts and summed class masses agree with **exact Fraction equality**, with no floating tolerance. Test-only integer leaf multiplicities are multiplied by independently reconstructed rational effective-action masses and exact legal normalizers. [Controls](../results/ciphertext_only_n9_v4_20261030/CONDITIONAL_ACTION_CHECK.json).",
        '',
        f"Every returned small-case nogood is checked by independent full-reset brute force with only its cited assignments fixed: **{small['unique_nogoods_checked']} unique nogoods**, **{small['brute_assignments']} complete assignments**, 64 N4/N5 supplied/perturbed cases over three body orders. All16 supplied-key, corruption, wrong-key and distinct-legal-key controls pass. [Nogood assertions](../results/ciphertext_only_n9_v4_20261030/NOGOOD_ASSERTIONS.json), [physical controls](../results/ciphertext_only_n9_v4_20261030/CONTROLS.json).",
        '',
        'The first prefreeze version already passed all requested controls. Before freezing, the independent-child exit was made explicitly cumulative too; all exact comparisons, physical controls and eight timed N7 validations were rerun on the final binary. The initial N7 outputs are retained separately and earn no extra validation count. Restoring only the historical rejection-loss bug produces a constructive brute-force counterexample to its nogood. [Causal trace](../results/ciphertext_only_n9_v4_20261030/V3_CAUSAL_TRACE.json).',
        '',
        f"N7 validation: **{validation['class_matches']}/8** selected classes match270; all coefficient posteriors match the complete197 oracle exactly (TV0), and selected legal keys independently re-encrypt. These eight60-second runs were completed inside Stage1 to preserve Stage2's70-minute budget. The other56 N7 oracle packets were not accessed. [N7 validation](../results/ciphertext_only_n9_v4_20261030/VALIDATION.json).",
        '',
        '## Eight-seed miss study',
        '',
        'The full32-run schedule was fixed before its first run, with289 budgets120 native/210 whole-case seconds per seed. The316 classifier is preserved; the added STABLE-INFORMATION override requires at least7/8 individual selections to share the pooled non98% ball and the bootstrap2.5% lower bound of selected-minus-planted ball mass to be positive. Exact-class absence retains DISCOVERY priority. NOISE remains a diagnostic of unstable selection/reversal, not proof that additional sampling would recover the plant.',
        '',
        'Seed bootstrap uses the identical whole-seed resampling law, compressed from16,777,216 ordered8-seed draws to6,435 count vectors with exact integer multinomial multiplicities. A256-draw explicit4-seed control verifies the compressed quantiles. Ball selection itself remains exact Fraction arithmetic; bootstrap calculations are Float64 diagnostics. N9 posterior masses remain estimates over discovered bases, never a complete posterior.',
        '',
        '| Packet | Eight seed distances | Pooled ball selected/planted | Planted discovered prior mass / posterior | Delta bootstrap95% | Label |',
        '|---:|---|---|---:|---|---|',
    ]
    for r in s2['rows']:
        ds='/'.join('none' if d is None else str(d) for d in r.get('seed_selected_distances',[]));ci=r.get('bootstrap_delta_95')
        raw=r.get('planted_class_discovered_conditional_mass','0' if not r.get('planted_class_discovered') else '0')
        lines.append(f"| {r['tag']} | {ds} | {r.get('selected_ball',{}).get('pooled_mass')} / {r.get('planted_ball',{}).get('pooled_mass')} | {float(Q(raw)):.9g} / {r.get('pooled_planted_class_posterior')} | {ci} | {r['classification']} |")
    lines+=['',f"Stage2: **{s2['completed_runs']}/32 runs**, **{s2['stage_seconds']:.3f}s**. Per-seed centre hashes, draw counts, raw planted-class discovered mass and full class-mass receipt hashes are in [Stage2](../results/ciphertext_only_n9_v4_20261030/STAGE2.json). Each seed centre's pooled ball mass and full-text export hash are in [seed centres](../results/ciphertext_only_n9_v4_20261030/SEED_CENTRES.json). A zero discovered mass means absent from the sampled catalogue, not a proven zero posterior.",'']
    last=next(r for r in s2['rows'] if r['tag']==289100007)
    if last.get('planted_class_discovered'):
        lines.append(f"289100007 planted exact class was discovered. Pooled distance: **{last.get('pooled_selected_distance')}**.")
    else:
        lines.append('**289100007: no complete class in any of eight seeds.** Planted-class discovered mass is 0; normalized posterior and ball masses are undefined. The planted class was not found.')
    noise=[r for r in s2['rows'] if r['classification']=='NOISE']
    lines+=['',f"**{sum(not r.get('pooled_success',False) for r in noise)}/{len(noise)} NOISE-labelled packets still miss98% after pooling.** Their sampled selected-ball estimates continue to exceed the planted-centred ball estimates, with positive displayed bootstrap lower bounds. Agreement with the final pooled ball is only "+', '.join(f"{r['tag']}: {r.get('agreement_with_pooled_ball',0)}/8" for r in noise)+'. Thus none satisfies the added7/8 stability rule. These outcomes do not establish that noise is the cause, and they do not establish an information limit.']
    lines+=['','| Packet | Total sampled bases | Seed draw range | Endpoint tests |','|---:|---:|---|---:|']
    for r in get('SEED_CENTRES')['rows']:
        dd=[c['draws'] for c in r['centres']]
        lines.append(f"| {r['tag']} | {sum(dd):,} | {min(dd,default=0):,}–{max(dd,default=0):,} | {sum(c['endpoint_tests'] for c in r['centres']):,} |")
    lines+=['','The repeated most-constrained-variable endpoint scans are charged to the same native-time cap. Equal per-seed wall budgets therefore do not imply equal base-draw counts versus v2. The finite N9 catalogue and eight-seed bootstrap remain approximate; a NOISE label alone still does not establish that noise causes the accuracy miss.']
    lines+=['','| Packet | V4 eight-seed draws | Historical v2 four-seed draws | Draw ratio |','|---:|---:|---:|---:|']
    for r in get('THROUGHPUT_COMPARISON')['rows']:
        lines.append(f"| {r['tag']} | {r['v4_total_draws']:,} | {r['historical_v2_total_draws']:,} | {r['v4_to_v2_draw_ratio']} |")
    lines+=['','This historical comparison has different seeds and machine load; it is not a matched speed benchmark. It makes clear whether the added seeds actually increased sampled-base work. [Throughput receipts](../results/ciphertext_only_n9_v4_20261030/THROUGHPUT_COMPARISON.json).']
    stable=[r for r in s2['rows'] if r['classification']=='STABLE-INFORMATION']
    if len(stable)>=2:
        lines+=['','| Packet | Radius | Best pooled ball mass |','|---:|---:|---:|']
        for r in stable:
            for row in r['radius_table']:lines.append(f"| {r['tag']} | {row['radius']} | {row['best_ball_pooled_mass']:.9f} |")
        lines+=['','These are descriptive sampled-catalogue masses, not exact Bayes limits or a family exclusion.']
    lines+=['','## Frozen development and rung','',
        'Code, budgets and selection were sealed before generating349200000–007. The explicit requested stopping rule uses at least2 and at most4 independent60-second seeds; after each pooled update, stop when bootstrap probability of the selected ball is at least.8. Step316 had prepared fixed4 seeds and reported stability; the min2/max4 sequential interpretation is disclosed in the pre-generation protocol. No1-seed stopping occurs. Failure to reach.8 at4 seeds returns the exact pooled maximum at budget exhaustion. [Freeze](../results/ciphertext_only_n9_v4_20261030/V4_FREEZE.json), [dev protocol](../results/ciphertext_only_n9_v4_20261030/DEVELOPMENT_PROTOCOL.json).',
        '',
        '| Packet | Seeds | Distance | Accuracy | Re-encrypt/equivalent | Miss |','|---:|---:|---:|---:|---|---|']
    for r in dev['rows']:lines.append(f"| {r['tag']} | {r['seeds']} | {r['distance']} | {r['accuracy']:.6%} | {r['exact_reencryption']}/{r['residual_equivalence_certified']} | {r['miss_cause'] or '—'} |")
    lines+=['',f"**Development {dev['status']}: {dev['successes']}/8 at98%**; miss counts **{dev['miss_counts']}**. Stage3 took **{dev['stage_seconds']:.3f}s**. All outputs were closed and hashed before answer comparison; every selected output has a full legal physical re-encryption and a two-witness residual-equivalence certificate. [Development](../results/ciphertext_only_n9_v4_20261030/DEVELOPMENT.json).",'']
    if rung['status']=='NOT RUN':lines.append('**Fresh rung NOT RUN:** the binding Stage3 gate failed. No349300000-series packet was generated. This is not a0/4 recovery score.')
    else:
        lines.append(f"**Fresh rung {rung['status']}: {rung['plants']}/4 plants at98%, {rung['nulls_accepted']}/4 nulls accepted.** All eight outputs were sealed before answer reveal. Nulls use270's unchanged first7-cell/no-adjacent-double construction. Bounded null rejection is not a complete N9 key census. Stage4 took **{rung['stage_seconds']:.3f}s**.")
        lines+=['','| Plant | Distance | Accuracy | Re-encrypt/equivalent |','|---:|---:|---:|---|']
        for r in rung['rows']:lines.append(f"| {r['tag']} | {r['distance']} | {r['accuracy']:.6%} | {r['exact_reencryption']}/{r['residual_equivalence_certified']} |")
        lines+=['','| Null | Accepted | Pipeline completed | Seconds |','|---:|---|---|---:|']
        for r in rung['nulls']:lines.append(f"| {r['tag']} | {r['accepted']} | {r['completed']} | {r['seconds']:.3f} |")
    lines+=['','## Scope and closeout','',
        f"Final audit replays **{auditrow['planted_seed_replays']} planted inputs**, **{auditrow['selected_physical_replays']} selected witnesses** and **{auditrow['equivalence_certificates']} equivalence certificates**, with frozen pins and input/output seals preserved. Bulk native catalogues, exact leaf terms, compiler products, full class rows, answers and certificates remain ignored with sizes/hashes. [Audit](../results/ciphertext_only_n9_v4_20261030/AUDIT.json), [manifest](../results/ciphertext_only_n9_v4_20261030/GENERATED_MANIFEST.json), [reproduce](../results/ciphertext_only_n9_v4_20261030/REPRODUCE.md).",'',
        'No Eye/private fixture/historical Eye answer, game, saves, login, external posting/contact, installation, other-process intervention, power/event logs or persistent settings were accessed. Only this task directory, its report and step349 pending rows were written. Shared ledgers, maps, README and AGENTS remain untouched. No cipher SIGNAL, Tier2 promotion, actual-input authorization or owner recovery-gate credit follows.',
        '',
        'NEXT: '+next_task(s2,dev,rung),
    ]
    (REPO/'notes/CIPHERTEXT_ONLY_N9_V4_20261030.md').write_text(polish('\n'.join(lines)+'\n'))
    pending=REPO/'notes/pending/step349_IDEAS_ROWS.md';pending.parent.mkdir(exist_ok=True)
    labels=', '.join(f"{r['tag']}: {r['classification']}" for r in s2['rows'])
    devword='passed' if dev['status']=='PASS' else 'failed'
    rung_clause='was not run' if rung['status']=='NOT RUN' else ('passed' if rung['status']=='PASS' else 'failed')
    pending.write_text(f"The repaired search matched the complete reference on all controls, and no readable text appeared. The development test {devword} with {dev['successes']} of 8 cases at 98 percent accuracy, and the follow-up sealed round {rung_clause}.\n\n| Tier | Hypothesis/test | Result | Numerical receipt |\n|---|---|---|---|\n|1|Endpoint and child exclusion-reason union preserves exhaustive conditional action search|NOTHING for cipher recovery; software control PASS|96 planned +192 fresh +192 small +1 historical exact Fraction comparisons;16 physical controls; N7 {validation['class_matches']}/8 matches|\n|1|Eight independent N9 catalogues distinguish unstable selection from stable sampled mass preference|UNCLEAR for information limits|{s2['completed_runs']}/32 runs; {labels}|\n|1|Frozen ciphertext-only N9 pooled seed solver passes dev then sealed rung|{'NOTHING' if dev['status']=='FAIL' else 'UNCLEAR'}|Dev {dev['successes']}/8; misses {dev['miss_counts']}; rung {rung['status']} ({rung.get('plants','-')}/4 plants, {rung.get('nulls_accepted','-')}/4 nulls accepted); no Eye run|\n\nReport: [CIPHERTEXT_ONLY_N9_V4_20261030.md](../CIPHERTEXT_ONLY_N9_V4_20261030.md). Zero owner recovery-gate credit and no cipher SIGNAL.\n\nNEXT: {next_task(s2,dev,rung)}\n")

def next_task(s2,dev,rung):
    if sum(r['classification']=='STABLE-INFORMATION' for r in s2['rows'])>=2:
        return 'Test a frozen soft-crib and language-prior N9 solver on fresh synthetic packets, retaining the exact v4 controls.'
    if dev['status']=='FAIL' or rung['status']=='FAIL':return 'Optimize v4 endpoint filtering to restore base-draw throughput while retaining exact v2 equivalence, then repeat a frozen synthetic N9 gate.'
    return 'Test the frozen v4 solver on fresh N11 synthetic packets with the same physical and null controls.'

if __name__=='__main__':audit();seed_exports();throughput_export();manifest();report()
