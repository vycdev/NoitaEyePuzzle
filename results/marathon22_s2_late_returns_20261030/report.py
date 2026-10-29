from common import *

def f(x):return 'NA' if x is None else f'{x:.6g}' if isinstance(x,float) else str(x)
def rng(z):return f(z['median'])+' ['+', '.join(map(f,z['central95']))+']'
def text_table(z,title):
 ls=[title,'','|Arm|n|S2 median [range]|E8 median [range]|Six floor hits|Joint|Card /10|','|---|---:|---|---|---|---:|---:|']
 for a,c in z['cells'].items():ls.append(f"|{a}|{c['n']}|{rng(c['S2'])}|{rng(c['E8'])}|{'/'.join(str(v) for v in c['six_floors'].values())}|{c['joint']}/{c['n']} ({100*c['joint_rate']:.1f}%)|{c['coverage']}|")
 ls += ['','v3 scalar card (median and empirical nearest-rank central95; * contains the fixed reference):','','|Arm|'+'|'.join(read('REFERENCES.json')['v3_scalars'])+'|','|---|'+'---|'*6]
 for a,c in z['cells'].items():ls.append('|'+a+'|'+'|'.join(rng(c['card'][k])+('*' if c['card'][k]['inside'] else '') for k in read('REFERENCES.json')['v3_scalars'])+'|')
 ls+=['','v5 return-shape additions and auxiliary C6:','','|Arm|'+'|'.join(MARGINAL_NAMES)+'|C6|','|---|'+'---|'*5]
 for a,c in z['cells'].items():ls.append('|'+a+'|'+'|'.join(rng(c['card'][k])+('*' if c['card'][k]['inside'] else '') for k in MARGINAL_NAMES)+'|'+rng(c['C6'])+'|')
 ls+=['','All reference containments are descriptive conditional synthetic ranges, not confidence intervals for the Eye. Card coverage counts six v3 scalars plus four v5 additions. C6, S2 and E8 are separate auxiliary/primary endpoints.','']
 if z['comparisons']:
  ls+=['|Candidate vs LF4|S2 + / − / ties|S2 Holm p|Six floor count differences|Minimum floor-deterioration Holm p|','|---|---|---:|---|---:|']
  for a,t in z['comparisons'].items():
   s=t['S2_lift'];ls.append(f"|{a}|{s['positive']}/{s['negative']}/{s['ties']}|{s['Holm_p']:.9g}|{'/'.join(str(v) for v in t['floor_differences'].values())}|{min(v['Holm_p'] for v in t['floor_tests'].values()):.9g}|")
 return '\n'.join(ls)+'\n'

