from study406 import *
from report406 import render,bundle
import csv
def fingerprint_table(z):
    lines=['### Pilot fingerprint details','', '|Arm|Lag-bin medians (1–4/5–8/9–16/17–32/33–64)|b / bc medians|Four155 marginal medians|Reference coverage b + marginals|','|---|---|---|---|---|']
    for a,c in z['cells'].items():
        fmt=lambda x:'undefined' if x is None else f'{x:.6g}'
        lines.append('|'+a+'|'+'/'.join(fmt(x) for x in c['lag_profile_medians'])+'|'+fmt(c['b']['median'])+' / '+fmt(c['bc']['median'])+'|'+' / '.join(fmt(c[k]['median']) for k in MARGINALS)+'|'+'/'.join('yes' if c[k]['contains_reference'] else 'no' for k in ['b',*MARGINALS])+'|')
    lines+=['','Marginal order: F_early, F_late, log-rate slope, R_early/R_flat. Medians of bins need not add to the median S2 or E8 ratio. PILOT.json gives every nearest-rank central95 interval and pooled lag counts; PILOT_CASES.csv gives every group, including each matched null.','']
    return '\n'.join(lines)
def manifest():
    files=[]
    for p in sorted(GEN.rglob('*')):
        if p.is_file():files.append(pin(p))
    save('GENERATED_MANIFEST.json',dict(files=files,reproduction='See REPRODUCE.md and reproduce406.py; all bulk remains ignored. Initial toy artifacts are retained for the disclosed prepilot adapter correction.'))
def render_final(b):
    # Presentation-only precision corrections; sealed scientific renderer unchanged.
    s=render(b).replace('1,027 total / 867 post-opening characters','1,027 total characters, 867 after openings plus the first fork token (876 after the opening mask alone)')
    return s.replace('about401.4 bits',f"{math.lgamma(84)/math.log(2)-math.log2(6806):.3f} bits")
