"""Write final task report and only this lane's pending handoff."""
from cd1186_common import *
def interval(b):return f"{int(b['q005'])}–{int(b['q995'])}"
def write_report():
 ep=read(R/'EYE_PROFILE1186.json');stat=ep['statistic'];power=read(R/'POWER1186.json');card=read(R/'PROFILE_BANDS1186.json');pilot=read(R/'PILOT1186.json');v2=read(R/'V2_PILOT1186.json');val=read(R/'VALIDATION1186.json');death=read(R/'FIRST_DEATH1186.json');eye=next(x for x in death['rows']if x['label']=='Eye');r=ep['rstar'];bits=read(R/'MODEL1186.json')['bits'][str(r)];now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds();alert=(R/'ALERT1186.json').exists();rep=read(R/'REPLAY1186.json')if(R/'REPLAY1186.json').exists()else{};res=read(R/'RESOURCES1186.json')if(R/'RESOURCES1186.json').exists()else{}
 headline='A readable Eye SAT appeared; research stopped for verification.'if alert else'No readable Eye text appeared in the completed calls.'
 text=f'''# COLDECAY — step 1186, lane 3

{headline}

Started **{START.isoformat()}**; report checkpoint **{now.isoformat()}**, **{elapsed/60:.3f} charged awake minutes**, hard deadline {DEADLINE.isoformat()}. A loop restart resumed this same window before it expired. All elapsed time is charged on the owner-declared nonsleeping Mac. Each stage is checkpointed and pushed. One numerical worker, one library thread, 6 GiB per monitored child; bulk/temp/cache storage is task-local under generated/cd1186, apart from three initial owned bytecode files removed from scripts/__pycache__ before later in-memory syntax checks.

The prior committed receipt supplies K=50 and 49 per-clock counts; only those exposed numbers and public geometry were read before FREEZE1186. The denominator and every per-clock denominator reproduce 1183 exactly, and its numerator sums to50. That arithmetic does not reconstruct the new distance/pair allocations. FREEZE1186 was pushed before the one cached1179packet import, SHA {SHA}. All nine messages' public tree/mask/copies are already exposed; no held-out-message or new independent cipher SIGNAL claim is made.

## Frozen column decay and source scope

K counts equal same-cell glyph pairs at cells0–48, strictly after each pair's fork, excluding transitive public equality cells. All36 fork cells are excluded; seven later forced-different pair-cells remain in the denominator. The independent graph-based replay agrees with the direct union-geometry counter. Distance is t−fork and the six frozen bins are1–4,5–8,9–16,17–24,25–36,37–48.

**Eye K={stat['K']}/{stat['n']}**. **K(d)={stat['bins_K']}**, denominators **{stat['bins_n']}**. Same side **{stat['side']['same_side'][0]}/{stat['side']['same_side'][1]}**, cross side **{stat['side']['cross_side'][0]}/{stat['side']['cross_side'][1]}**. Opening subtrees A={{E1,W1,E2}}, B={{W2,E3,W3,E4,W4,E5}}: {stat['subtree']}. Against the pooled T0 expectation, bin deficits (expected−observed) are {[round(z,3)for z in ep['T0_deficits'][1:7]]}, side deficits {[round(z,3)for z in ep['T0_deficits'][7:9]]}, and subtree deficits {[round(z,3)for z in ep['T0_deficits'][9:12]]}; these are descriptive allocations of the same total deficit, not independent effects. Complete36body-pair counts appear below and in EYE_PROFILE1186.

PG1400, Great Expectations, and PG11940, Seitsemän veljestä, are disjoint from committed1169–1183source/reservation metadata. They appeared in older October research: “held-out” means disjoint from those specified recent steps. The source is1183's segmented independent word-boundary suffix at each fork with literal shared plaintext opening/mask/copied blocks. It is not nine unedited continuous natural texts. Ciphertext tree/mask agreement in text-dependent families is measured, never conditioned into existence. One book per language limits transfer claims.

Every family/language has200fresh main packets and20fresh power packets; the five language-specific robustness arms add1000packets, totaling4520profile/power/robustness packets. Bands are empirical .005/.995 inverted-CDF intervals; with200samples they are coarse tail estimates. All-feature compatibility checks simultaneous marginal bands descriptively, without a calibrated joint p-value. The classifier compares T0 separately to each M1 and RK with K, six bins, side and subtree counts, standardized by training SD floor1. It requires ≥16/20correct in each class in each language. **{power['status']}**.

|Comparison|English T0 / other, each20|Finnish T0 / other, each20|
|---|---|---|
'''
 for f,x in power['classifiers'].items():
  a=x['scores']['EN'];b=x['scores']['FI'];text+=f"|T0 vs {f}|{a['T0_correct']} / {a['other_correct']}|{b['T0_correct']} / {b['other_correct']}|\n"
 structure=read(R/'STRUCTURE1186.json')['families']
 text+='\nThe exact public ciphertext mask is not conditioned in the stateful ensembles. Its200-packet pass counts are: '+', '.join(f"{f}EN{structure[f]['EN']['main_mask_pass']}/FI{structure[f]['FI']['main_mask_pass']}"for f in structure)+'. Full opening forks agree in every main packet; these diagnostics prevent treating a marginal K/profile fit as a fit to all known ciphertext structure.\n'
 text+='''
DK-s is explicitly s reusable random transpositions per letter, emit then update, moving at most2s cards. A nonidentity permutation cannot move exactly one card, so s counts swaps. RK composes reusable independent full S83 per-letter actions. No deck decoder is built. M1 adds numeric tau[previous letter] to the AF clock moduloP, BOS tau=0, without accumulation. Only cells0–48 enter these profiles; post49 plaintext copied blocks do not affect that marginal.

|Family/language|K band|Six K(d) bands in frozen order|Same/cross bands|A–A / B–B / A–B bands|Eye features outside bands|
|---|---|---|---|---|---|
'''
 for f in ['T0','M1-2','M1-3','M1-6','DK-1','DK-3','DK-10','RK']:
  for lang in('EN','FI'):
   b=card['bands'][f][lang];out=ep['comparison'][f][lang]['features_outside'];text+=f"|{f} {lang}|{interval(b[0])}|{', '.join(map(interval,b[1:7]))}|{' / '.join(map(interval,b[7:9]))}|{' / '.join(map(interval,b[9:12]))}|{', '.join(out)if out else'none'}|\n"
 text+='''
These verdicts concern the declared source/key laws. A band miss does not exclude every text, alphabet, cipher or member of an unrestricted feedback family. The observations and priors use all nine bodies.

|T0 robustness arm|Language|K band|COLUMN_LOW at K50|Other outside features|
|---|---|---|---|---|
'''
 for arm,langs in ep['robustness'].items():
  for lang,x in langs.items():text+=f"|{arm}|{lang}|{x['K_band']}|{'survives'if x['COLUMN_LOW']else'does not survive'}|{x.get('features_outside')}|\n"
 text+='''
The form arm inserts one common literal nine-cell phrase at40–48 after all fork cells, inside the E1/W1 equal block, preserving the declared geometry. A26 removes spaces before word-boundary sampling; A30 Finnish retains åäö. English A26 contains K50, so COLUMN_LOW is not robust to every text-blind language source prior.

## Exact M1 decoder and controls

The complete AF menu is retained: four periods, six canonical rank representatives,82multipliers,40bijective source powers,83shared shifts, firstfive4-way body offsets, arbitrary common S83 naming and inherited post49charts. Tau has27reusable entries in0..r−1. The decoder branches on letters and lazy tau choices, applies local transition support propagation and Hall matching, and memoizes exact dead(cell,previous,partial-tau,naming-domain) states. Eight propagation passes limit pruning only; they do not discard legal paths. Exact string signatures prevent hash collisions from becoming false proofs. No corpus, language objective or score-guided search enters the decoder.

The alias audit checks39,202,560shifted global tuples,450,829,440exact vector pairs and98,006,400tau-pair comparisons: no extra aliases. Realizable exposures1–48 force the audit's t0relation by exact residue connectivity for every16period pair. Inherited AF chart/read-bank coverage then fixes the naming and body offsets. Tau values are numeric phase increments: no r! quotient applies. The raw rank-to-six-representative/shared-shift quotient is retained exactly.

Controls match complete normalized solution sets in12reduced exhaustive puzzles (active letters/tau and observed naming sites; unused naming completions quotiented); two reset faults are independently proved UNSAT; the injectivity mutant is caught. The supplied key reaches1027/1027 with independent physical reencryption. A deliberately tau=0mutant rejects the nonzero-tau full plant with supplied names/letters. The final cached engine repeats the reduced tests, supplied-key replay and tau mutant. All returned full/prefix keys receive separate literal rank/chart/clock replay.

The original exposed pilots retain600seconds per call. All outputs in each two-plant pair are sealed before grading. Answer/input/output separation is procedural under one executor, not an independent evaluator or OS-enforced blindness.

|r|Rung|Correct/1027|Statuses|Seconds|
|---|---|---|---|---|
'''
 for row in pilot['rows']:
  text+=f"|{row['r']}|V1 {row['rung']}|{[g.get('correct')for g in row['grades']]}|{[g['status']for g in row['grades']]}|{[round(o.get('seconds')or 0,3)for o in row['outputs']]}|\n"
 for row in v2['rows']:
  text+=f"|{row['r']}|cached R, same exposed inputs|{[g.get('correct')for g in row['grades']]}|{[g['status']for g in row['grades']]}|{[round(o.get('seconds')or 0,3)for o in row['outputs']]}|\n"
 h=val.get('H',{});hsummary=h.get('status')or dict(H_grades=h.get('H_tau_supplied_naming_hidden'),AF_and_tau_supplied_grades=h.get('AF_and_tau_supplied_naming_hidden'),AF_and_naming_supplied_grades=h.get('AF_and_naming_supplied_tau_hidden'),interpretation=h.get('interpretation'))
 text+=f'''
The final engine caches affine source coordinates and exact full-source unary masks by body/phase; its domains, paid-key menu and inner branch order are unchanged. An R-gated batch first attempts full legality, then spends the remaining cap locating the boundary. An ungated legality batch calls the exact frontier directly, so all of its cap attempts the requested first-death calculation. A completed full UNSAT proof remains valid when boundary localization caps; its first-death cell and rank remain UNKNOWN. The original binary/source and every original result are preserved. Cached replay is exposed development, giving no fresh gate credit.

The requested r* choice needs the unexamined Eye distance allocation, while Stages0–2must remain synthetic. All three r values were therefore built/piloted first; after pushed FREEZE1186 the frozen profile rule selects **r*={r}**, with candidates {ep['r_candidates']}. Selection never uses solver outcomes. Only selected-family fresh validation can authorize recovery. The selected paid key is **{bits['total_bits']:.9f}bits =446.538782702AF +{bits['tau_bits']:.9f}tau**, with {bits['tau_choices']}tau choices. Inherited configuration count labels were corrected before fresh validation; no semantic setting or completed result changed.

Before reserved fresh ladder/gate plants were generated, the proposed600-second fresh budgets were frozen at120seconds for every ladder/gate/Eye/comparison call to fit all13comparisons. The exposed pilots keep their original600-second caps. R ladder/gate and an R-gated Eye/control batch use the same full-first wrapper and cap; an ungated Eye/control batch uses the same direct frontier and equal cap for all13inputs. No cap is shortened after a case starts.

H supplied-tau, naming-hidden diagnosis: {hsummary}.

## Fresh ladder, owner gate and Eye outcome

'''
 if isinstance(val.get('ladder'),list):
  text+='|Rung|Plants correct/1027|Null statuses|Pass|\n|---|---|---|---|\n'
  for x in val['ladder']:text+=f"|{x['rung']}|{[g.get('correct')for g in x['grades'][:2]]}|{[o['status']for o in x['outputs'][2:]]}|{x['passed']}|\n"
 else:text+=f"Ladder: {val.get('ladder')}.\n"
 gate=read(R/'OWNER_GATE1186.json')if(R/'OWNER_GATE1186.json').exists()else{}
 text+=f'''
**L*={val.get('Lstar')}; owner gate={val.get('gate')}**. Gate plant correct counts: {[g.get('correct')for g in gate.get('grades',[])[:4]]}; null statuses: {[o.get('status')for o in gate.get('outputs',[])[4:]]}; null readable flags: {[g.get('readable')for g in gate.get('grades',[])[4:]]}. All eight gate outputs are sealed before grading. The unchanged owner rule requires ≥3/4fresh plants with≥1007/1027correct characters, every residual certified by two legal exact full reencryption witnesses, every message reencryption exact, and all4matched nulls complete with no A27v3readable text. Any differing valid output proves nontrivial plaintext equivalence; unique plaintext still requires exact recovery. CAPPED or UNRUN nulls fail the gate. A crib gate does not authorize a ciphertext-only recovery call.

Synthetic matched nulls retain first49glyphs and eachbodyhistogram while independently shuffling each tail49onward. First-death controls are six length-matched iid83 packets and six opening/tree/mask-conditioned83packets; their later tails are unconditioned and do not claim copied-core/histogram matching. Inputs and seeds are sealed, one exact engine/cap is used, controls precede the single Eye call. Every returned fullSAT gets the frozen A27v3rule {RULE} and one equal-count per-body unigram-shuffle decoy; no readability score guides search.

**Eye route={death['route']}; legality={eye.get('status')}; first death={eye.get('first_death_cell')}; solved-prefix lower bound={eye.get('solved_horizon')}; rank={death.get('rank')} ({death['rank_status']})**. Cells are body-major and one-based: firstdeath=max feasible prefix length+1. A capped boundary is not evidence for an exact horizon or rank.

|Packet|Legality|Exact first-death cell|SAT-prefix lower bound|Seconds|
|---|---|---|---|---|
'''
 for x in death['rows']:text+=f"|{x['label']}|{x.get('status')}|{x.get('first_death_cell')}|{x.get('solved_horizon')}|{x.get('seconds')}|\n"
 pairs=read(R/'PAIR_BANDS1186.json')['bands']
 text+='\n## Complete body-pair accounting\n\nSupplementary per-pair bands reuse exactly the original200main draws per family/language; all regenerated aggregate features agree. They do not alter the classifier, r-selection or primary12feature profile verdicts. Full bands for every family are in PAIR_BANDS1186.json.\n\n|Pair|K / eligible cells|T0 EN/FI band|Selected M1 EN/FI band|Pooled T0 deficit|\n|---|---|---|---|---|\n'
 for k,(v,n)in stat['body_pair'].items():text+=f"|{k}|{v}/{n}|{interval(pairs['T0']['EN'][k])} / {interval(pairs['T0']['FI'][k])}|{interval(pairs['M1-'+str(r)]['EN'][k])} / {interval(pairs['M1-'+str(r)]['FI'][k])}|{ep['T0_pair_deficits'][k]:.3f}|\n"
 text+=f'''
## Replay, resources and preservation

Independent replay: **{rep.get('returned_keys')}returned full/prefix keys /{rep.get('returned_cells')}cells**, **{rep.get('independent_profile_cases')}fresh independent profile checks**, exact eligible digest a9d91bd835e8454d6d817c985e617eda78bb5f7ebdb55df13f7dd3b4812f7ab2. Owned synthetic inputs regenerate from pinned public books and seeds without Eye access or gate relaunch. Monitored children **{res.get('monitored_children')}**, peak **{res.get('peak_rss_bytes',0)/1024**2:.2f}MiB**, all monitored children reaped={res.get('all_monitored_reaped')}. Initial tiny builds/selftest were direct; final builds/tests/calls are monitored. No other-process or power/event-log operations occur.

Compact receipts are under results/coldecay_1186_20261108; ignored bulk is under generated/cd1186 with SHA/size manifest, compiler/Python/numpy metadata and exact synthetic regeneration command. Artifact budget and staged whitespace checks run before every checkpoint. All original historical pins/results remain preserved. Shared IDEAS,README,AGENTS and map files are untouched; lane1 receives only notes/pending/step1186_IDEAS_ROWS.md. No private fixture, historical Eye answer,1184/1185outputs, active long-job files, game/account/save/login, global install, system/power change, power/event log, contact or external research post is accessed.
'''
 nexttask=f'Build stronger exact transition constraints for M1-{r} on fresh plants with AF coordinates supplied, requiring naming-hidden recovery and exact null rejection before another Eye first-death run.'if death.get('rank')is None else'Test the A26 AF source and exact decoder on fresh English/Finnish plants against the frozen column profile before any Eye fitting.'
 if alert:nexttask='Independently verify the returned readable Eye plaintext and legal key against the frozen packet/model commitments and equal decoys, with no additional fitting.'
 text+='\nNEXT: '+nexttask+'\n';(ROOT/'notes/COLDECAY_20261108.md').write_text(text)
 summary=f"The eyes have K50/1471, fork-distance counts {stat['bins_K']}, and same/cross-side counts {stat['side']['same_side'][0]}/{stat['side']['cross_side'][0]}; the frozen profile rule selects M1-{r}. The selected gate is {val.get('gate')} at {val.get('Lstar')}, Eye legality is {eye.get('status')}, and the exact first-death rank is {death.get('rank')}; {'readable text appeared and research stopped for verification'if alert else'no readable text appeared'}."
 rows=f'''{summary}

|Step|Tier|Idea/settings|Result and scope|Evidence|
|---|---|---|---|---|
|1186|1|COLDECAY T0/M1-2,3,6/DK-1,3,10/RK,200EN+200FIeach;20power/language/family|{power['status']}; EyeK50, newdistance/pairs; finite conditional bands only, no new independent SIGNAL|[Report](../COLDECAY_20261108.md), [profile](../../results/coldecay_1186_20261108/EYE_PROFILE1186.json)|
|1186|1|T0 form/A26/A30source robustness|COLUMN_LOW survives form andFI A30; fails EnglishA26; prior sensitivity recorded|[bands](../../results/coldecay_1186_20261108/PROFILE_BANDS1186.json)|
|1186|1|Exact naming-hidden M1-{r}, AF+lazy tau, Hall/dead-state memo, {bits['total_bits']:.6f}paidbits|12exhaustive/twofault/mutants/suppliedkey controls pass; fresh gate{val.get('gate')}at{val.get('Lstar')}; no crib-to-R promotion|[validation](../../results/coldecay_1186_20261108/VALIDATION1186.json)|
|1186|1|One frozen Eye legality/first-death call+6iid+6openingcontrols,120s each|Eye{eye.get('status')}; exactfirstdeath{eye.get('first_death_cell')}; rank{death.get('rank')}; capped boundaries UNKNOWN|[firstdeath](../../results/coldecay_1186_20261108/FIRST_DEATH1186.json)|

NEXT: {nexttask}
''';p=ROOT/'notes/pending/step1186_IDEAS_ROWS.md';p.parent.mkdir(exist_ok=True);p.write_text(rows)
 return dict(awake_minutes=elapsed/60,rstar=r,Eye=eye,rank=death.get('rank'),next=nexttask,readable=alert)
if __name__=='__main__':print(json.dumps(write_report()))
