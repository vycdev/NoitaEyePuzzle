"""Closeout documentation from serialized rows only; no packet mutation."""
from report870 import *
def line(g):
 s=g['scalar'];return [g['n'],s['S2']['median'],','.join(str(x['median']) for x in g['raw_bins']),s['E8']['median'],s['Omega']['median'],g['Omega_two_sided']]+[s[f]['median'] for f in ['R','J','M','largest','passages','closures','closures_m']]+[g['events'][e]['k'] for e in EVENTS]
def fmt(x):return f'{x:.6g}' if isinstance(x,float) else str(x)
def table(groups,full=True):
 header=['Cell','n','S2','raw bins1–5','E8','Omega','placement','R','J','M','largest','passages','raw closures','merged closures']+EVENTS
 out=['|'+'|'.join(header)+'|','|'+'|'.join(['---']+['---:']*(len(header)-1))+'|']
 for a,g in groups.items():
  if a.endswith('/all'):out.append('|'+a[:-4]+'|'+'|'.join(map(fmt,line(g)))+'|')
 return '\n'.join(out)
def dose_buckets():
 old=ROOT/'results/k0_lawful_support_parity_20261102/generated/main';groups=defaultdict(list)
 for slot in [0,1]:
  gg={g['trial']:g for g in map(json.loads,(old/f'part{slot}/geometry.jsonl').open())}
  for r in map(json.loads,(old/f'part{slot}/rows.jsonl').open()):
   if r['id'] not in ['K0P_F1L','K0P_FSL']:continue
   g=gg[r['trial']];wf='14–17' if g['WF']<=17 else '18–21' if g['WF']<=21 else '22–26';sp='≤39' if g['canonical_order_circular_span']<=39 else '40–49' if g['canonical_order_circular_span']<=49 else '≥50';cy=len(g['cycle_spans']);cy='1–2' if cy<=2 else '3' if cy==3 else '≥4'
   for factor,v in [('WF',wf),('span',sp),('cycles',cy)]:groups[factor,v,r['id']].append(r)
 rows=[]
 for (factor,value,cell),rr in sorted(groups.items()):rows.append(dict(factor=factor,value=value,cell=cell,n=len(rr),**{e:dict(k=sum(r[e] for r in rr),exact95=interval(sum(r[e] for r in rr),len(rr))) for e in ['CMm5','LATE5']}))
 write(D/'DOSE_BUCKETS.json',dict(posthoc_display_buckets=True,descriptive=True,gates_nothing=True,rows=rows));return rows