def main():
    clock('Closeout before binding-stop interpretation and delivery checks');checkpins();checkpins('SAMPLER_SEAL.json');checkpins('EXECUTION_SEAL.json')
    pilot=read('PILOT.json');v=read('VERDICT.json');assert v['verdict']=='FAILED_CONTROL' and not read('POWER.json')['pass_']
    assert not (OUT/'MAIN.json').exists() and not (GEN/'main_packets.jsonl').exists()
    ss=rows(GEN/'pilot_scores.jsonl');assert finalizer(ss,ARMS)==pilot
    val=read('PILOT_VALIDATION.json');assert val['originals']==val['nulls']==56 and val['physical_characters']==56*1027
    assert collections.Counter(s['language'] for s in ss if not s['control'])==dict(en=28,fi=28)
    assert sum(s['doubles']+s['triangle_failures'] for s in ss)==0
    rehearsal_scores=rows(GEN/'rehearsal_scores.jsonl')
    for want in read('REHEARSAL_CLOSED_SEAL.json')['pins']:assert pin(want['path'])==want
    save('REHEARSAL_FINALIZED.json',finalizer(rehearsal_scores,[]))
    save('CLOSEOUT_CORRECTIONS.json',dict(scientific_pins_unchanged=True,receipt='Stage0 reused REHEARSAL.json for its metadata after the complete path already passed. Restore the compact aggregate from the sealed score stream as REHEARSAL_FINALIZED.json; no regrading.',presentation='Clarify867 excludes opening plus first fork,876 excludes opening mask alone; replace approximate unrestricted-deck bit increment by its exact log-factorial value. Frozen reporter stays byte-identical; closeout applies these pure presentation replacements.',original_rehearsal_report=pin(GEN/'rehearsal_report.md')))
    cat=read('CATALOG.json');b=bundle();b['diagnosis']=fingerprint_table(pilot)+'\n'+(
        'The pilot’s strongest fraction shifts coexist with much too many absolute returns. AP10/PC9/IR9/OR10/ER82 have E8 medians0.228596/0.227174/0.201884/0.183773/0.233616 and joint-floor counts7/6/6/7/6 of8, but S2 medians452.5/454.5/473/454.5/436. Thus five candidates meet the advancement screen if power is ignored, while none has median S2 in[55,80]. SA10 has E8=0.356429 and fails advancement despite6/8 joint floors. These are descriptive pilot outcomes, not a STRUCTURED_PARTIAL/ESCAPE grade: K0’s E8 power condition failed. The pilot does not establish which397 spec element natural prose breaks, a universal support/lateness law, or the natural-source probability of the repeated-token witness. No parameter, null, threshold, source or cohort was replaced after this stop.\n\n'
        'Stage0 completed at560.94 charged seconds; final corrected Stage1 toy ended at884.03 seconds; Stage2 ended at1033.45 seconds. Stage3 main and its2,000-resample bootstrap were not run because the binding power gate failed. Stage4 conditional corner ablations and search-feasibility grading have no qualifying arm and were not run. There is no missing external dependency or unimplemented-precheck blocker.\n\n'
        'The initial toy adapter mismatch and its corrected full rerun are preserved in PREPILOT_TOY_AMENDMENT.json. The full-size sampler, selected arms, predictions and gates did not change. All3,900,000 final toy draws and66,113,388 independent tick checks pass; all3,600,000 structured raw toy keys are legal. The smallN scaling collapses some full-size distinctions and is not evidence of natural-source transfer.\n')
    b['diagnosis']+='\nCloseout restores the rehearsal aggregate from its sealed stream under REHEARSAL_FINALIZED.json after the metadata reused its original name; the prepilot path and report had already passed. CLOSEOUT_CORRECTIONS.json records this receipt repair and two prose-only precision clarifications. No scientific input, encoder, counter, threshold or result changed.\n'
    replay=read('REPLAY.json') if (OUT/'REPLAY.json').exists() else None
    if replay:
        assert replay['status']=='PASS'
        b['diagnosis']+='\nDeterministic regeneration reproduces all116 serialized packet and score records byte for byte (four rehearsal records plus112 pilot records), both aggregates, all original physical checks and own-null invariants. This is a replay of the same sealed trials, with no fresh experimental draw or regrading.\n'
    text=render_final(b);path=ROOT/'notes/MARATHON24_STRUCTURED_KEY_LATE_RETURNS_20261030.md';path.write_text(text);assert text==render_final(json.loads(json.dumps(b)))
    pending=['# Step406 Tier1 handoff — Marathon24','',
        'Marathon24 tested12 structured K0 key priors, selected six at26.7–60.7 bits including their restricted affine initial decks, and completed3.9million scaled toy draws plus the balanced56-original/56-null natural-prose pilot. The mandatory K0 E8 power band failed (0.366667 versus[.38,.52]), so the verdict is FAILED_CONTROL and main/bootstraps/conditional ablations were not run; no readable unknown text or Eye fit occurred.','',
        '|Date / tier / idea|Hypothesis and expected observation|Test|Result and numerical line|Scope / receipt|','|---|---|---|---|---|']
    for e in cat['entries']:
        a=e['id'];c=pilot['cells'].get(a)
        measured='NOT RUN: catalogue-only proposal; no new full-size coverage.' if c is None else f"FAILED_CONTROL / descriptive pilot: E8={c['E8']['median']:.9g}; S2={c['S2']['median']}; triangle median={c['triangle_agreements']['median']}, hits{c['floor_hits']['triangle_agreements']}/8; joint{c['joint']}/8."
        test='N7–9/A3,100000 draws/size; '+('4EN4FI plus one own block null/original.' if c else 'not selected for full size.')
        pending.append(f"|2026-10-30 / Tier1 / IM24-{a}|{e['law']} {e['spec']}|{test}|{measured}|{e['novelty']}; EN/FI key bits{e['bits_en']:.3f}/{e['bits_fi']:.3f}; conditional finite priors; no gate credit; [report](../MARATHON24_STRUCTURED_KEY_LATE_RETURNS_20261030.md).|")
    pending+=['','Proposed research-map entry for lane1 (shared data/research-map.json and research-map.html intentionally untouched):','',
        '```json',json.dumps(dict(id='step406-marathon24-structured-k0',title='Marathon24 structured K0 keys: FAILED_CONTROL',tier=1,status='FAILED_CONTROL',date='2026-10-30',report='notes/MARATHON24_STRUCTURED_KEY_LATE_RETURNS_20261030.md',results='results/marathon24_structured_key_late_returns_20261030',parents=['step397-support-lateness-tradeoff','step172-canonical-saved-card-census','step368-six-floor-scorer','step380-triangle-support','step382-six-floor-scorer'],summary='12 finite key priors;6 arms at26.7–60.7 bits;3.9M toy draws;56 originals+56 own nulls;baseline E8 .366667 misses[.38,.52],joint4/8;397 control E8 0/support32/S2 66;main forbidden.',readable=False,gate_credit=False),indent=2),'```','',
        'Map parent labels above are semantic handoff references; lane1 should resolve them to current map node IDs. No shared map build was run.','', 'NEXT: '+v['next'],'']
    (ROOT/'notes/pending/step406_IDEAS_ROWS.md').write_text('\n'.join(pending))
    save('CHECKS.json',dict(status='PASS',sealed_core_sampler_execution_pins=True,serialized_pilot_finalizer_identical=True,physical_originals=56,physical_characters=57512,nulls=56,independent_score_and_triangle_packets=112,all_no_doubles=True,all_triangle_conflicts_zero=True,canonical172_vs282_detector=read_generated_detector(),main_forbidden_and_absent=True,report_deterministic=True,report=pin(path),pending=pin(ROOT/'notes/pending/step406_IDEAS_ROWS.md'),shared_ledger_map_files_untouched=True))
    if replay:
        checks=read('CHECKS.json');checks['full_deterministic_replay']=replay;save('CHECKS.json',checks)
    manifest();clock('Closeout checks complete')
def read_generated_detector():return json.loads((GEN/'pilot_detector.json').read_text())
if __name__=='__main__':main()
