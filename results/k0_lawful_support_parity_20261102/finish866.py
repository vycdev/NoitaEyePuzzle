"""Closeout only: recount joins, rebuild tables, compact reporting and ledger."""
from common866 import *
from tables866 import build,desc,render_tables
def support_summary(stage):
 rr=[json.loads(l) for slot in [0,1] for l in(G/stage/f'part{slot}'/'geometry.jsonl').open()]
 out={}
 for law in ['K0P_F1L','K0PC_F1L']:
  for lang in ['all','en','fi']:
   v=[r for r in rr if r['id']==law and(lang=='all' or r['language']==lang)]
   if not v:continue
   attempts=[attempt for r in v for attempt in r['attempts']]
   out[law+'/'+lang]=dict(keys=len(v),WF=desc([r['WF'] for r in v]),WN=desc([r['WN'] for r in v]),P=desc([r['P'] for r in v]),canonical_order_circular_span=desc([r['canonical_order_circular_span'] for r in v]),canonical_order_linear_span=desc([r['canonical_order_linear_span'] for r in v]),physical_span_sum=desc([sum(c['shortest_span'] for c in r['cycle_spans']) for r in v]),physical_max_span=desc([max(c['shortest_span'] for c in r['cycle_spans']) for r in v]),physical_cycles_touched=desc([len(r['cycle_spans']) for r in v]),support_size_counts=dict(Counter(str(r['WF']) for r in v)),span_counts=dict(Counter(str(r['canonical_order_circular_span']) for r in v)),per_letter_attempts=desc(attempts),accepted_letters=sum(r['letters'] for r in v),proposals=sum(r['proposals'] for r in v),observed_proposal_acceptance=sum(r['letters'] for r in v)/sum(r['proposals'] for r in v),cap_hits=0)
 return out
def fmt(v):return f'{v:.6g}' if isinstance(v,float) else str(v)
def table(z):
 lines=['|Cell|n|S2|raw bins1–5|E8|Omega|two-sided placement|R|J|M|largest|passages|closures / merged|CMm|CMm5|CM5F|LATE4|LATE5|','|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|']
 for a,g in z['groups'].items():
  if not a.endswith('/all'):continue
  sc=g['scalar'];d=lambda f:fmt(sc[f]['median'])
  lines.append('|'+a[:-4]+'|'+str(g['n'])+'|'+d('S2')+'|'+','.join(fmt(x['median']) for x in g['raw_bins'])+'|'+d('E8')+'|'+d('Omega')+'|'+fmt(g['Omega_two_sided'])+'|'+'|'.join(d(f) for f in ['R','J','M','largest','passages'])+'|'+d('closures')+'/'+d('closures_m')+'|'+'|'.join(str(g['events'][f]['k']) for f in ['CMm','CMm5','CM5F','LATE4','LATE5'])+'|')
 return '\n'.join(lines)
def paired_table(z):
 lines=['|First : second|CMm5 wins:losses; one-sided p|LATE5 wins:losses; one-sided p|','|---|---|---|']
 for name,p in z['comparisons'].items():
  if not name.endswith('/all'):continue
  vals=[]
  for e in ['CMm5','LATE5']:
   q=p[e];vals.append(f"{q['wins']}:{q['losses']}; {q['p_exact_decimal']}")
  lines.append('|'+name[:-4]+'|'+'|'.join(vals)+'|')
 return '\n'.join(lines)
def gap_table(z):
 lines=['|Cell|'+ '|'.join('gap'+str(g) for g in range(2,13))+'|','|---|'+'---:|'*11]
 for a,g in z['groups'].items():
  if a.endswith('/all'):lines.append('|'+a[:-4]+'|'+'|'.join(fmt(g['gaps_2_12'][str(j)]['mean']) for j in range(2,13))+'|')
 return '\n'.join(lines)
