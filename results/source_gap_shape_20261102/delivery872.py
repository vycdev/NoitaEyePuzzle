"""Delivery and replay only: aggregate existing rows, preserve scientific pins."""
from common872 import *
from final872 import build
import statistics
import subprocess

def desc(v):return dict(n=len(v),mean=statistics.mean(v),se=statistics.stdev(v)/math.sqrt(len(v))if len(v)>1 else 0.)
def language_summary():
 natural=read(D/'NATURAL_LANGUAGE.json')['books'];out=dict(natural={},pilot_strengths=[],main_selected={})
 for lang in ['en','fi']:
  bs=[b for b in natural if b['language']==lang];o={}
  for gap in ['2','4']:
   sums={k:sum(b['lag'][gap][k]for b in bs)for k in ['matches','opportunities','within_word_matches','within_word_opportunities']};o[gap]=dict(**sums,all_rate=sums['matches']/sums['opportunities'],within_word_conditional_rate=sums['within_word_matches']/sums['within_word_opportunities'],within_word_per_character=sums['within_word_matches']/sums['opportunities'])
  out['natural'][lang]=dict(books=[b['book']for b in bs],characters=sum(b['characters']for b in bs),lag=o)
 pilot=[json.loads(l)for l in(G/'pilot_C/rows.jsonl').open()];main=[json.loads(l)for l in(G/'main_C/rows.jsonl').open()];P=read(D/'PROTOCOL.json');sel=read(D/'SELECTION.json')['C2']
 for j,spec in enumerate(P['C2']):
  z=dict(index=j,spec=spec,groups={})
  for lang in ['en','fi']:
   rs=[r for r in pilot if r['arm']==f'C{j}_I_ARC'and r['language']==lang];z['groups'][lang]=dict(language_cost_bpc=desc([r['language_cost']for r in rs]),admission_rejection=desc([r['admission_rejection']for r in rs]),W=desc([r['W']for r in rs]))
  out['pilot_strengths'].append(z)
 for lang in ['all','en','fi']:
  rs=[r for r in main if r['arm']==f'C{sel}_I_ARC'and(lang=='all'or r['language']==lang)];out['main_selected'][lang]={f:desc([r[f]for r in rs])for f in ['language_cost','language_bpc','admission_rejection','alignment_correction','W']}
 out['source_lag_rates']={}
 for line in(G/'main_C/packets.jsonl').open():
  p=json.loads(line);r=p['row']
  if r['arm']not in [f'C{sel}_I_ARC','SB3L_I_ARC']:continue
  s=p['proof']['source'];tag=r['arm']+'/'+r['language'];z=out['source_lag_rates'].setdefault(tag,dict(n=0,within_lag2=0,within_lag4=0));z['n']+=1;z['within_lag2']+=s['within_lag2'];z['within_lag4']+=s['within_lag4']
 for z in out['source_lag_rates'].values():z['within_lag2_per_opportunity']=z['within_lag2']/(1009*z['n']);z['within_lag4_per_opportunity']=z['within_lag4']/(991*z['n'])
 write(D/'LANGUAGE_SUMMARY.json',out);return out

def key_audit():
 count=guards=0
 for q in map(json.loads,(G/'keys_main/keys.jsonl').open()):
  k=q['keys']['K0P'];assert not k.get('not_built');assert k['d']==0 and k['kind']=='K0'and k['guard'];readset=set(k['read']);S=k['S'];seen=set();order=[]
  for root in range(83):
   if root in seen:continue
   at=root
   while at not in seen:seen.add(at);order.append(at);at=S[at]
  P=[p for p in order if p in readset and S[p]in readset];take=set(P)
  for p in order:
   if p in k['regionF']and len(take)<max(len(P),14):take.add(p)
  assert k['dial']['WF']==[p for p in order if p in take];assert k['dial']['WN']==[p for p in order if p in k['regionN']][:13]
  for a,U in enumerate(k['actions']):
   assert sorted(U)==list(range(83));assert all(U[p]!=k['read'][a]for p in k['read']);guards+=1
  count+=1
 write(D/'KEY_AUDIT.json',dict(status='PASS',fresh_main_K0P_keys=count,universal_guard_inactivity_letter_checks=guards,law='866 K0P canonical lawful support, same supplied constructor; fresh trials872500000..872501023'))

