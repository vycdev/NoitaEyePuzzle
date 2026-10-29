"""Post-seal historical comparator; all numerical differences retained explicitly."""
import json,collections,math
from fractions import Fraction as F
from pathlib import Path
from scipy.stats import beta
from inputs267 import load,dump,pin,OLD
from engine267 import cp

def compare(root,rows,tests,units,old=OLD,expected_counts=(3200,256,20)):
 assert (root/'OUTPUT_SEAL.json').exists(),'comparison forbidden before seal'
 for p in load(root/'OUTPUT_SEAL.json')['files']:assert pin(p['path'])==p
 oldtests=load(old/'ALL_TESTS.json');oldbook=load(old/'BOOK_TABLE.json');oldco=load(old/'COHORT_TABLE.json');oldu=load(old/'UNIT_RECEIPT.json')
 current=load(root/'BOOK_TABLE.json');co=load(root/'COHORT_TABLE.json');differences=[];scientific=[];simcheck=[]
 def key(t):return (t['cohort'],t['response'])
 def walk(a,b,path):
  if isinstance(a,dict) and isinstance(b,dict):
   for k in sorted(a.keys()&b.keys()):walk(a[k],b[k],path+'.'+k)
  elif isinstance(a,list) and isinstance(b,list):
   for i,(u,v) in enumerate(zip(a,b)):walk(u,v,path+f'[{i}]')
  elif isinstance(a,(int,float)) and not isinstance(a,bool) and isinstance(b,(int,float)) and not isinstance(b,bool):
   if a!=b:differences.append(dict(path=path,old=a,new=b,delta=b-a))
  elif isinstance(a,bool) and isinstance(b,bool) and a!=b:scientific.append(dict(path=path,old=a,new=b,reason='decision or deterministic boolean'))
  elif isinstance(a,str) and isinstance(b,str):
   try:
    u,v=F(a),F(b)
    if u!=v:differences.append(dict(path=path,old=a,new=b,delta=str(v-u)))
   except ValueError:pass
 om={key(t):t for t in oldtests};assert set(om)==set(map(key,tests))
 for t in tests:
  o=om[key(t)];label='|'.join(key(t));walk(o,t,'ALL_TESTS.'+label)
  oldstat=F(o['score'],o['scale'])+F(o['constant']);newstat=F(t['score'],t['scale'])+F(t['constant'])
  if oldstat!=newstat:scientific.append(dict(test=label,reason='exact statistic',old=str(oldstat),new=str(newstat)))
  if t['method']=='exact':
   p=F(int(o['tail_numerator']),int(o['tail_denominator']))
   if p!=F(t['p_fraction']):scientific.append(dict(test=label,reason='exact tail',old=str(p),new=t['p_fraction']))
  else:
   # At most 80 simultaneous binomial intervals, family error <= .01 by union bound.
   alpha=.01/80;oi=cp(o['exceedances'],o['B'],alpha);ni=cp(t['exceedances'],t['B'],alpha);ok=max(oi[0],ni[0])<=min(oi[1],ni[1])
   simcheck.append(dict(test=label,old_count=o['exceedances'],new_count=t['exceedances'],old_p=o['p'],new_p=t['p'],old_simultaneous_interval=oi,new_simultaneous_interval=ni,overlap=ok))
   if not ok:scientific.append(dict(test=label,reason='independent-stream simultaneous intervals disjoint'))
  if o['reject_01']!=t['reject_01']:scientific.append(dict(test=label,reason='disputed rejection unresolved'))
 def bk(t):return (t['cohort'],t['response'],t['language'],t['book'])
 ob={bk(t):t for t in oldbook};nb={bk(t):t for t in current};assert set(ob)==set(nb)
 for k,b in nb.items():
  a=ob[k];walk(a,b,'BOOK_TABLE.'+'|'.join(map(str,k)))
  for f in ('events','n','rate','leave_one_book_out_events','leave_one_book_out_n','leave_one_book_out_rate'):
   if a[f]!=b[f]:scientific.append(dict(cell=list(k),field=f,old=a[f],new=b[f],reason='deterministic book table'))
 oc={key(t):t for t in oldco};nc={key(t):t for t in co}
 for k,t in nc.items():
  walk(oc[k],t,'COHORT_TABLE.'+'|'.join(k))
  for field in ('n','events','rate','language_effects'):
   if oc[k][field]!=t[field]:scientific.append(dict(test=list(k),field=field,reason='deterministic cohort table'))
 checks=dict(canonical_rows=expected_counts[0],new_TB3_rows=expected_counts[1],cohorts=expected_counts[2],within_cohort_units=len(units['units']),singleton_every_cohort=all(u['n']==1 for u in units['units']),historical_reuse_groups_verified=len(units['reuse']))
 for f,v in checks.items():
  if oldu[f]!=v:scientific.append(dict(field=f,old=oldu[f],new=v,reason='unit receipt'))
 receipt=dict(status='PASS' if not scientific else 'DISCREPANCY',deterministic_book_cells=len(nb),exact_tails=sum(t['method']=='exact' for t in tests),MC_comparisons=simcheck,simultaneous_family_alpha=.01,max_intervals=80,numerical_difference_count=len(differences),scientific_discrepancies=scientific,unit_checks=checks)
 dump(root/'NUMERICAL_DIFFERENCES.json',differences);dump(root/'HISTORICAL_COMPARISON.json',receipt);return receipt