def split_table(z):
 lines=['|Cell / language|n|CMm5|LATE5|Omega placement|','|---|---:|---:|---:|---:|']
 for a,g in z['groups'].items():
  if a.endswith(('/en','/fi')):lines.append('|'+a+'|'+str(g['n'])+'|'+str(g['events']['CMm5']['k'])+'|'+str(g['events']['LATE5']['k'])+'|'+fmt(g['Omega_two_sided'])+'|')
 return '\n'.join(lines)
def note(z,report,geom,validation,rebuild):
 result=z['result'];K=result['primitives']['K'];power=read(D/'POWER.json');law=read(D/'LAW.json');allocation=read(D/'MAIN_ALLOCATION.json')
 selected=z['groups'][K+'/all'];g=geom['K0P_F1L/all'];n=z['counts'][K]
 lines=['# Lawful short swap support for K0 — step866, lane1','',f"No readable Eye text appeared or was sought. **{result['label']}** is the frozen first-match label, selecting **{K}** by the larger pooled CMm5 count (tie F1L). Both looks are shown; superiority requires one-sided paired exact p<.002. No automatic family weights, key bits, recovery credit or actual-input authorization change.",'',
 'Lawful support increases late matches on both K0 text laws, with no CMm5 gain over their parents. The selected F1L cell has54 LATE5 events versus3 for its parent, but26 CMm5 corners versus28; I_ARC has1192 LATE5 events and195 CMm5 corners. This is a partial late-match effect, far below the I_ARC rates.','',
 'The answer is conditional on the published map and tied sites being plaintext equalities. This synthetic study compares the exact782 text laws and actual accepted key generators; it does not identify the Eye cipher or recover any Eye plaintext. Only the four named committed receipts supply Eye values. No raw Eye read/hash/reconstruction or unknown-key fit occurred.','',
 f"UTC start **{START}**, four-hour awake cap; the Mac never sleeps, so elapsed UTC is charged awake. Law128 keys: {law['built']} built, {law['cap_hits']} cap hits, {law['characters']} independent-decoder characters, zero doubles. Main allocation: {n} per primary,1024 per own null, report1024 per cell; cuts={allocation['cuts']}. Stage checkpoints and per-slot timings are committed in CLOCK.jsonl and *_COUNTS_PART*.json.",'',
 '## Law and support geometry','',
 'K0P includes P={p in R:S[p] in R}, then pads WF using the first F sites in canonical cycle order from literal site0 to max(|P|,14). WN is the first13 N sites in that order. Each key keeps its same frame/deck/read bank and the exact Core.rng(core8,trial) stream, eight genuine swaps, cross threshold, rejection predicate,100000 cap, fixed reader and original guard. No guard or outcome-dependent support is added. [THEORY](../results/k0_lawful_support_parity_20261102/THEORY.md) applies794’s P-subset criterion;797’s iid reference is not substituted for seeded cap success.','',
 '|Stratum|keys|WF min/median/max|WN|canonical circular span min/median/max|physical S-cycle span sum median|max physical S-cycle span median|cycles touched median|proposal acceptance|cap hits|','|---|---:|---|---:|---|---:|---:|---:|---:|---:|']
 for lang in ['all','en','fi']:
  q=geom['K0P_F1L/'+lang];f=q['WF'];s=q['canonical_order_circular_span']
  lines.append(f"|{lang}|{q['keys']}|{f['min']}/{fmt(f['median'])}/{f['max']}|13|{s['min']}/{fmt(s['median'])}/{s['max']}|{fmt(q['physical_span_sum']['median'])}|{fmt(q['physical_max_span']['median'])}|{fmt(q['physical_cycles_touched']['median'])}|{q['observed_proposal_acceptance']:.6f}|0|")
 lines += ['',
 'Span counts edges between extreme selected sites; a span0 singleton has one site. S may have several cycles. The canonical83-site circular order is the concatenation of S-cycles rooted at0 then least unseen roots; actual shortest spans on every physical S-cycle are retained in geometry rows. Cardinality is small, but mandatory P can be dispersed. Main geometry contains one entry per unique K0P key, shared by its F1L/FSL uses. LAW.json separately records the initial128-key check.','',
 'K0PC is report-only. Because a single S-cycle arc containing P is undefined when P spans cycles, its explicit pre-draw convention is the shortest circular arc in the F-filtered canonical cycle order (tie earliest start), with at least two F sites and the same WN. This is a canonical-order arc, not a single physical S-cycle claim; the convention and source-independent tie rule were fixed in PROTOCOL before rehearsal. It does not enter any label.','',
 '## Controls and pilot','',
 'Eight packets per primary, report-only cell and own null traversed782 source generation, real key construction, production native encoder, detector, merged reducer, row serialization, finalizer and report. The inverse-face-location decoder866 is separate from the production deck-pull encoder. The separately authored784 detector/floor observer was reused unchanged. All72 rehearsal packets were recounted. The requested WF-without-P, outcome-chosen support, wrong-machine null, wrong K0 text and Omega off-by-one faults all reached FAILED_CONTROL at the actual finalizer and rendered label; three extra faults also passed. All eight first-match branches and strict p/Omega boundaries were rehearsed. Own generation/audit/orchestration share an author; no blind-author claim is made.','',
 f"Pilot256 per primary and64 per null,128EN/128FI. Whole-rule conditional power at planned size: JOINS={power['alternatives']['JOINS']['power']:.4f} ({power['alternatives']['JOINS']['labels']}), MISSES={power['alternatives']['MISSES']['power']:.4f} ({power['alternatives']['MISSES']['labels']});2000 replicates per alternative. Both exceed.80. JOINS replaces each K0P joint CMm5/LATE5/Omega tuple by an independent empirical I_ARC tuple; MISSES uses that K0 parent's tuple (equal-parent late rate). Language balance, actual nulls, all joins, the two-look CMm5 selector, Omega placement and first-match rule are simulated. This is power at those explicit measured alternatives, with uncertain pilot rates/null marginals, not a guarantee for arbitrary small effects or every intermediate K0P law. Exact Monte Carlo intervals are in POWER.json. Pilot forecast with25% margin={allocation['forecast_s']:.1f}s, below110min; no shrink. Pilot results are not pooled into main.",'',
 '## Main results','',table(z),'',
 'Cells are paired by fresh trial and759’s book rotation, half English and half Finnish. F1L/FSL use their own782 texts; I_ARC uses SB3L. All medians, raw bins, E8, Omega, R/J/M/largest, passages/closures, per-gap2–12 distributions, event counts with exact95% intervals, whole corner histograms, and Eye midranks including within CMm5 corners are in the hash-bound full tables. English/Finnish splits are separately included. M always means merged windows, never graph rank. Largest<=5 is separate from n5, the number of components of size exactly5.','',paired_table(z),'',
 'The displayed comparisons test the first cell above the second. The reverse exact tails against I_ARC are retained, since JOINS requires I_ARC not to be above K0P at p<.01 on either endpoint. Own-null comparisons use only1024 matched parent trials; parent/arc comparisons use every primary trial. Omega placement is two-sided2min(midrank,1−midrank) against the committed60/132 target, with ties halved. Failure to find a difference is the requested label rule, not a formal equivalence proof.','',
 'Mean within-message recurrence counts by gap (each block is the nine messages):','',gap_table(z),'',
 'Language splits are descriptive; the pooled label was fixed in advance:','',split_table(z),'',
 'Complete whole-class histograms for every CMm5 corner and all corner Eye midranks are committed in [MAIN_COMPACT.json](../results/k0_lawful_support_parity_20261102/MAIN_COMPACT.json); per-gap distributions and language splits are also committed in [MAIN_GAPS.json](../results/k0_lawful_support_parity_20261102/MAIN_GAPS.json). The full table pointer carries all individual corner rows and exact event intervals.','',
 f"Selected-cell label: **{result['label']}**. Selected Omega placement={selected['Omega_two_sided']:.8g}. Planner review rule only: JOINS would move Letter-dependent+2/Context−2; MISSES would move Letter-dependent−2/Context+2; all other labels move nothing. No weights are edited here.",'',
 '## Report-only and closeout','']
 if report:
  h=geom['K0PC_F1L/all'];w=h['WF'];s=h['canonical_order_circular_span']
  lines += [table(report),'',f"K0PC WF size is{w['min']}–{w['max']} (median{fmt(w['median'])}), WN13; canonical circular span{s['min']}–{s['max']} (median{fmt(s['median'])}). Observed proposal acceptance={h['observed_proposal_acceptance']:.6f}, cap hits0. Both K0PC cells have zero label weight; complete EN/FI, corner and per-gap tables are retained separately.",'']
 lines += [f"Independent closeout receipts: {validation}. Each primary has at least16 balanced separately recounted packets, and every fresh K0P CMm5 corner (including own-null corners) is recounted. All source constraints, book rotation, key/packet/source hashes and null ancestry/replays are checked. Every verdict table is rebuilt once from serialized rows with canonical equality: {rebuild}. No missing or capped key is substituted by zero.",'',
 'Post hoc choices relative to historical Eye exposure: leading-family comparison, sizes14/13, lawful mandatory-site construction, L32, F1L/FSL/SB3L/BACK3X, map/card/late-bin thresholds and the four exposed receipt targets. These are owner-directed conditional model choices. Cell selection and its two-look p threshold, power alternatives, sources, support order, report-only arc convention, seeds, allocation and labels were fixed before main. No main outcome changed the law, rule, sample size or report-only quota. The repairs are entry/method/join-locator fixes before main; no scientific value repair is claimed. REPAIRS.json preserves the exact stops.','',
 'Pending864/865 handoffs are folded administratively into IDEAS with their original failures intact. This does not accept their superseded accounting regime or award cadence credit. AGENTS.md and historical scientific receipts stay unchanged. All task/cache/temp/bulk writes are repository-local; no game/login/contact/external post, installation, other-process intervention or system/power/event-log action occurred. The98% plus proven-equivalence recovery gate is unchanged and unused.','',
 'Unbuilt follow-ups (none started):','',
 '1. Derive source-conditioned tied-return predictions from the actual accepted K0P/I_ARC actions, preserving letter histories and source strata; test whether mandatory support dispersion explains any remaining late deficit.','2. Replicate the frozen lawful-support comparison on untouched public books and opening roots with the same detector, null channel and labels.','3. Separately specify and test a literal per-S-cycle confined-support law, retaining impossible multicycle-P frames as unbuilt rather than silently conditioning the frame prior.','4. Analyze actual seeded acceptance by RNG phase; keep797’s iid reference separate from capped deterministic acceptance.','',
 'Reproduction, compact receipts and generated manifests: [results/k0_lawful_support_parity_20261102](../results/k0_lawful_support_parity_20261102/REPRODUCE.md).']
 return '\n'.join(lines)+'\n'