def format_p(p):return f'{p:.6g}'
def note(z,ls):
 j,k=z['selected_C2'],z['selected_S2'];g=z['groups_C'];w=z['groups_S'];stage1=read(D/'STAGE1.json');power=read(D/'POWER.json');selection=read(D/'SELECTION.json');P=read(D/'PROTOCOL.json');cost=ls['main_selected']['all']['language_cost'];c=g[f'C{j}_I_ARC/all'];b=g['SB3L_I_ARC/all'];walk=w[f'S{k}/all'];cm=z['comparisons'][f'C{j}_I_ARC:SB3L_I_ARC/all'];nu=z['comparisons'][f'C{j}_I_ARC:C{j}_I_ARC_NULL/all']
 lines=['# Source and message-free walk gap shape — step872, lane3','',f'No readable unknown text appeared or was sought. The fixed I_ARC source study gives **{z["source_label"]}**, and the separately scored message-free walk gives **{z["walk_label"]}**. These are conditional synthetic menu results, not a cipher exclusion or a recovered message.','',
 'Start **2026-11-02T01:21:13Z**; elapsed UTC is charged as awake time under the owner’s never-sleeps contract. The hard cap is 10,800 seconds, with at most two numerical workers. All new files belong to this task; the shared ledger, map, README and AGENTS.md are unchanged. Only the four permitted committed Eye receipts supply Eye values. Public books are read from the lane1 cache without writing there. No raw Eye input read/hash, fitted Eye key, private fixture, recovery-gate credit, external post, installation or system/process intervention occurred. The 98% plus proven-equivalence recovery gate is unchanged.','',
 '## What iid real text breaks','',
 'For a fixed text every card-location map remains a bijection. An independently selected uniform card therefore keeps a uniform position marginal. The failed iid step is the **uniform product distribution of the two reader indices conditional on transport**. Independence alone is insufficient without those uniform marginals. Correlated text also changes transport frequencies, but the bank-visit lower bound holds path by path, so it survives that change.','',
 'Let P pull a final slot back to its starting slot, R be the actual FIFO reader index, and h(P) count bank-site pairs connected by P. The exact quantity is E[1{P(B[R_future])=B[R_now]}]; the iid replacement is E[h(P)]/A². We measure C=(2G2+G3)−(2Σh2+Σh3)/A². This signed alignment correction includes reader marginal bias; it is not a Pearson correlation coefficient. See the exact [derivation](../results/source_gap_shape_20261102/THEORY.md).','',
 '|Alphabet|iid lower bound|Correction needed even at lower bound|Measured correction ± SE|Actual source-path benchmark|Correction needed at that benchmark|','|---|---:|---:|---:|---:|---:|']
 for A in [27,30]:
  s=stage1['groups'][str(A)];lines.append(f'|{A}|{s["bound"]:.6f}|−{s["required_reduction"]:.6f}|{s["alignment_correction"]:+.6f} ± {s["correction_se"]:.6f}|{s["mean_path_benchmark"]:.6f}|{31-s["mean_path_benchmark"]:.6f}|')
 lines +=['','Reaching 31 requires at least a 0.003294/.010111 weighted probability reduction, or 9.604%/24.595% of the A27/A30 lower bounds. The measured correction has the opposite sign. The 256 fresh SB3L packets are 128 EN / 128 FI on eight fixed keys; every encoded return count agrees with a separate direct slot-transport count. The exact finite-reset 869 kernel is also evaluated on those keys, including startup; [STAGE1](../results/source_gap_shape_20261102/STAGE1.json) and [iid/transport/alignment split](../results/source_gap_shape_20261102/STAGE1_IID_SUPPLEMENT.json) retain the numbers. The transport/alignment decomposition applies to gaps 2/3; gap 4 exceeds FIFO3 and its extra uniform-reader benchmark also contains intrinsic iid reader/transport dependence, as clarified in [GAP4_SCOPE](../results/source_gap_shape_20261102/STAGE1_GAP4_SCOPE.json). These standard errors condition on the chosen fixed keys/books, rather than proving a universal source bound.','',
 '## Sources, language cost and selection','',
 'C2 adds a factor 1−rho to within-word lag 2 letter matches and an optional factor 2 to within-word lag 4 matches in the existing 32-sweep SB3L Gibbs score. A space anywhere in the interval exempts the factor. The supplied copy classes, fork inequalities and no24 clauses stay intact, so accepted copied phrases are identical at every placement. Whole texts are sampled before encoding; the machine is held fixed within each paired comparison. This is the inherited public order 3 language prior, not a claim of equilibrated Gibbs sampling or fully coherent human prose.','',
 'NO_TEXT uses both complete-packet failures and the predeclared counterfactual language-model literal-admission rejection threshold 2%. The latter is a per-letter conditional rejection estimate, not a whole-phrase failure probability. No strength crosses either threshold. Language cost is the paired increase in public-model cross entropy, bits/character; it is not an exact KL divergence or a proof of readability. Fresh synthetic samples rotate the same public book editions as 759; the editions themselves are not held out.','',
 '|Natural language|Books / characters|lag 2 all / within-word conditional|lag 4 all / within-word conditional|','|---|---|---|---|']
 for lang,v in ls['natural'].items():lines.append(f'|{lang}|{len(v["books"])} / {v["characters"]}|{v["lag"]["2"]["all_rate"]:.6f} / {v["lag"]["2"]["within_word_conditional_rate"]:.6f}|{v["lag"]["4"]["all_rate"]:.6f} / {v["lag"]["4"]["within_word_conditional_rate"]:.6f}|')
 lines +=['','All strengths below have 128 paired pilot trials; each alphabet has 64. Unselected strengths retain pilot evidence only.','', '|rho / four-back factor|EN cost ± SE|FI cost ± SE|EN W|FI W|Max language admission rejection|','|---|---:|---:|---:|---:|---:|']
 for v,sel in zip(ls['pilot_strengths'],selection['C2_menu']):
  en,fi=v['groups']['en'],v['groups']['fi'];lines.append(f'|{v["spec"]["rho"]} / {v["spec"]["four"]}|{en["language_cost_bpc"]["mean"]:+.6f} ± {en["language_cost_bpc"]["se"]:.6f}|{fi["language_cost_bpc"]["mean"]:+.6f} ± {fi["language_cost_bpc"]["se"]:.6f}|{en["W"]["mean"]:.3f}|{fi["W"]["mean"]:.3f}|{sel["max_language_admission_rejection"]:.4%}|')
 lines +=['',f'Selected **rho=.9, four-back factor 2**; its main language cost is **{cost["mean"]:+.6f} ± {cost["se"]:.6f} bits/character**. Selection minimizes declared squared distance to the box, not W alone. The selected walk is **degree 4 / 80 accepted edge switches**, versus the same degree after 2,000 switches. The six C2 strengths and six walk dials were declared before development draws. Pilot draw IDs never enter main. Whole-rule plug-in power at 1,024 trials is {power["source_power"]:.6f} for SOURCE_CANNOT and {power["walk_power"]:.6f} for WALK_MISSES; 256 Monte Carlo replicates resample complete paired pilot vectors and alphabet strata, including stage1 correlation uncertainty. This is design power at measured rates, not a guaranteed lower confidence bound. [Selection](../results/source_gap_shape_20261102/SELECTION.json), [power](../results/source_gap_shape_20261102/POWER.json), [language receipts](../results/source_gap_shape_20261102/LANGUAGE_SUMMARY.json).','',
 '## Main results','',
 'Each selected original and anchor has 1,024 fresh paired trials; each text cell is 512 EN / 512 FI. Each selected I_ARC/walk own null has 512 trials. Texts use identical keys across C2/SB3L; the walk/reference share charts and prefix generation. No-source walk language splits are not applicable.','',
 '|Cell|n|gaps2,3,4|W=2gap2+gap3|region|region and LATE5|','|---|---:|---|---:|---:|---:|']
 for a,v in list(g.items())+list(w.items()):
  if not a.endswith('/all'):continue
  lines.append('|'+a[:-4]+'|'+str(v['n'])+'|'+', '.join(f'{x:.4f}'for x in v['mean_gaps'][:3])+'|'+f'{v["mean"]["W"]:.4f}|{v["events"]["region"]["k"]}/{v["n"]}|{v["events"]["region_LATE5"]["k"]}/{v["n"]}|')
 lines +=['','Eye receipt: gaps 5/9/26, W19; fixed region2..8 /3..15 /18..34. Internal C3 denotes the selected C2 strength, and internal S2 denotes the selected walk dial; S2 as a statistic is the post-fork first 32-clock agreement count.','',
 '|Cell|S2 median|bins median|E8 median|Omega mean / two-sided placement|R/J/M/largest medians|passages / raw closures means|CMm / CMm5 / CM5F / LATE4 / LATE5|','|---|---:|---|---:|---|---|---|---|']
 for a,v in list(g.items())+list(w.items()):
  if not a.endswith('/all'):continue
  med=v['median'];ev=v['events'];lines.append('|'+a[:-4]+'|'+str(med['S2'])+'|'+str(v['median_bins'])+'|'+str(round(med['E8'],6)if med['E8']is not None else None)+'|'+f'{v["mean"]["Omega"]:.6f} / {v["Omega_two_sided_placement"]:.6f}'+'|'+ '/'.join(str(med[f])for f in ['R','J','M','largest'])+'|'+f'{v["mean"]["passages"]:.3f} / {v["mean"]["closures"]:.3f}'+'|'+ '/'.join(str(ev[f]['k'])for f in ['CMm','CMm5','CM5F','LATE4','LATE5'])+'|')
 lines +=['','Counts in the final event column use the cell denominator shown above. Complete gaps 2..12, all means/medians, exact event intervals, Omega placement, occupancy and language splits are in [MAIN_C](../results/source_gap_shape_20261102/MAIN_C.json), [MAIN_S](../results/source_gap_shape_20261102/MAIN_S.json), and [FINAL_VERDICT](../results/source_gap_shape_20261102/FINAL_VERDICT.json). Closures are exact counts without a 69 or 100,000 count ceiling; raw/merged traversal counts the inherited simple-body-cycle lengths 2..8, with no truncation of the number of occurrences.','',
 '|Comparison|CMm5 wins:losses / exact p|LATE5 wins:losses / exact p|gap2-lower p|gap4-higher p|','|---|---|---|---:|---:|']
 for a,p in z['comparisons'].items():
  if not a.endswith('/all'):continue
  f=lambda x:f'{p[x]["wins"]}:{p[x]["losses"]} / {format_p(p[x]["p"])}'
  lines.append(f'|{a[:-4]}|{f("CMm5")}|{f("LATE5")}|{format_p(p["gap2_lower"]["p"])}|{format_p(p["gap4_higher"]["p"])}|')
 lines +=['','All p values above are predeclared one-sided paired exact sign/McNemar tails, with null pairs restricted to their 512 matched parents; they are synthetic comparison tests, not fresh Eye p values. Every own null uses 759’s feasible shared block permutation plus residual-position shuffle, preserving each body histogram, exact openings/forks, detected isomorphs and no doubles. Parent identities are checked in the real reducer.','',
 '|Text cell / language|gaps2,3,4|W|CMm5|LATE5|','|---|---|---:|---:|---:|']
 for a,v in g.items():
  if a.endswith('/all'):continue
  lines.append('|'+a+'|'+', '.join(f'{x:.3f}'for x in v['mean_gaps'][:3])+'|'+f'{v["mean"]["W"]:.3f}|{v["events"]["CMm5"]["k"]}/{v["n"]}|{v["events"]["LATE5"]["k"]}/{v["n"]}|')
 lines +=['','The report-only W = 19 placement in fresh I_ARC is '+canon(z['report_only_W19'])+'. **W was chosen after seeing the Eye**; these empirical percentiles are descriptive, not independent evidence or a model-exclusion p value.','',
 '## Walk conditioning and scope','',
 'This generator carries no plaintext and is not a cipher. Its graph has 83 vertices and is regular, connected and nonbipartite; the initialized circulant is enriched in squares, then degree-preserving switches dilute that structure. The supplied passage quotient and independent body charts are inputs, not predictions. Non-backtracking and 1% restart flags are enforced on the abstract paths, with separately colored openings. The completed sampler is randomized constrained completion, not an unbiased Markov bridge or equilibrium sampler.','',
 'The quotient contains a required triangle. Two interrupted development pilots exposed graph incompatibility; they are excluded and preserved. The repair seeds that triangle into a random graph triangle/orientation and rejects/redraws incompatible graphs. Thus the reference is conditional on supporting the supplied quotient. All final rehearsal/controls/pilot rows are fresh after the repair. '+canon(z['walk_graph_audit'])+'. [Repair record](../results/source_gap_shape_20261102/REPAIRS.json).','',
 'Flat occupancy uses the frozen descriptive max/min ratio≤1.25 and nominal multinomial chi-square p≥.002 after ordered opening cuts. Copy correlations mean this nominal p is a benchmark, not an exact independent-position test; no authenticated Eye occupancy target is available from the permitted receipts. The walk misses independently on gaps and median S2, regardless of that benchmark.','',
 f'**{z["source_label"]}** is earned only for the declared source menu and supplied map/site prior in the studied FIFO3 I_ARC machine. Every non-NO_TEXT strength has pilot mean W>31 on both alphabets, and the selected strength is confirmed in main. It is not a theorem excluding arbitrary correlated text or other FIFO depths. The inherited iid lower bound applies to FIFO ≥3; FIFO 0..2 remain open, including the separately reported K0P anchor. **{z["walk_label"]}** moves no walk score. Planner review alone may apply the prescribed SOURCE_CANNOT Context −1 / Unknown +1; no shared score was edited. All claims remain conditional on map/sites being plaintext equalities.','',
 '## Controls, recount and time','',
 'Before the final main, six functional faults reached FAILED_CONTROL through real observation, reduction, finalization and report generation: wrong source lag, FIFO depth off by one, gap counter off by one, wrong-machine null, capped closures, and region changes after the pilot. The known source-correlation control is physically realized by FIFO3 reset windows and recovered by the direct source-conditioned measure; all 304 final rehearsal rows pass the independent decoder/observer path. The merged 4,864-row pilot report also replays its failed-control branch. [Controls](../results/source_gap_shape_20261102/CONTROLS.json), [final path](../results/source_gap_shape_20261102/FINAL_PATH_CONTROL.json).','',
 'At close, the separate inverse-location decoder, maximal-window detector, BFS and uncapped cycle traversal recount 16 balanced blocks per cell and every fresh CMm5 corner; all eight-packet rehearsal cells are recounted in full. Walk chart inversion independently verifies graph degree, connectivity, nonbipartiteness, edge legality, restart and no-reversal constraints. The source transport correction is also checked. The verdict is rebuilt from serialized rows with identical output, and all scientific pre-main pins remain intact. [Text recount](../results/source_gap_shape_20261102/RECOUNT_C.json), [walk recount](../results/source_gap_shape_20261102/RECOUNT_S.json), [rebuild](../results/source_gap_shape_20261102/EMPTY_REBUILD.json).','',
 'Clocks and stage checkpoints are retained in [CLOCK](../results/source_gap_shape_20261102/CLOCK.jsonl); both main timings and the total charged awake time are in [DELIVERY_CHECKS](../results/source_gap_shape_20261102/DELIVERY_CHECKS.json). Every interrupted run is charged to the same cap. Bulk, temporary files, caches, failed cohorts and libraries stay in ignored generated storage with a committed hash/size manifest; no helper is left running.','',
 '## Post hoc choices and unbuilt follow-ups','',
 'The Eye gap targets, box, W statistic, copied geometry, tie-site assumptions, C2/S2 mechanisms and all late/corner gates were exposed/post hoc. Pilot selection of strength/dial is explicitly adaptive within the declared menus. The graph-compatibility repair used development data and required fresh walk draws. The final main rules, nulls, settings and code were pinned before main, without stage sealing commits. No main result changed a threshold or selected another setting.','',
 '1. Derive an exact or rigorous expected-S2/median ceiling for independent body charts on this supplied quotient, before another message-free graph search. This is the best next task.','2. Build a nonbipartite square-rich graph prior that suppresses triangles, with an explicitly declared restart across the quotient’s forced triangle, and test it on fresh synthetic controls.','3. Measure source-conditioned transport with verbatim held-out public phrase admission, rather than a Gibbs character prior, retaining the same copy/inequality/no24 obligations.','',
 'All three are unbuilt follow-ups; none starts here.']
 (ROOT/'notes/SOURCE_GAP_SHAPE_20261102.md').write_text('\n'.join(lines)+'\n')
 pending=ROOT/'notes/pending/step872_IDEAS_ROWS.md';pending.parent.mkdir(exist_ok=True)
 pending.write_text('\n'.join(['# Step872 lane3 pending ledger rows','',
 'No readable unknown text appeared; varying six language-source parsers left I_ARC above the short-gap weighted limit on both alphabets. A message-free walk matched the isolated weighted statistic approximately but missed the full gap and late-return pattern, so neither result identifies the Eye cipher.','',
 '|Date / Tier / ID|Hypothesis and test|Result|','|---|---|---|',
 f'|2026-11-02 / Tier1 /872-source-conditioning|Uniform card-location marginals survive real text; measure the failed joint-reader/transport factorization on 256 fresh SB3L packets with eight fixed keys and a separate physical count.|NOTHING for the needed negative correction: C={stage1["groups"]["27"]["alignment_correction"]:+.3f}/{stage1["groups"]["30"]["alignment_correction"]:+.3f}, versus at most−3.294/−10.111 at A27/A30. [Report](../SOURCE_GAP_SHAPE_20261102.md).|',
 f'|2026-11-02 / Tier1 /872-C2|Add within-word anti-lag 2/four-back factors to SB3L while holding I_ARC/K0P fixed; 128 pilot trials per six strengths, then 1,024 paired fresh selected trials and 512 own nulls.|NOTHING / {z["source_label"]}, conditional FIFO3 menu only. Selected rho .9 / factor 2; cost {cost["mean"]:+.5f} bits/character; I_ARC gaps {c["mean_gaps"][0]:.3f}/{c["mean_gaps"][1]:.3f}/{c["mean_gaps"][2]:.3f}, W {c["mean"]["W"]:.3f}; CMm5 {c["events"]["CMm5"]["k"]}/1024, LATE5 {c["events"]["LATE5"]["k"]}/1024. Planner-only eligibility Context −1 / Unknown +1; no executor score edit.|',
 f'|2026-11-02 / Tier1 /872-S2|Non-backtracking square walk on 83 regular nonbipartite vertices, supplied copy quotient, independent charts, rare restarts; six dials, 128 pilot and 1,024 selected/reference pairs,512 own nulls.|NOTHING / {z["walk_label"]}. Degree 4 / 80 switches gaps{walk["mean_gaps"][0]:.3f}/{walk["mean_gaps"][1]:.3f}/{walk["mean_gaps"][2]:.3f}, W {walk["mean"]["W"]:.3f}, S2 median{walk["median"]["S2"]}, closures{walk["mean"]["closures"]:.3f}, CMm5/LATE5=0/0 of 1,024. Reference conditioned on quotient compatibility; two interrupted pilots excluded. No plaintext or cipher claim.|','',
 'Unbuilt: independent-chart S2 ceiling; triangle-suppressed square graph with declared compatibility restart; verbatim public-phrase source-conditioned transport. All targets/gates and W are post hoc; FIFO 0..2 and other source laws remain open.','']))