def run(stage='main'):
 checkpoint('close_before');power=read(D/'POWER.json');z=build(stage,require_null=stage=='main',powered=power['pass']);rebuilt=build(stage,writeout=False,require_null=stage=='main',powered=power['pass']);assert canonical(z)==canonical(rebuilt)
 if stage=='main':
  selection=read(D/'MAIN_SELECTION.json');expected={a:1024 for a in PRIMARY};expected.update({selection[a]+'_NULL':512 for a in ['selected','best_other']});assert z['counts']==expected,'planned main/null counts'
  for slot in [0,1]:
   assert read(D/f'MAIN_VALIDATION_PART{slot}.json')['passed'] and read(D/f'NULLS_PART{slot}.json')['passed'],'missing independent closeout'
 write(D/'REBUILD.json',dict(passed=True,stage=stage,sha256=digest(z),counts=z['counts'],from_serialized_rows=True));label=z['result']['label'];write(D/'FINAL_LABEL.json',z['result'])
 price=read(D/'FRAME_PRICE.json');law=read(D/'LAW.json');span=[q['span'] for q in law['geometry']];attempts=sum(sum(q['attempts']) for q in law['geometry']);letters=sum(len(q['attempts']) for q in law['geometry']);dose=dose_buckets()
 report=['# K0 short-arc bridge — step870, lane1','',f'No readable unknown Eye text appeared or was sought. The first-match label is **{label}**. This is a synthetic conditional model study; no unknown-key recovery or Eye fit was run. Family weights remain for planner review.','',f"Start **{START}**; four-hour awake cap, UTC elapsed charged as awake. Two numerical slots, each serial with one-thread libraries; key children run while their controller waits. Final stage={stage}; all main event counts below are labelled by that stage.",'',
 '## Conditional frame and law check','',
 'K0Q follows the single S-cycle from literal site0 through its14th F site and conditions only on P lying in those14 F sites. Cycles closing early are rejected; the sampler does not restart on a different cycle. WN is the first13 N sites in canonical cycle order. This root convention was fixed before bridge outcomes. The integer-count sampler, exact normalizer and proof are in [THEORY.md](../results/k0_arc_bridge_20261102/THEORY.md).',
 f"English A27: condition probability={price['by_alphabet']['27']['probability']:.12g}, price={price['by_alphabet']['27']['bits']:.9f} bits. Finnish A30: probability={price['by_alphabet']['30']['probability']:.12g}, price={price['by_alphabet']['30']['bits']:.9f} bits. Prices are exact for the stated uniform-shuffle prior, not the finite deterministic PRNG seed image and not recovered key bits. Language balance is imposed separately after within-language conditioning.",
 f"All{law['built']}/128 full-size keys built; cap hits={law['cap_hits']}; proposal acceptance={letters/attempts:.8f}. Separate decoder: {law['characters']} characters, exact round trips, zero adjacent doubles and zero guard firings. WF14/WN13; physical prefix span min/median/max={min(span)}/{float(np.median(span)):g}/{max(span)} edges. No missing or capped key is converted to zero.",
 'The sampler agrees with exhaustive permutation counts at N5 and N7. Scaled direct rejection checks at N23 and N41 compare acceptance and five frame marginals against independent constructive draws; SAMPLER_VALIDATION.json preserves all rates and p values. Rejection at N41 is time-bounded; its beta interval is a descriptive fixed-sample approximation after that bounded run, not a claim of exact sequential coverage.','',
 '## Dose from historical866 rows','',
 'Descriptive only; no dose result gates or selects this study. DOSE.json reports every realized WF cardinality, canonical circular span and physical cycle count with Clopper-Pearson95% intervals. The following display buckets are post hoc, chosen only to compress that full table. Counts are LATE5/CMm5.',
 '|Axis|stratum|text|n|LATE5|CMm5|','|---|---|---|---:|---:|---:|']
 for q in dose:report.append(f"|{q['factor']}|{q['value']}|{q['cell']}|{q['n']}|{q['LATE5']['k']}|{q['CMm5']['k']}|")
 report+=['','## Cells, controls and power','',
 'Twenty-four cells cross SUPPORT(K0P/K0Q), DELAY(0/FIFO3), READER(fixed/IRREG) and TEXT(F1L/FSL/SB3L), plus I_ARC. K0P_D0_FIXED_F1L and K0P_D0_FIXED_FSL are the866 anchors. Fixed readers retain the original per-letter rejection. IRREG uses the actual740 independent no-neighbour bank, +1 frame and pending-queue naming, and rejects unless the whole reader bank maps outside itself. Its independent F superset is sampled before text/outcomes. K0P and K0Q supports then coincide. FIFO3 keeps the existing K0 virtual bank guard, which may fire; no extra guard is added. Reader-factor effects therefore combine bank, frame and naming changes; they do not isolate naming alone.',
 'Eight balanced packets per cell and matched null traversed source, key, encoder, separate decoder, detector, merged reducer, row, actual finalizer and report. All requested faulty consumers reach FAILED_CONTROL for their intended cause. The new native uncapped closure counter agrees with independent784 detection plus uncapped Python DFS. All eight label branches were exercised. New sampler/decoder/orchestration share an author; no blind-author claim is made.',
 f"Pilot128 per cell and anchor,64 per K0-side own null, balanced by language. Whole-rule conditional power: {canonical(power['alternatives'])}. Planned main1024, selected own-null512 each. Forecast={power['forecast']['forecast_seconds']:.1f}s; cuts={power['forecast']['cuts']}. Alternative definitions and pilot uncertainty are explicit in POWER.json; these are plug-in powers, not guarantees at arbitrary effect sizes or threshold boundaries.",
 'Both own-text candidates are selected by CMm5, then LATE5, tie F1L. Selection comparisons use paired one-sided exact p<.002. Quarter-rate claims use a conservative simultaneous Clopper-Pearson test at alpha.002, valid regardless of pairing; half-rate requirements are the requested raw-rate conditions. The complete first-match label order is in decision870.py. Best-other selection excludes the two own-text K0-side candidates, includes the anchor, and uses the same count ordering with fixed listed-order ties.','',
 f'## {stage.title()} results','',table(z['groups']), '',
 'Counts, exact95% event intervals, English/Finnish splits, full corner histograms and Eye midranks, every gap2–12 distribution, all scalar summaries, gap-region fractions alone and jointly with LATE5, are preserved in the full generated table with its committed hash pointer. M is merged windows; raw closures are uncapped. Largest≤5 is separate from the number of size5 components. The reported Omega placement is two-sided with half-weight ties.','',
 'K0-side comparisons (first above second; quarter test is first below quarter of I_ARC):','',
 '|Comparison|CMm5 p above / reverse|LATE5 p above / reverse|','|---|---:|---:|']
 for name,q in z['comparisons'].items():
  if 'p_conservative' in q:report.append('|'+name+'|—|'+fmt(q['p_conservative'])+'|')
  else:report.append('|'+name+'|'+fmt(q['CMm5']['p'])+' / '+fmt(q['CMm5']['p_reverse'])+'|'+fmt(q['LATE5']['p'])+' / '+fmt(q['LATE5']['p_reverse'])+'|')
 report+=['','Anchor agreement with866: `'+canonical(z['anchors'])+'`. These are two-sided Fisher comparisons of fresh versus historical rates, not paired tests.','',
 '## Factor contrasts and gap region','',
 'Main effects and all two-way interactions are paired trial-level averages across the other factors. Binary effects are rate differences; gap effects are count differences. Their t intervals/p values are descriptive, with no multiplicity-based discovery claim. SUPPORT includes the specified frame-prior conditioning, and READER includes the specified frame replacement.','',
 '|Contrast|Endpoint|Effect|95% interval|descriptive p|','|---|---|---:|---|---:|']
 for q in z['contrasts']:report.append('|'+q['contrast']+'|'+q['endpoint']+'|'+fmt(q['effect'])+'|'+', '.join(map(fmt,q['interval95']))+'|'+fmt(q['paired_t_p'])+'|')
 report+=['','Gap region means per trial: gap2 in2..8, gap3 in3..15 and gap4 in18..34; all three must hold jointly.','',
 '|Cell|region / n|region and LATE5|','|---|---:|---:|']
 for a,g in z['groups'].items():
  if a.endswith('/all'):q=g['gap_region']['joint'];report.append('|'+a[:-4]+'|'+str(q['k'])+'/'+str(q['n'])+'|'+str(q['with_LATE5'])+'|')
 report+=['','## Scope, repairs and closeout','',
 'The bridge was designed after seeing866. The map/sites, sources,14/13 support sizes, target bins, gap region and detector floors were already exposed. Root convention, toy scaling, reader adaptation, ratio test, selection/ties, seeds, sample sizes, power alternatives and labels were fixed before the credited main run. Dose display buckets and narrative factor interpretation are post hoc; factor contrasts were specified before main. No main outcome changes a rule or allocation.',
 'Initial inherited imports opened committed eye_map_source/INPUT.json for prefix lengths, outside this task’s four-receipt list. No raw Eye data was read or hashed. That input-scope deviation is retained in REPAIRS.json. The corrected adapter reconstructs the exact frozen prefix law from an allowed866 historical synthetic source, supplies it in memory, and blocks the inherited receipt lookup before research imports. Initial rehearsal and pilot are uncredited; fresh rehearsal870030000 and pilot870110000 precede the main run. Separate bookkeeping repairs restored pickle transport and source-provenance fields. A raw closure value cap was corrected before fresh draws; every capped rehearsal is preserved and uncredited.',
 'The answer stays conditional on the published map and sites being plaintext equalities. There is no Eye cipher identification, recovery-gate credit, automatic weight edit, recovered key-bit claim or actual-input authorization. AGENTS.md and historical scientific bytes are unchanged. Task/temp/cache/bulk writes are repository-local. No game/login/install/contact/external research post, other-process intervention, power/settings change or power/event-log audit occurred.',
 'Separately recounted16 balanced blocks per cell and every fresh K0Q CMm5 corner, including selected nulls; rows rebuild the verdict tables identically. Precise validation status is recorded separately below rather than inferred from this sentence.','',
 'Unbuilt follow-ups; none started:',
 '1. Isolate the independent bank, +1 frame and rotating naming into separate factors, using fresh synthetic sources and the same detector.',
 '2. Derive source-conditioned return predictions from accepted eight-swap tapes, including the original guard’s active FIFO3 cases.',
 '3. Replicate the frozen bridge on untouched public books and opening roots.',
 '4. Quantify the finite TC109 seed-image conditional prior separately from the uniform-shuffle frame law.',
 '', 'NEXT: Isolate the independent bank, +1 frame and rotating naming on fresh synthetic plants under the frozen bridge detector.']
 import re
 doc='\n\n'.join(report)+'\n';doc=re.sub(r'(?m)(^\|.*\|)\n\n(?=\|)',r'\1\n',doc)
 note=ROOT/'notes/K0_ARC_BRIDGE_20261102.md';note.write_text(doc)
 checkpoint('report_written',label=label,cohort_stage=stage)
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else 'main')