def ledger(label,K,z):
 p=ROOT/'notes/IDEAS.md';old=p.read_text();folds=[];chunks=[]
 for f in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  b=f.read_bytes();text=b.decode();last=subprocess.run(['git','log','-1','--format=%H','--',str(f.relative_to(ROOT))],capture_output=True,text=True,check=True).stdout.strip()
  chunks.append('\n\n## Administrative fold of '+f.stem+'\n\n'+f"Source `{f.relative_to(ROOT)}`; SHA256 `{hashlib.sha256(b).hexdigest()}`; last source commit `{last}`. Handoff retained as supplied, with relative note links adjusted for this ledger. This is administrative provenance, not independent acceptance.\n\n"+text.replace('](../',']('))
  folds.append(dict(path=str(f.relative_to(ROOT)),sha256=hashlib.sha256(b).hexdigest(),last_commit=last))
 meaning={'K0P_JOINS':'The smaller support brought this machine into the same late-match range as the comparison family.', 'K0P_MISSES':'The smaller support did not produce a clear increase in late matches.', 'K0P_LATE_ONLY':'The smaller support increased late matches without improving the overall structural match.', 'K0P_MIXED':'The smaller support gave mixed results under the fixed comparison rules.'}
 summary='\n'.join(['## Daily summary — November 2, 2026 (UTC), step866','',
 'We gave the leading letter-dependent machine a lawful small swap support that includes every site its frame requires.',
 'All 128 initial keys built successfully and decoded 131,456 artificial characters without neighbouring duplicate symbols.',
 'The trial checks showed that the study could distinguish the planned outcomes, so we completed the full comparison and its random controls.',
 meaning.get(label,'The detailed note records the result of the fixed comparison rules.'),
 'No readable Eye text appeared, and the two pending handoffs were folded with their original qualifications intact.',''])
 # Replace only the leading plain-English daily summary, preserving all older rows.
 if old.startswith('## Daily summary'):
  at=old.find('\n<!--')
  assert at>=0;old=old[at:]
 own='\n'.join(['','<!-- step866 lawful-k0-support-parity -->','## Step866 — lawful K0 short-support parity','',
 '|Date / Tier / ID|Question / method|Result / evidence|Scope|','|---|---|---|---|',
 f"|2026-11-02 / Tier1 /866-law|K0P mandatory preimages plus earliest cycle-order padding, WN13; unchanged8 swaps/cap/rejection.|128/128 keys,0caps,131456 independent-decoder characters,0doubles.|794 criterion proves tape legality; seeded acceptance measured, not inferred from iid797.|",
 f"|2026-11-02 / Tier1 /866-main|4096 paired trials per primary,1024 per own null; pilot256/64 and two-look p<.002.|{label}; selected {K}. [Report](K0_LAWFUL_SUPPORT_PARITY_20261102.md); exact tables/EN/FI/corners/gaps/p-values retained.|Conditional map/sites, no Eye fit/readable text,0key bits/recovery/automatic weights.|",
 '|2026-11-02 / Tier1 /866-controls|8 packets/cell through real source/key/encoder/detector/reducer/row/finalizer/report; separate decoder/detector.|All requested faulty cases reach FAILED_CONTROL;16 balanced blocks/primary plus every fresh K0P corner independently recounted; tables rebuilt.|No main-outcome tuning; entry/method/join fixes logged before main.|',
 '|866-U1 / unstarted|Source-conditioned tied-return prediction for accepted K0P/I_ARC actions.|UNBUILT; none started.|Best next agent-only task.|',
 '|866-U2 / unstarted|Untouched-book replication with frozen lawful law and labels.|UNBUILT.|No current work.|',
 '|866-U3 / unstarted|Literal per-S-cycle confined support with all impossible frames retained.|UNBUILT.|No frame-prior conditioning.|',
 '|866-U4 / unstarted|Seeded RNG phase bounds for capped acceptance.|UNBUILT.|No iid-to-seeded inference.|',''])
 cellrows=[]
 for a,g in z['groups'].items():
  if a.endswith('/all'):
   cellrows.append(f"|2026-11-02 / Tier1 /866-{a[:-4]}|{g['n']} fresh trials through the actual machine/text/null path.|CMm5 {g['events']['CMm5']['k']}/{g['n']}; LATE5 {g['events']['LATE5']['k']}/{g['n']}; median S2 {fmt(g['scalar']['S2']['median'])}.|Both language splits and paired exact tests in the report; no standalone family promotion.|" )
 cellrows.append('|2026-11-02 / Tier1 /866-K0PC|1024 per782 text, shortest canonical F-order arc; shared WN13.|Report-only tables and geometry retained;0label weight.|Explicit multicycle-order convention fixed before draws.|')
 own=own.replace('|866-U1 / unstarted|','\n'.join(cellrows)+'\n|866-U1 / unstarted|',1)
 p.write_text(summary+own+''.join(chunks)+'\n'+old)
 for f in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):f.unlink()
 write(D/'PENDING_FOLD.json',dict(files=folds,administrative_only=True))