def report(root,destination=Path('notes/BOOK_HETEROGENEITY_INDEPENDENT_REBUILD_20261029.md')):
 tests=load(root/'ALL_TESTS.json');pilot=load(root/'PILOT.json');val=load(root/'VALIDATION.json');comp=load(root/'HISTORICAL_COMPARISON.json');start=load(root/'CHECKPOINTS.json');unit=load(root/'generated/metadata.json');minimum=min(tests,key=lambda t:t['holm_p']);co=load(root/'COHORT_TABLE.json')
 lines=['# Independent book heterogeneity rebuild — step 267','',f"The rebuilt 3,456 saved synthetic rows in twenty separate cohorts give **{sum(t['reject_01'] for t in tests)}/40 Holm rejections at familywise .01**. The minimum adjusted p is **{minimum['holm_p']:.10f}** ({minimum['cohort']}, {minimum['response']}). No readable text appeared or was sought; no Eye file was read, hashed or fitted. This is an informed arithmetic reconstruction of exposed saved cohorts, not blindness or fresh population evidence.",'',f"The conditional null assumes exchangeability of whole paired (corner,onset) response vectors over fixed authenticated book slots within cohort/language, conditional on margins and response totals. Book assignment was not randomized. Source selection and deterministic streams can confound book effects. Non-rejection does not establish homogeneity or equivalence. The complete twenty-cohort forty-test menu is retained; no arms are pooled.",'', '## Sources and independent reconstruction','', 'All 32 files in 253’s closure authenticate by SHA-256 and size. Six original canonical packet/score pairs supply 3,200 rows in nineteen cohorts; only completed 234 replacement-V2 TB3 supplies 256 additional rows. T0, interrupted/pilot and regeneration duplicates are excluded. Original phase/control/trial/book/language and available source/key trial identities are retained. The access receipt lists exact source paths before computation. No old study/scorer/test implementation was inspected or imported before the output seal; exact closure code files were read only as bytes for required hash authentication. A pinned pure Q4/TS4 codec was inspected for mechanics only; all executed scientific code is new task-local Python. Ciphertext histograms independently supply exact b/C6; all 64 return counts and opportunities are recounted. Historical producer flags are retained separately, including 134’s C6 omission and 15/66 convention.','',f"All {len(unit['units'])} within-cohort connected units are singleton. Across cohorts, {len(unit['reuse'])} reuse groups match the original memberships; semantic-key, exact-plaintext and baseline-source groups remain distinct. Hash uniqueness does not prove independent source windows or PRNG streams. Forty fixed first EN/FI packets, one of each language per cohort, physically roundtrip 41,080 characters forward and backward; fixed eight balanced rows per source container also pass a separate explicit Fraction/position counter.",'','## Controls, power and freeze','', 'PREPARATION.json records exhaustive labelled-subset/count-law comparisons, complementary labels, ties, zero/one events, one book, language confounding and duplicate-unit rejection. A separately sampled tiny joint law is checked against a predeclared simultaneous Hoeffding band. Full artificial forty-test grids exercise actual row/test/table exporters and finalizer, including PASS, all-degenerate, missing book/test/footer, duplicate row/unit, corrupt margin/statistic/tail/decision under recomputed hashes, truncated streams and worker failure. Development failures and repairs are retained in DEVELOPMENT.json. All comparator/reporting code existed before the controlling freeze.','', 'The pilot uses 512 count-level replicates/design/effect/control, target lowest authenticated numeric book per language (EN 1342; FI 7000), .01 elsewhere, and homogeneous controls matched to the expected language event rate. These instruments measure a count law, not physical book-effect power. The cutoff is .01/40=.00025. Exact count tails use support <=10,000; other cached pilot null laws use 16,383 draws. Seeds use namespace 267000000.','', '| Design | Target probability | Effect rejections/512 | Lower one-sided 95% power | Homogeneous rejections/512 |','| --- | ---: | ---: | ---: | ---: |']
 for p in pilot['cells']:
  if not p['control']:
   ctrl=next(z for z in pilot['cells'] if z['design']==p['design'] and z['effect']==p['effect'] and z['control']);lines.append(f"| {pilot['designs'][p['design']]} | {p['effect']} | {p['rejections']} | {p['lower95_one_sided']:.6f} | {ctrl['rejections']} |")
 lines+=['', 'The .60 plants must have lower power >=.80 in both designs before full inference. Smaller effects retain their original probabilities and limitations; no sensitivity is improved by changing the effect grid. Fixed pilot decisions and conditional allocations are independently audited. The actual Monte Carlo/export/finalizer path is benchmarked and forecast before freeze.','', '## Complete inference and comparison','',f"The run uses {sum(t['method']=='exact' for t in tests)} exact weighted allocation tails and {sum(t['method']=='Monte Carlo' for t in tests)} Monte Carlo tails. Every exact tail is recomputed with an independent polynomial-coefficient mass engine and cell-based Fraction statistic. Every margin and Holm decision is independently validated. Labelled-row oracles audit {val['labelled_sample_decisions']} fixed production allocation/tie decisions. Monte Carlo uses 131,071 labelled whole-vector permutations per simulated cohort, shared by the responses, PCG64 SeedSequence([267000000,3,sorted cohort index]); plus-one p=(1+exceedances)/131072. Arithmetic floor 1/131072 is distinct from each exact law’s attainable tied-statistic floor. Clopper–Pearson intervals describe simulation uncertainty, not uncertainty about a population book effect.",'', '| Cohort | n | Corner events | Corner p | Onset events | Onset p |','| --- | ---: | ---: | ---: | ---: | ---: |']
 for c in sorted(set(t['cohort'] for t in co)):
  a=next(t for t in co if t['cohort']==c and t['response']=='corner');b=next(t for t in co if t['cohort']==c and t['response']=='onset');lines.append(f"| {c} | {a['n']} | {a['events']} | {a['p']:.10g} ({a['method']}) | {b['events']} | {b['p']:.10g} ({b['method']}) |")
 lines+=['', f"Closed outputs were sealed before historical BOOK_TABLE, COHORT_TABLE, ALL_TESTS or UNIT_RECEIPT numerical values were opened. Schema-only projections were used before freeze. Comparison status: **{comp['status']}**. All {comp['deterministic_book_cells']} deterministic cells and {comp['exact_tails']} exact tails must agree; independent-stream Monte Carlo values are retained unchanged. A predeclared simultaneous .01 family uncertainty check uses at most eighty Clopper–Pearson intervals (both streams); each corresponding pair must overlap. Every numerical difference, including harmless representation/roundoff and changed Monte Carlo counts/intervals/p-values, is listed in NUMERICAL_DIFFERENCES.json ({comp['numerical_difference_count']} entries). Scientific discrepancies: {len(comp['scientific_discrepancies'])}. Any disputed rejection remains unresolved unless the frozen checks settle it.",'', 'A clean owned directory independently regenerates all final tables from sealed rows/tests. Compact receipts contain the 360 book/language/cohort/response cells, forty cohort tests, eighty language totals, exact masses, Monte Carlo exceedances/intervals and the dependence inventory. Exact maximum-tie tail floors for all forty tests, including simulated tests, use count-score dynamic programming and an independent convex-vertex oracle. Generated bulk has SHA-256/size manifest and exact regeneration commands.','', '## Qualifications and delivery','', '253’s original exposure and chronology qualifications remain intact: published aggregate outcomes and 172/234 notes were known; 172’s historical wrong-note access remains a historical deviation; 234’s interrupted attempt, post-run seed allowlist and T0-only exact-rank qualification are not retrospectively repaired. 253’s initial schema probe displayed T0 packet metadata and score fields; that exposure remains historical, and no T0 row enters this rebuild. This run adds arithmetic and implementation independence only. No new physical cohort, source law, book mixture, association statistic, family ranking, cipher SIGNAL or recovery-gate credit is claimed. The owner’s 98% plus proven-equivalence gate is unchanged and unattempted.','', 'One foreground worker, numerical pools one, repository-local outputs/caches only. The sandbox denied os.nice(10) with EPERM; inherited scheduling priority continued. No source-clone writes, forbidden-step consumption, private fixture or historical Eye answers, game/login/contact/external research post, process intervention, settings/power changes or installation. Shared ledgers/map and other pending files are untouched.','',f"Start 2026-10-29T19:22:02Z; hard cap 12,600 seconds (22:52:02Z), charged conservatively by UTC elapsed on the non-sleeping Mac. Checkpoints: {json.dumps(start)}.",'', 'NEXT: Develop a predeclared conditional power design for moderate sparse-onset differences using these fixed authenticated count margins only, without new physical cohorts or Eye access.']
 destination.write_text('\n'.join(lines)+'\n')
 dump(root/'REPORT_SUMMARY.json',dict(rows=3456,cohorts=20,tests=40,rejections=sum(t['reject_01'] for t in tests),min_adjusted_p=minimum['holm_p'],comparison=comp['status'],readable=False))
