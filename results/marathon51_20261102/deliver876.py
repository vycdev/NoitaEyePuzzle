"""Rows-derived human report, pending rows and compact authentication receipts."""
from common876 import *
from pipeline876 import render
import platform,subprocess
def fraction(e):return f"{e['k']}/{e['n']} ({e['rate']:.2%})"if e else'NA'
def distribution(z):
 if not z['n']:return'NA'
 q=z['quantiles'];return f"{z['mean']:.3f} [{q[1]:.3f}, {q[3]:.3f}, {q[5]:.3f}]"
def run():
 clock('stage3_close_before')
 A=read(D/'MAIN_A.json');B=read(D/'MAIN_B.json');PA=read(D/'PILOT_A.json');PB=read(D/'PILOT_B.json');ref=read(D/'REFERENCE.json');v=read(D/'VALIDATION.json')
 assert v['status']=='PASS'and PA['pilot_pass']and PB['pilot_pass']
 assert A['complete']and B['complete']and A['controls_ok']and B['controls_ok']
 assert read(D/'EYE_COMPARATOR.json')['status']=='PASS'
 assert read(D/'NULL_CONTROL_SUPPLEMENT.json')['status']=='PASS'
 groups={'I_ARC':ref['summary'],'QUOTA':A['groups']['QUOTA'],'QUOTA_NULL':A['groups']['QUOTA_NULL'],'TRACKER':B['groups']['TRACKER'],'TRACKER_NULL':B['groups']['TRACKER_NULL']}
 for f,digest in read(D/'PRE_MAIN_PINS.json').items():assert sha(D/f)==digest,('scientific source changed after freeze',f)
 checkpoint('stage3_complete',main_packets=2048,null_packets=1024,both_pilots_pass=True,cadence_eligible=True)
 clock('stage4_before');write(D/'LITERAL.json',read(D/'PROTOCOL.json')['literal']);checkpoint('stage4_complete',literal_trials=0,reason='No fixed natural key qualifies')
 lines=['# Marathon 51: generators judged one packet at a time','',
 'No readable unknown Eye text appeared. Both SITE_FREE screens completed their 128-packet pilots, 1,024 fresh main packets and 512 own nulls, so this marathon qualifies for the review cadence. Neither generates a JOINT51 hit; Unknown, Context and Letter-dependent each move **0**. No fitted method ran on the eyes, no raw Eye input was read or hashed, and the owner recovery gate was unused.','',
 'There are **13 ranked proposals, seven scoped NEW and six extensions/covered**. One executor reasoned as the five requested personas, with no agents. The change-ringing persona acknowledged existing M8B/M24/M29 coverage and moved on. The catalogue records the nearest prior, numerical single-packet forecast, rank, novelty limit and UNSTARTED status for every unrun idea. [Catalogue](../results/marathon51_20261102/PROPOSALS.md); [lane-owned Tier1 rows](pending/step876_IDEAS_ROWS.md).','',
 'The fact list, gap box and JOINT51 card are all **post hoc to the exposed Eye**. The model constants and pilot discriminants were fixed before pilots, but their selection was informed by those exposed targets. A box/card hit is a screen result, not a priced test, family exclusion, plaintext discovery, independent cipher SIGNAL or key-recovery credit.','',
 '## Construction and pilot gates','',
 'QUOTA is a message-free human-placement model. Each face has a usage count; normal placement takes the least-used of four legal sampled faces, with uniform ties. Two-back memory slips have probability 1/192 when legal, while four-back motor echoes occupy four other outcomes of the same draw when legal. All other placement excludes the last two faces. This is a finite causal random algorithm, with no stationary-distribution claim. It can never yield plaintext.','',
 'TRACKER encodes messages from eight contiguous public-book 32-character patterns using four phase charts and independently drawn pattern order lists. Each pattern occurrence has four alphabet transpositions, one per channel. Before reading, the active chart excludes the previous face; the rank decoder separately undoes that exclusion and the transposition. All 1,152 pilot/main parent packets decode exactly with their supplied keys, including the 1,027-character main packets. The decoded source snippets are planted public input, not recovered unknown text. These random charts, transpositions and schedules are not fixed natural keys.','',
 'Both factories produce nine 256-tick streams **without receiving body lengths**. Only the observer crops them to the published lengths. Neither receives an Eye site, position, opening tree, passage, offset, return table, map or mask. The tracker reads public text only; the quota factory reads no corpus. All main inputs record runtime provenance. Four-channel and 32-note design choices are exposed-target-informed constants, not inferred Eye sites. Observer cuts, opening trimming and the five historical named-map exceptions belong solely to the pinned measurement definitions. Neither factory predicts the published opening geometry.','',
 'The pilot rule was fixed as a difference in the share of individual packets: gap2<=8 for QUOTA, S2<=40 for TRACKER, each greater than rebuilt I_ARC at one-sided Fisher p<.002. Planned-size power uses 2,048 binomial cohort replicates at 1,024 versus 1,024 under the measured pilot proportions; the lower exact 95% bound must reach .80. This is conditional plug-in ability to separate the specified priors, not power to classify one Eye packet. Both screens pass; no fallback was used. [Protocol](../results/marathon51_20261102/PROTOCOL.json).','',
 '|Screen|pilot event|generator / I_ARC|one-sided p|planned-size detections; lower95|','|---|---|---|---:|---|']
 for z,a in [(PA,'QUOTA'),(PB,'TRACKER')]:
  c=z['comparisons']['pilot'];ev=c['event'];x=z['groups'][a]['events'][ev];y=z['groups']['I_ARC_873']['events'][ev];power=c['power']
  lines.append(f"|{a}|{ev}|{fraction(x)} / {fraction(y)}|{c['p']:.6g}|{power['k']}/{power['n']}; {power['exact95'][0]:.6f}|")
 lines+=['','## Single-packet outcomes','',
 'JOINT51 requires gap2 in 2..8, gap3 in 3..15, gap4 in 18..34, S2 in 45..95 and pinned 787 LATE5. LATE5 itself requires that S2 band and raw bins <=6, >=8, <=24, >=28, <=24. Exact raw closures do **not** gate JOINT51. The Eye is one exposed packet: gaps2/3/4=5/9/26, S2=66 and bins4/11/17/34/17, so it satisfies LATE5 and JOINT51.','',
 f"Recounting the rebuilt 873 I_ARC reference gives **{ref['JOINT51']}/1024 JOINT51**, not the approximately 0.5% forecast based on 872's different cohort. Its LATE5 rate is {ref['LATE5']}/1024 and CMm5 is {ref['CMm5']}/1024. The cohorts are not pooled. [Reference receipt](../results/marathon51_20261102/REFERENCE.json).",'']
 lines+=render(A).strip().splitlines()+['']+render(B).strip().splitlines()
 lines+=['','Every entry above is a share of whole packets. The own-null counts use 512 fresh residual shuffles of the first 512 main parents; for TRACKER this is 256 EN/256 FI. Each main is 512 EN/512 FI where language applies, rotating the three English/six Finnish books. QUOTA has no language or plaintext alphabet: it uses 83 output faces throughout.','',
 'The planner rule requires SITE_FREE JOINT51>=5%, at least ten times I_ARC, and above the own null at fresh one-sided Fisher p<.002. Both main rates are zero, so each own-null comparison has p=1 and neither changes any weight. The lower gap2 share or higher gap4 share alone cannot earn points.','',
 '## Gap distributions and inclusive Eye tails','',
 'Cells show **mean [2.5%, median, 97.5%]**. Full min/quartile/max quantiles and exact 95% event intervals are in MAIN_A/MAIN_B/REFERENCE JSON. Synthetic means are not substituted for one-packet tail probabilities.','',
 '|Gap|Eye|I_ARC|QUOTA|QUOTA null|TRACKER|TRACKER null|','|---|---:|---|---|---|---|---|']
 for q,g in enumerate(range(2,13)):
  lines.append('|'+str(g)+'|'+str(groups['I_ARC']['gaps'][q]['Eye'])+'|'+'|'.join(distribution(z['gaps'][q])for z in groups.values())+'|')
 lines+=['','For every gap, each cell below gives **<=Eye ; >=Eye**. Both inclusive tails are printed to avoid choosing a direction after seeing these cohorts.','',
 '|Gap|Eye|I_ARC|QUOTA|QUOTA null|TRACKER|TRACKER null|','|---|---:|---|---|---|---|---|']
 for q,g in enumerate(range(2,13)):
  lines.append('|'+str(g)+'|'+str(groups['I_ARC']['gaps'][q]['Eye'])+'|'+'|'.join(fraction(z['gaps'][q]['le'])+' ; '+fraction(z['gaps'][q]['ge'])for z in groups.values())+'|')
 lines+=['','## Other pinned facts','',
 'The same distribution and two-tail convention applies to the full requested scalar and raw-bin census. E8 is the first two raw bins divided by S2. Omega is odd-gap mass in gaps2..12 divided by all gap2..12 mass. R is constrained positions, J nontrivial position classes, M strictly-overlap-merged windows. Closures count exact positional simple cycles of at most eight edges under the pinned definition; there is no saturation at 69 or any other counter cap. A value above 69 is a comparison, not a miss or target.','',
 '|Metric|Eye|I_ARC|QUOTA|QUOTA null|TRACKER|TRACKER null|','|---|---:|---|---|---|---|---|']
 for key in groups['I_ARC']['scalars']:
  target=groups['I_ARC']['scalars'][key]['Eye'];lines.append('|'+key+'|'+f'{target:.6g}'+'|'+'|'.join(distribution(z['scalars'][key])for z in groups.values())+'|')
 for q,target in enumerate([4,11,17,34,17]):lines.append('|bin'+str(q+1)+'|'+str(target)+'|'+'|'.join(distribution(z['bins'][q])for z in groups.values())+'|')
 lines+=['','Inclusive single-packet tails, **<=Eye ; >=Eye**:','','|Metric|I_ARC|QUOTA|QUOTA null|TRACKER|TRACKER null|','|---|---|---|---|---|---|']
 for key in groups['I_ARC']['scalars']:
  lines.append('|'+key+'|'+'|'.join(fraction(z['scalars'][key]['le'])+' ; '+fraction(z['scalars'][key]['ge'])for z in groups.values())+'|')
 for q in range(5):lines.append('|bin'+str(q+1)+'|'+'|'.join(fraction(z['bins'][q]['le'])+' ; '+fraction(z['bins'][q]['ge'])for z in groups.values())+'|')
 lines+=['','|Event / exposed Eye property|I_ARC|QUOTA|QUOTA null|TRACKER|TRACKER null|','|---|---|---|---|---|---|']
 for key,label in [('CMm5','CMm5 synthetic full card; Eye algebra not recomputed'),('LATE5','LATE5: yes'),('JOINT51','JOINT51: yes'),('all_confined','Every nonempty map class confined to one of {0,1,2}/{4,6,7,8}: yes'),('W2W3_unused','W2 and W3 absent from map classes: yes'),('mask49','Exact E1/W1 first49 mask: yes'),('no_doubles','No adjacent doubles: yes'),('flat_benchmark','Descriptive all83 / nominal chi-square benchmark')]:
  lines.append('|'+label+'|'+'|'.join(fraction(z['events'][key])for z in groups.values())+'|')
 lines+=['','The allowed receipts independently authenticate the gap vector, raw bins, S2, E8, Omega, R/J/M/largest, exact closures, confinement, unused W2/W3 and the LATE5/JOINT51 Eye outcomes. No ciphertext labels were needed. [Comparator provenance](../results/marathon51_20261102/EYE_COMPARATOR.json). The Eye map-algebra gates in full CMm5 are not recomputed from metadata-only inputs; its synthetic event rates are still reported.','',
 'Empty repeat maps do not receive the all-confined event. W2/W3 unused alone can be vacuous, so R/J/M and confinement are shown beside it. Near-flat occupancy is reported as all83 present and nominal multinomial chi-square p>=.002 after opening trimming. No exact Eye occupancy vector is available from the allowed receipts, so this descriptive benchmark is not passed off as an inclusive Eye tail. The sources have dependencies, so its nominal p is not a calibrated family test.','',
 'E/W correlations use tied-midrank Spearman across pooled label counts, with full, opening-trimmed and opening-plus-detected-repeat-trimmed views. Thresholds .276/.088/-.025 are the rounded exposed task values; the four allowed receipts do not include the exact three scalars. We report tails at those rounded supplied thresholds, without claiming to have recomputed the Eye. All extra trims are observer-only.','',
 '|E/W view / rounded Eye|I_ARC|QUOTA|QUOTA null|TRACKER|TRACKER null|','|---|---|---|---|---|---|']
 for q,target in enumerate([.276,.088,-.025]):lines.append('|'+['full','openings removed','openings and repeats removed'][q]+' / '+str(target)+'|'+'|'.join(distribution(z['EW'][q])+'; '+fraction(z['EW'][q]['le'])+' ; '+fraction(z['EW'][q]['ge'])for z in groups.values())+'|')
 lines+=['','## Controls, nulls and recount','',
 'All five prescribed faults enter actual observation/validation, final label selection and the same Markdown renderer used above: gap+1, closure cap, functional SITE_FREE provenance leak, protected-null damage and a tracker key whose independent decode fails. Clean real packets and nulls pass. The Eye-site canary is deliberate control-only input from the allowed SITES receipt and changes its output; no such input enters any pilot/main generator. [Controls](../results/marathon51_20261102/CONTROLS.json).','',
 'An additional protected/free transposition preserves the histogram and no-doubles while breaking an asserted isomorph face. It reaches FAILED_CONTROL specifically at the protected-structure check; the initial simpler null fault also changed the histogram. This additional fault changes no study values or rule. [Isolated null control](../results/marathon51_20261102/NULL_CONTROL_SUPPLEMENT.json).','',
 'Own nulls preserve every detected isomorph face verbatim, every actually observed shared opening/fork, each body length and face histogram, and no adjacent doubles. Only residual positions are shuffled; these are not naming or copy symmetries. Pattern reuse in TRACKER does not assert that every source copy is a ciphertext isomorph: all actually detected isomorphs are protected. No equilibrium or uniformity beyond the specified rejection sampler is claimed.']
 for screen,a in [('A','QUOTA'),('B','TRACKER')]:
  run=read(D/f'MAIN_{screen}_RUN.json');lines+=['',f"{a} nulls change {run['null_changed']['mean']:.2f} positions on average, from {run['null_free']['mean']:.2f} free positions; both histograms and protected windows are checked for every null."]
 lines+=['',
 'Separately written previous-occurrence detection, BFS components and oriented cycle counting recount 16 balanced parent blocks and 16 null blocks per cohort and every fresh CMm5 corner. The reference receives another 16 balanced recounts and all its CMm5 corners. The independent rank decoder checks every tracker parent; a separate literal gap counter checks every saved packet. Saved rows alone rebuild decisions and report tables exactly. This is one author using shared pinned definitions and inherited observer recipes, not a blind independent human review. [Validation](../results/marathon51_20261102/VALIDATION.json).','',
 '## Literal trials, timing and limits','',
 'Stage4 is SKIP_NO_QUALIFYING_RULE: no proposal reduces to a fixed rule with an independently natural key. Zero literal trials were declared or run; step736 and raw Eye input were never opened. No solver or out-of-scope recall/revision, site relocation, IRREG split or new1103/new1104 work was undertaken.','',
 'Start **2026-11-02T02:52:09Z**. All elapsed UTC is charged awake under the never-sleeping Mac contract. Stage1 completed after 674.466 seconds, below40 minutes. Actual stage2 completion follows both pilots; the earlier STAGE2_COMPLETE-named receipt records only controls completion and is explicitly corrected by STAGE2_PILOTS_COMPLETE. Every stage and screen has before/after clock receipts. [Clock](../results/marathon51_20261102/CLOCK.jsonl).']
 for screen in ['A','B']:
  run=read(D/f'MAIN_{screen}_RUN.json');lines+=['',f"Main {screen}: {run['seconds']:.3f} seconds, below its45-minute limit. Its 1,024 parents and512 nulls complete; pilot128/128 completes separately."]
 lines+=['',
 'An initial controls launch failed while parsing missing lexical spaces; it produced no values and was fixed before any control generation. Two early narrow-search outputs temporarily used /private/tmp, then were moved into task generated storage; later writes/cache/temp stay repository-local. Reference recount initially compared numerically sorted integer histogram keys with lexically sorted saved JSON string keys: every count agreed, and normalizing key types fixed comparison-only ordering. The frozen study source remains byte-preserved and the full validation was rerun. These repairs change no scientific value and require no replacement draws. Historical receipts and all pre-main source/protocol pins are preserved. [Repairs](../results/marathon51_20261102/REPAIRS.json), [format-only validation fix](../results/marathon51_20261102/VALIDATION_FORMAT_REPAIR.json).','',
 'Two single-thread numerical processes at most were used concurrently; both mains and pilots finish and no helper is left running. Public source storage in lane1 was read-only. No private fixture, historical answer, game, saves, login, download/install, contact/external research post, unrelated-process intervention, machine setting, power/event log or shared-ledger edit occurred. The requested Git push publishes only task-owned code and compact receipts; bulk stays ignored with a size/hash manifest.','',
 'NEXT: Test the unstarted source-driven tracker choke-group generator against the same single-packet JOINT51 card, with no Eye sites.']
 (ROOT/'notes/MARATHON51_20261102.md').write_text('\n'.join(lines)+'\n')
 pending=['Marathon 51 completed both pilots and two fresh SITE_FREE screens, but neither produced a JOINT51 hit or readable unknown text. Thirteen proposals include seven scoped new mechanisms; the planner rule changes no weights.','',
 '|Date / Tier / step / rank / ID|Hypothesis and prior|Single-packet prediction|Test and result|Status|','|---|---|---|---|---|']
 catalogue=(D/'PROPOSALS.md').read_text()
 for line in catalogue.splitlines():
  if not line.startswith('|')or not any(line.startswith('|'+str(i)+' /')for i in range(1,14)):continue
  cols=line.strip('|').split('|');ident=cols[0].strip();proposal=cols[1].strip();prediction=cols[3].strip();status=cols[4].strip()
  if ident.startswith('1 /'):
   test='128-packet pilot PASS;1024 main+512 null; JOINT51=0/1024, ownnull0/512, I_ARC1/1024; NOTHING; weights0';status='COMPLETE / SITE_FREE'
  elif ident.startswith('2 /'):
   test='128-packet pilot PASS;1024 main+512 null; JOINT51=0/1024, ownnull0/512, I_ARC1/1024; all parent decodes pass; NOTHING; weights0';status='COMPLETE / SITE_FREE'
  else:test='UNSTARTED; no new scientific draw or result'
  pending.append('|2026-11-02 / Tier1 /876 /'+ident+'|'+proposal+'|'+prediction+'|'+test+'|'+status+'|')
 pending+=['','[Full report](../MARATHON51_20261102.md); [ranked catalogue](../../results/marathon51_20261102/PROPOSALS.md). No shared ledger/map/README/AGENTS edits.']
 (ROOT/'notes/pending/step876_IDEAS_ROWS.md').write_text('\n'.join(pending)+'\n')
 write(D/'FINAL.json',dict(readable_unknown_text=False,proposals=13,scoped_new=7,cadence_eligible=True,screens={a:dict(label=z['label'],weights=z['weights'],comparison=z['comparisons'])for a,z in [('A',A),('B',B)]},literal_trials=0,posthoc=['fact_list','gap_box','JOINT51_card'],recovery_gate_used=False))
 write(D/'ENVIRONMENT.json',dict(python=sys.version,platform=platform.platform(),base_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),threads={k:os.environ.get(k)for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS')},worker_processes_max=2))
 checkpoint('report_complete',report='notes/MARATHON51_20261102.md',cadence_eligible=True)
def manifest():
 write(D/'GENERATED_MANIFEST.json',[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))for p in sorted(G.rglob('*'))if p.is_file()])
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='manifest':manifest()
 else:run()