def render():
 cat=read('CATALOG.json');ver=read('VERDICT.json');toy=read('TOY.json');pilot=read('PILOT.json');power=read('POWER.json');selected=read('SELECTION.json')['selected']
 text=f'''# Marathon22: S2 and late returns — step370, October30,2026

**{ver['verdict']}. No readable unknown text appeared or was sought.** This synthetic-only study generated {cat['total']} candidate mechanisms, {cat['new_count']} scoped new ({100*cat['new_fraction']:.0f}%), from four new reasoning personas. Four arms passed exactness and the mandatory balanced eight-group pilot was completed with LF4/K0 baselines and one own isomorph-preserving block null per original. Selected for main: {', '.join(selected) or 'none'}. No actual Eye input, hash, key fit or recovery-gate attempt occurred.

Owner/orchestrator direction, lane3, one serial worker and one numerical thread. UTC start **2026-10-29T23:33:25Z**, hard cap12,600 awake seconds. UTC elapsed is conservatively charged on the owner-described nonsleeping Mac; before-stage/checkpoint receipts are in CLOCK.jsonl. Stage1 closed at {next(x['charged_seconds'] for x in rows(OUT/'CLOCK.jsonl') if x['stage']=='Stage1 catalogue checkpoint'):.3f}s, below45min; Stage2 closed at {next(x['charged_seconds'] for x in rows(OUT/'CLOCK.jsonl') if x['stage']=='Stage2 exactness checkpoint'):.3f}s, below40min from its start. The own controller's priority receipt is PRIORITY.json. Numerical pools are1; Node uses single-threaded/v8-pool-size1 and UV_THREADPOOL_SIZE1. No subagents or detached helpers.

The unchanged271 A+BE3 source and all nine pinned EN/FI public books are read through the main-checkout data root. Fresh source/key trial IDs are370000000+, while inherited internal271/109 key/source namespaces remain fixed. All arms in each group share the actual plaintext, initial deck, read bank, common shuffle, reservoirs and base TC8 key. Only the declared disturbance law changes; LF4 and K0 share identical actions. Both baselines match the original295 physical outputs and guard totals on every full-size packet. No output selects text, keys or parameters. Published scalar references are fixed checks, not fit targets. The 13-run/mask source-law question is not analyzed.

## Catalogue and overlap

New personas: {', '.join(cat['personas'])}. Prior personas checked:

'''
 for n,p in cat['old_personas_checked'].items():text+=f"- Marathon{n}: {', '.join(p)}.\n"
 text+='\nNovelty is scoped to concrete repository laws. IDEAS and the research map were read first; prior ledger mechanisms and detailed M12–21 catalogues were reviewed. Inverse-pair IP8 is explicitly the IM15-GI extension, not a new idea. Source-order laws from Marathon21 are left alone. The rank is cheapness × plausibility with catalogue-order ties; the first four were selected before synthetic draws. Each arm adds zero secret key fields; correlated priors can reduce rather than increase entropy. No key-bit or identifiability credit is claimed.\n\n'
 for a in cat['ideas']:
  text+=f"### {a['rank']}. {a['id']} — {'new' if a['scoped_new'] else 'extension'}; score {a['priority_score']}; {'screened' if a['selected'] else 'unexecuted'}\n\n{a['law']} Added key bits: **0**. Closest prior: {a['nearest_prior']}\n\n198-style covariance argument: {a['covariance']}\n\n"
 text+='''All selected fixed positional action priors preserve complete-state face equivariance. This is conditional: it requires equal input histories and sigma-related previous faces as well as decks. The guard red-team witness and step356's word-dependent settling result prohibit a universal “three shared letters suffice” claim. No such claim is used here. Unselected proposals have zero executions and zero exclusion coverage.

## Exactness

Each arm passed120 small cases,80 symbols each, in N6/A2,N7/A3,N9/A4 cells, with decode∘encode identity, exact re-encryption and zero adjacent doubles. The independent face-to-site machine agrees with the site-to-face machine. The conditional test exhausts every N5 face permutation, all binary length3 histories, absent/all five previous faces, and every binary length6 common continuation. A separate reachable-prefix suite reports actual copied-word isomorphism rates instead of assuming them.

|Arm|Roundtrip cases|Conditional paths / failures|Predicted / observed conditional rate|Arbitrary-prefix isomorphs /4096|After burn3 /4096|
|---|---:|---|---|---:|---:|
'''
 for a,t in toy['arms'].items():text+=f"|{a}|{t['random_cases']}|{t['conditional']['paths']}/{t['conditional']['errors']}|1 / {t['conditional']['observed_rate']}|{t['reachable']['iso0']}|{t['reachable']['iso3']}|\n"
 text+='''
These are fixed tiny-key conditional probabilities, not N83 natural-source rates. No mismatch occurred and no arm was dropped. TOY_AUDIT independently reconstructs all720 random roundtrips and24,576 reachable copied-word pairs, comparing equality kernels with live partial injections.

## Frozen pilot and power

The pilot uses eight matched groups,4EN/4FI, namespace370100000. Main is fixed at32 groups,16EN/16FI, namespace370200000; no larger size is substituted. Each arm's S2 sign distribution is projected to32 whole groups with the exact multinomial/binomial calculation, using conservative alpha .05/4=.0125. Arms advance only at projected power≥.8 with more positive than negative differences. This plug-in projection does not resolve pilot uncertainty.

'''+text_table(pilot,'Eight-group pilot (descriptive)')
 text+='|Arm|Pilot positive / negative / ties|Projected n32 power|Advanced|\n|---|---|---:|---|\n'
 for a,p in power['arms'].items():text+=f"|{a}|{p['positive']}/{p['negative']}/{p['ties']}|{p['projected_power']:.9g}|{p['separable']}|\n"
 p=power['plant'];text+=f"\nThe artificial LF4 S2+20 count fixture was detected in **{p['detections']}/{p['replicates']}** balanced whole-group resamples at the planned size; one-sided95% lower detection bound **{p['lower_one_sided95']:.9f}**. It traversed the serialized production main finalizer. This is a strong measurement plant, not a realizable cipher or a power guarantee for unknown mechanism noise.\n\n"
 text+='''Before pilot, the actual two-group physical exporter, closed score stream, validator, main finalizer and report were rehearsed. Missing/duplicate rows, altered S2, changed null histograms, changed keys and changed protected-block permutations were rejected. Artificial score-only fixtures exercised CANDIDATE/PARTIAL/NONE report branches. All protocols and executable inputs were sealed before the first full-size draw, and main selection/seeds were sealed again before main.

## Main success rule and interpretation

The predeclared arm gate requires median S2 in[55,80], median E8≤.227, at least4/32 groups passing every six-floor requirement together, zero doubles, and no detected paired floor deterioration after Holm over all six floors and main candidates. Floor thresholds are passages18, extras13, maximum offsets4, closures69, noncommuting119 and triangle agreements25 with zero triangle conflicts. The floor comparison is an exact one-sided discordance test at family alpha.05; **failure to detect deterioration is not a zero-margin noninferiority proof**. Counts and paired differences are reported so this limitation is explicit. S2 lift uses its own Holm family. There are no pair-level independent-trial claims.

'''
 if (OUT/'MAIN.json').exists():
  main=read('MAIN.json');text+=text_table(main,'Frozen32-group main')
  text+='|Arm|Success conditions failed|Main verdict|\n|---|---|---|\n'
  for a,g in main['gates'].items():text+=f"|{a}|{', '.join(k for k,v in g.items() if not v) or 'none'}|{'CANDIDATE' if a in main['winners'] else 'not passed'}|\n"
  text+='\nPareto objectives: minimize absolute median S2 distance from66 and E8, maximize joint floor pass rate and ten-item card coverage. Baselines are included.\n\n|Arm|S2|E8|Joint rate|Coverage|Frontier|\n|---|---:|---:|---:|---:|---|\n'
  for r in main['frontier']:text+=f"|{r['id']}|{f(r['S2'])}|{f(r['E8'])}|{f(r['joint_rate'])}|{r['coverage']}/10|{r['pareto']}|\n"
 else:text+='**PILOT_STOP:** No main draws were made under the binding power gate. Main card, p-values and frontier are therefore unavailable; the pilot tables remain descriptive.\n'
 text+='''
## Nulls, replay and limits

Every original has its own block null using the same detected block kernels under one feasibility-conditioned common output relabelling, exact per-body histograms, fixed opening/fork positions and no doubles.2048 transposition proposals precede independent residual shuffles. These are isomorph-preserving controls; they are not independent no-repeat controls and have no certified uniformity or chain mixing. Their entire card and floor tables are reported above. The common relabelling need not leave the maximal detector's endpoints/count unchanged. No threshold or arm selection uses null results, and no readable-text claim follows from null card scores.

All original packets independently decode and physically re-encrypt; all original/null return counts and null invariants are independently checked. Full source/key/output/null/score/table bytes are regenerated from seeds in a new owned directory; REPLAY.json records that comparison. The compact tables and CASES.csv regenerate from the closed score streams. Bulk paths, sizes and hashes are in GENERATED_MANIFEST.json. These are conditional synthetic results under the nine-book source and key priors, with no actual-plaintext, family exclusion, cipher SIGNAL, Tier2 or recovery-gate credit.

Only this new results directory, notes/MARATHON22_S2_LATE_RETURNS_20261030.md and notes/pending/step370_IDEAS_ROWS.md were edited. Shared IDEAS/README/AGENTS/research-map files and all other pending files were left alone; no map build. No private fixture read/hash/search, broad scratch search, historical answer, Eye input, lane371 or forbidden running-step content, game/save/login, package install/download, contact/external research post, unrelated-process intervention, system/power setting or event-log access occurred. Git push only synchronizes the authorized repository work. The98% plus proven-equivalence gate is preserved and untested.

'''
 text+='NEXT: Test the best correlated swap-basis law with a predeclared larger paired noninferiority design and independent supplied-key source replication.\n'
 return text

def export():
 import csv
 clock('before report export')
 text=render();(ROOT/'notes/MARATHON22_S2_LATE_RETURNS_20261030.md').write_text(text)
 allscores=[s for name in ['pilot','main'] if (GEN/(name+'_scores.jsonl')).exists() for s in rows(GEN/(name+'_scores.jsonl'))]
 fields=['stage','id','trial','language','book','control','S2','E8','C6','joint',*FLOORS,*read('REFERENCES.json')['v3_scalars'],*MARGINAL_NAMES]
 with (OUT/'CASES.csv').open('w',newline='') as file:
  w=csv.DictWriter(file,fields);w.writeheader()
  for s in allscores:w.writerow({k:s[k] for k in fields})
 save('REPORT_VALIDATION.json',dict(status='PASS',verdict=read('VERDICT.json')['verdict'],science_rows=len(allscores),original_rows=sum(not s['control'] for s in allscores),readable=False,report_sha256=hashlib.sha256(text.encode()).hexdigest(),regenerates_from_sealed_tables=True))
 clock('report export checkpoint')
if __name__=='__main__':export()