def main():
 checkpoint('close_before');alloc=read(D/'MAIN_ALLOCATION.json');stages=['pilot','main']+(['report'] if alloc['report_n'] else [])
 rebuilt={};zz={}
 for stage in stages:
  old=read(G/'tables'/(stage+'.json'));new=build(stage,writeout=False);assert canonical(old)==canonical(new),(stage,'table rebuild');rebuilt[stage]=dict(equal=True,sha256=digest(new),rows=new['counts']);zz[stage]=new
 validation={stage:{str(slot):read(D/(stage.upper()+f'_VALIDATION_PART{slot}.json'))['passed'] for slot in [0,1]} for stage in stages}
 assert all(all(v.values()) for v in validation.values())
 mainval=[read(D/f'MAIN_VALIDATION_PART{slot}.json') for slot in [0,1]]
 for a in read(D/'PROTOCOL.json')['primary']:
  assert all(v['recount_counts'][a]>=8 for v in mainval), (a,'balanced sixteen')
 for a in ['K0P_F1L','K0P_FSL','K0P_F1L_NULL','K0P_FSL_NULL']:
  assert sum(v['corner_recount_counts'].get(a,0) for v in mainval)==zz['main']['groups'][a+'/all']['events']['CMm5']['k'], (a,'every corner')
 assert all(read(D/(stage.upper()+f'_COUNTS_PART{slot}.json'))['cap_hits']==0 for stage in stages for slot in [0,1])
 write(D/'VALIDATION.json',dict(passed=True,stages=validation,main_recounts={a:sum(v['recount_counts'][a] for v in mainval) for a in read(D/'PROTOCOL.json')['primary']},main_K0P_corner_recounts={a:sum(v['corner_recount_counts'].get(a,0) for v in mainval) for a in ['K0P_F1L','K0P_FSL','K0P_F1L_NULL','K0P_FSL_NULL']},whole_rows_and_nulls_checked=True,cap_hits=0))
 geom=support_summary('main');rg=support_summary('report') if alloc['report_n'] else {};geom.update(rg)
 assert geom['K0P_F1L/all']['keys']==alloc['n']
 if alloc['report_n']:assert geom['K0PC_F1L/all']['keys']==alloc['report_n']
 write(D/'MAIN_GAPS.json',{a:dict(n=g['n'],gaps_2_12=g['gaps_2_12'],Eye_midrank=g['Eye_midrank']['gaps'],corner_gap_Eye_midrank=g['CMm5_corners']['Eye_midrank']['gaps']) for a,g in zz['main']['groups'].items()})
 hist={}
 for a,g in zz['main']['groups'].items():
  full={}
  for key,count in g['CMm5_corners']['whole_histogram_counts'].items():
   h=json.loads(key);h['1']=1027-sum(int(size)*number for size,number in h.items());full[canonical(h)]=count
  hist[a]=dict(corners=g['CMm5_corners']['n'],whole_histograms_including_singletons=full,Eye_midrank=g['CMm5_corners']['Eye_midrank'])
 write(D/'MAIN_CORNER_HISTOGRAMS.json',hist)
 write(D/'SUPPORT_SUMMARY.json',geom);write(D/'EMPTY_REBUILD.json',dict(passed=True,stages=rebuilt));write(D/'FINAL_LABEL.json',zz['main']['result'])
 text=note(zz['main'],zz.get('report'),geom,validation,rebuilt);(ROOT/'notes/K0_LAWFUL_SUPPORT_PARITY_20261102.md').write_text(text)
 ledger(zz['main']['result']['label'],zz['main']['result']['primitives']['K'],zz['main'])
 checkpoint('close_complete',label=zz['main']['result']['label'],table_rebuild=True)
if __name__=='__main__':main()