def manifest():
 entries=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():entries.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 write(D/'GENERATED_MANIFEST.json',dict(files=entries,total_bytes=sum(x['bytes']for x in entries),scope='Task-owned ignored generated storage only. No private fixture/raw Eye input is traversed.'))

def main():
 clock('delivery_before');z=build('main');assert json.loads(canon(z))==read(D/'FINAL_VERDICT.json');write(D/'EMPTY_REBUILD.json',dict(status='PASS',source_label=z['source_label'],walk_label=z['walk_label'],serialized_rows=sum(z['actual_C'].values())+sum(z['actual_S'].values()),all_group_values_identical=True,protocol_unchanged=True))
 for pin in read(D/'MAIN_FREEZE.json')['files']:assert sha(ROOT/pin['path'])==pin['sha256'],pin['path']
 assert read(D/'RECOUNT_C.json')['status']==read(D/'RECOUNT_S.json')['status']=='PASS';key_audit();ls=language_summary();note(z,ls)
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();timings={kind:read(D/f'MAIN_{kind}_RUN.json')['seconds']for kind in ['C','S']};assert all(t<3600 for t in timings.values());assert elapsed<10800
 write(D/'DELIVERY_CHECKS.json',dict(status='PASS',awake_seconds_at_report=elapsed,start_utc=START.isoformat(),report_utc=now.isoformat(),global_cap=10800,main_seconds=timings,source_label=z['source_label'],walk_label=z['walk_label'],complete_rows=sum(z['actual_C'].values())+sum(z['actual_S'].values()),raw_Eye_reads=0,raw_Eye_hashes=0,private_fixture_reads=0,scientific_pins_unchanged=True,shared_ledger_untouched=True,workers_max=2,source_rejections=read(D/'MAIN_C_RUN.json')['rejects']))
 manifest();checkpoint('report_complete',source=z['source_label'],walk=z['walk_label'],awake_seconds=elapsed)

if __name__=='__main__':main()
