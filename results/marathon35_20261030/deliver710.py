"""Compact report, administrative lane1 handoff fold and exact bulk manifest."""
from analysis710 import *

def digest(p):
 h=hashlib.sha256();size=0
 with p.open('rb') as f:
  while True:
   b=f.read(1024*1024)
   if not b:break
   h.update(b);size+=len(b)
 return dict(path=str(p.relative_to(ROOT)),bytes=size,sha256=h.hexdigest())

def queue():
 q=[dict(id='710-Q1',name='Independent digit-permutation stabilizer',minutes=30,plausibility=3,nearest='IM28-DIGITS5;710 DIGIT_CARTESIAN',task='Enumerate products of three independent S5 permutations that preserve exactly the 83 allowed trigrams; prove the resulting banks before any cohort.'),dict(id='710-Q2',name='Guard-free snapshot restore certificate',minutes=45,plausibility=3,nearest='IM27-STB/IM27-DAG;710 CHECKPOINT_LATCH',task='Find a necessary and sufficient no-double restore condition for two linked decks and decide whether any non-replay checkpoint machine satisfies it at prime size.'),dict(id='710-Q3',name='Context-selected read cages',minutes=60,plausibility=3,nearest='IM16-VP;IM16-NS;710 PAIR_CAGE',task='Couple a previous-letter reader chart to an immediate safe action; require phase-free covariance and a universal no-double certificate before source draws.'),dict(id='710-Q4',name='Three-state chart normal forms',minutes=60,plausibility=2,nearest='IM16-AC3;IM31-PAIR_STAMP;710 PAIR_GAUGE',task='Classify which two-letter and three-letter action factorizations telescope to an ordinary deck; build only a certified non-alias.'),dict(id='710-Q5',name='Phase-free sliding transposition',minutes=90,plausibility=2,nearest='IM27-ANAG (IM21-ANAG4/WORD/BLOCK8);710 BLOCK3_OVERLAP',task='Construct a causal sliding three-letter bijection whose endpoint buffer actually clears; prove covariance across unequal source offsets before a pilot.')]
 for x in q:x.update(status='UNBUILT_UNTESTED',score=60*x['plausibility']/x['minutes'])
 save('QUEUE.json',q);return q

def report(outbase=None):
 clock('stage6_delivery_before',delivery=True);assert load(D/'VALIDATION.json')['status']=='PASS';z=load(D/'SUMMARY_ALL.json');zen=load(D/'SUMMARY_EN.json');zfi=load(D/'SUMMARY_FI.json');v=load(D/'VERDICT.json');initial=load(D/'INITIAL_DESCRIPTIVE_VERDICT.json');sel=load(D/'SELECTION.json');power=load(D/'POWER.json');valid=load(D/'VALIDATION.json');q=queue();rs=list(rows(G/'main/rows.jsonl'))
 med={a:{f:statistics.median(r[f] for r in rs if r['id']==a and r[f] is not None) for f in ('J','S2','E8','occupancy_1_4','occupancy_5_8')} for a in ORDER if a in z};save('SAMPLE_MEDIANS.json',med)
 fmt=lambda x:f"{x['count']}/{x['n']} [{100*x['exact95'][0]:.4f}%, {100*x['exact95'][1]:.4f}%]"
 table=['|Arm|Corners and exact95%|E and exact95%|Own null corners / E|Median S2 / E8|Corner p vs K0 / own null|Verdict|','|---|---|---|---|---|---|---|']
 for a in ARMS:
  x=z[a];nn=z[a+'_NULL'];vv=v['all']['arms'][a]
  table.append('|'+ '|'.join([a,fmt(x['group_corner']),fmt(x['E']),fmt(nn['group_corner'])+' / '+fmt(nn['E']),str(med[a]['S2'])+' / '+str(med[a]['E8']),str(vv['tests']['corner_vs_K0']['p'])+' / '+str(vv['tests']['corner_vs_null']['p']),vv['verdict']])+'|')
 language=['|Language|Arm|Corners|E|Verdict|','|---|---|---|---|---|']
 for lang,zz in [('en',zen),('fi',zfi)]:
  for a in ['K0',*ARMS]:language.append('|'+ '|'.join([lang,a,fmt(zz[a]['group_corner']),fmt(zz[a]['E']),'reference' if a=='K0' else v[lang]['arms'][a]['verdict']])+'|')
 ratio=[]
 for a in ARMS:
  lr=v['all']['arms'][a]['likelihood_ratio'];ratio.append(f"{a}: K0:arm E likelihood ratio {lr['estimate']}, conservative exact95% {lr['conservative_exact95']}. This divides simultaneous97.5% marginal intervals and permits within-block dependence.")
 text=f'''# Marathon35 — machine shapes after the combined corner/repeat-map tie

**{v['all']['verdict']}. No readable Eye text appeared or was sought.** This is a synthetic-source comparison, with no unknown-key fit, actual-input recovery run, exclusion, or recovery-gate credit. No Eye key bits are removed.

Start **2026-10-30T12:44:24Z**; four-hour cap, final25minutes reserved for delivery. UTC elapsed is conservatively charged as awake on the owner-described never-sleeping Mac. One serial numerical worker/thread, inherited nice10, absolute `/Users/vycdev/eyeloop/venv/bin/python`, single-thread Node and numerical environments. All writes/temp/cache/bulk are repository-local. No subagents, installation, download, login, game/save access, contact/post, other-process intervention, settings or power/event logs.

## Catalogue, novelty and pre-group kills

Four new reasoning perspectives of one executor: Geological core archivist, Abacus repairer, Peptide synthesis scheduler and Bookbinding signature folder. **12 mechanisms;7 scoped new after review.** Eight initial bookkeeping/mechanical novelties became seven cipher novelties when CHECKPOINT_TREE proved exactly equivalent to ordinary prefix replay. Scoped new means absent as a concrete rule in the reviewed allowed ledger/map, not worldwide novelty.

[CATALOG.md](../results/marathon35_20261030/CATALOG.md), [nearest ledger excerpts](../results/marathon35_20261030/NOVELTY.json), [THEORY.md](../results/marathon35_20261030/THEORY.md) and [eligibility](../results/marathon35_20261030/ELIGIBILITY.json) cover every proposal, including unbuilt laws. Three aliases dropped: checkpoint tree, modulo83 digits, telescoping pair gauge. Two save/restore programs have actual adjacent-double witnesses. Two independent cyclic digit programs cannot close an83-site support: nontrivial digit translations have5/25-cycles. Three block transforms fail the chosen phase-free s<=2 covariance screen at primeN7/11; this does not exclude conditional-phase or larger-settling families. No four-letter phase result is transferred to width3/5.

Both selected arms use a prime83-cycle, a fixed read cage of27/30 positions, and immediate previous/current-letter actions. PAIR_CAGE has independent ordered-pair eight-swap tapes within the cage or complement. PAIR_HINGE conjugates current-letter tapes by previous-letter cage charts. Each right action maps the whole read cage into a disjoint shifted cage, proving zero adjacent doubles. After one common input the previous-letter registers agree; all later right actions agree and preserve a fixed label relabelling. There is no output queue or passage delay. Constant0 traverses all83 labels and disproves a periodic support bank for everyp1..12. Physical decoding is injective at each step. Exact rules, key complexity and scoped proofs are in THEORY; formal83! naming is not effective sampler entropy.

Independent checkpoint roots invalidate a common-reset lock proof unless their saved deck/partition relations are linked. Actual common-prefix saves merely replay the same state and do not create a new cipher. This states exactly why662's reset premise cannot be silently discarded.

The exact published mask is constructible in the broad selected mechanical classes using cancelling eight-swap tapes. This is not asserted reachable from the specific32-bit seeded sampler. For the predeclared sampled-key binary analogue, each of eightN/A/arm combinations has0/4096 matches. That finite failure is report-only, not impossibility or a natural rate. Invalid-range/double programs make no legal no-double mask claim.

## Exposure, authentication and controls

T=(363,111,252), all published openings/body lengths, S2=66, E8=.227, the five occupancy fractions,49-position exact mask and680's26/24/26/30 E counts were exposed before catalogue/rank freeze. The choice of these machine shapes was post hoc to that historical frontier; no new-cohort result selected or tuned a mechanism. All ranks, kills, success rules, budgets and source priors were frozen before fresh source draws.

[Authentication](../results/marathon35_20261030/AUTHENTICATION.json) pins77 committed inherited files and nine public corpus files. Unchanged632 TB3/A+BE3 source, K0, protected-block null,661 detector and five-floor/E reducers are copied into this task path. The source/key trial namespace is710000000+. The fixed inherited low-level tape factory domain remains historical, with fresh trial IDs. The Python score adapter reproduces the pinned six-to-five-floor reduction; the X floor is `extras>=13`, not the removed `max_offsets>=4`. An unused arbitrary class-label diagnostic is omitted from candidate scores. All scalar/scientific fields remain identical.

The only Eye operations are checking committed661 TARGET_RECOUNT and650 EYE_RESIDUES receipts after SIGNATURE_PROTOCOL. **0 raw Eye reads,0 Eye hashes,0 fits.** The point matches363/111/252 and the old modulo4 counts remain3/6/5/4. No fresh evidence claim is made. Running692/699/701/704/705 and off-menu ideas were not used; later pending handoffs are folded administratively as bytes only.

Prime7/11 selected codec/covariance tests cover32,776 round-trip characters and1,612,800 covariant ticks. Native controls independently re-encrypt/decode8,216 characters. Nineteen actual native faulty consumers and eight reducer/predicate mutants are rejected. Hand graph70/35/35, empty graph0/0/0, hand lag counts36 at every lag, independent detector/floors, strict paired-p boundary, all9 verdict branches for each arm, serialized real Markdown renderer and nearest-rank count boundaries through8,192 pass before any natural group.

One allowed logic repair adds the omitted period-one support instrument; all mechanical controls rerun. **Delivery review then found a second control fault: actual faulty E-conjunction and combined-corner consumers were not rehearsed before groups.** Component/threshold checks and post-cohort independent replay do not restore that required ordering. No repair or further research was performed after discovery. The binding verdict is FAILED_CONTROL and all score deltas are empty. See [CONTROL_COVERAGE_AUDIT.json](../results/marathon35_20261030/CONTROL_COVERAGE_AUDIT.json). No scientific parameter is repaired. [CONTROLS](../results/marathon35_20261030/CONTROLS.json), [finalizer controls](../results/marathon35_20261030/FINALIZER_CONTROLS.json), [repair](../results/marathon35_20261030/REPAIR.json). Dictionary display ordering receives at most one formatting-only repair with unchanged JSON/numerical values, as recorded in FORMATTING_REPAIR.

## Pilot, planning power and allocation

256 fresh paired blocks per original arm/reference,128EN/128FI, balanced within-language books;64 nulls per candidate and K0. PAIR_CAGE corners/E9/0, PAIR_HINGE8/0, K08/0, R_6_148/0. J5 joints191/198/128/161 respectively. Paired medianJ differences for candidates are0/0; ordinary sample medianS2 is55.5/60. No NO_DOUBLE,MAP,BAND orFLOOR kill fires. MAP uses685's strict paired medianJ loss<-10; J5 is the five-floor joint, and FLOOR requires less than half K0 plus strict exact pairedp<.01. Both survive in frozen corner/J5 order. The instrument gate passes48>8 corners. Pilot observations are excluded from main.

Power goes through the actual per-arm saved-row finalizer for1,000 cohorts under each of three stated couplings: independent, maximally nested positive, and disjoint negative arm/K0 corner/E events. E nests inside corners and R=J+M. At the owner planning points8%/0.25% arm corners/E and3%/0.15% K0, success is921/1000,1000/1000,932/1000; lowest exact95% lower bound.902512905. Null corner planning rate.1%, S2=80 and explicit coordinate/rise planning distributions are disclosed in [POWER.json](../results/marathon35_20261030/POWER.json). This is power under those row distributions/couplings, not at the observed pilot3% rates or all conceivable priors. No branch requires every arm to fall below K0. Component forecasts are doubled, including independent validation; largest fitting allocation is8,192 main and512 own nulls per arm.

## Fresh main

8,192 paired blocks per candidate and K0,4,096EN/4,096FI, balanced books;512 protected-block nulls per candidate and K0. All26,112 packets completed. K0 corners: **{fmt(z['K0']['group_corner'])}**; K0 E: **{fmt(z['K0']['E'])}**. Its own-null corner/E counts are{z['K0_NULL']['group_corner']['count']}/{z['K0_NULL']['E']['count']} of512.

{chr(10).join(table)}

{chr(10).join(language)}

Each zero is an upper confidence bound, not an estimated zero population rate or a logical exclusion. All joint,corner,E exact intervals, within-corner R/J/M quantiles, S2,E8,E withE8<=.227, five occupancy bins, hazardH, flatnessb/bc, passage spectrum,13-run and exact-mask counts are in [TABLES.md](../results/marathon35_20261030/TABLES.md), [EXTENDED.md](../results/marathon35_20261030/EXTENDED.md) and the three SUMMARY JSON files. Inherited quantile tables use nearest-rank medians; ordinary sample medians used by band/rise decisions are separately saved in SAMPLE_MEDIANS.json.

{' '.join(ratio)} These are event-likelihood ratios under pinned source/key priors, not posterior family odds. E is rare in K0 too.

Frozen verdict order is applied literally per arm and language: FAILED_CONTROL; NO_ELIGIBLE_ARM/KILLED; NULL_REACHES; UNPOWERED_COHORT; CANDIDATE; PARTIAL; MAP_TRADEOFF; NONE. NULL_REACHES is based on the exact paired own-null test, not a comparison of differently sized marginal counts. T bands use the actual nearest-rank endpoints; equality counts, strictp<.01, S2 band and median-rise gates are preserved. The pooled lead result is **{v['all']['verdict']}**, English **{v['en']['verdict']}**, Finnish **{v['fi']['verdict']}**. Every arm's label and any split remain visible. Frozen once-only pooled score delta: **{v['all']['weights']}**. No family, key bits or recovery-gate progress is inferred. The original descriptive labels, preserved in INITIAL_DESCRIPTIVE_VERDICT.json, were PAIR_CAGE NONE pooled, NULL_REACHES English and NONE Finnish; PAIR_HINGE NULL_REACHES pooled and in both languages. These labels carry no inferential or score credit after the control override.

## Validation and delivery

Every pilot/main original independently physically re-encrypts and decodes: **{valid['total_originals']:,} groups/{valid['total_independent_physical_characters']:,} characters**. All protected nulls pass opening/fork,histogram,no-double and exact protected-block checks; the inherited feasibility-conditioned null has no certified mixing claim. Each cohort has16 distinct balanced source blocks with all its actual carriers independently slow-recounted for detector,floors,R/J/M,lags,E8,occupancy,13-runs and mask, with IDs listed in VALIDATION_PILOT.json and VALIDATION_MAIN.json. Eight balanced seed blocks per cohort truly regenerate. Every numerical/Markdown table and all serialized verdict branches rebuild in empty storage with canonical JSON equality. Frozen scientific files are unchanged. This physical/statistical replay pass does not cure the missing pre-group control coverage. [Validation](../results/marathon35_20261030/VALIDATION.json), [empty rebuild](../results/marathon35_20261030/EMPTY_REBUILD.json), [bulk manifest](../results/marathon35_20261030/GENERATED_MANIFEST.json).

Lane1 folds every pending IDEAS_ROWS file present at delivery, without using its research content, and deletes the folded handoffs. This report and every tested/unbuilt catalogue row enter IDEAS, with a five-sentence daily summary. README is updated, research map rebuilt/tested, staged artifact budget checked, then commit and origin/main push complete delivery. AGENTS and the98%-plus-proven-equivalence gate remain unchanged.

## Unbuilt queue, ranked by cheapness times plausibility

These five follow-up tasks are post hoc proposals only, receive no novelty/empirical credit, and are not begun here. Score is subjective plausibility1..5 times60/estimated minutes; cheaper proof screens rank first.

'''
 for i,x in enumerate(q,1):text+=f"{i}. **{x['name']}** — {x['minutes']}minutes, score{x['score']:.2f}; nearest{x['nearest']}. {x['task']}\n"
 text+='\nNEXT: Build actual faulty E and corner consumers and rehearse the complete reducer/finalizer suite before any new source cohort.\n'
 text=text.replace('## Unbuilt queue, ranked by cheapness times plausibility', 'The distinct slow-check IDs are '+ '; '.join(x['stage']+': '+str(x['slow_distinct_balanced_blocks']) for x in valid['cohorts']) +'.\n\nThe bibliographic [citation addendum](../results/marathon35_20261030/CITATION_ADDENDUM.md) gives exact checkpoint/digit prior IDs; original frozen bytes remain unchanged. A supplemental delivery enumeration of the definitional modulo-digit alias is explicitly marked post-cohort and supplied no arm eligibility credit.\n\n## Unbuilt queue, ranked by cheapness times plausibility')
 (outbase/'MARATHON35_20261030.md' if outbase else ROOT/'notes/MARATHON35_20261030.md').write_text(text)
 save('REPORT_FACTS.json',dict(verdict=v['all']['verdict'],language_verdicts={l:v[l]['verdict'] for l in ('en','fi')},weights=v['all']['weights'],proposals=12,new=7,arms={a:dict(corners=z[a]['group_corner'],E=z[a]['E'],own_null_corners=z[a+'_NULL']['group_corner'],own_null_E=z[a+'_NULL']['E']) for a in ARMS},K0=dict(corners=z['K0']['group_corner'],E=z['K0']['E']),readable_Eye_text=False,raw_Eye_reads=0,Eye_hashes=0,unknown_key_fits=0,key_bits_removed=0),outbase or D)
 clock('report_checkpoint',delivery=True)

def fold_and_ledger():
 clock('ledger_fold_before',delivery=True);assert (D/'RESEARCH_SEAL.json').exists();p=ROOT/'notes/IDEAS.md';old=p.read_bytes();v=load(D/'VERDICT.json');z=load(D/'SUMMARY_ALL.json');cat=load(D/'CATALOG.json');eli={x['id']:x for x in load(D/'ELIGIBILITY.json')['rows']};q=load(D/'QUEUE.json')
 summary=f'''On October 30, 2026, Marathon35 reviewed twelve machine designs from four new perspectives and retained seven concrete new ideas after checking for repeats.
Two immediate two-letter deck machines passed the proof checks and all four pilot kill rules.
We then completed 8,192 fresh paired source blocks per machine and baseline, plus 512 protected null blocks each, with the full decision rule powered at the stated planning point.
The final review found a missing pre-run control, so the result is FAILED_CONTROL and the cohort counts remain descriptive.
No readable Eye text appeared, and the next useful task is to complete the missing E and corner control tests before another cohort.

'''
 # Preserve prior ledger body; replace only its five-line current-day brief.
 cut=old.find(b'## ');assert cut>=0;body=old[cut:]
 if body.startswith(b'## Step710 Marathon35'):
  end=body.find(b'\n## ',1);assert end>0;body=body[end+1:]
 lines=['## Step710 Marathon35 — immediate pair actions and machine-shape kills','','|Date /Tier /ID|Hypothesis, expected observation and test|Result and scope|','|---|---|---|']
 for c in cat:
  e=eli[c['id']];lines.append('|'+ '|'.join(['2026-10-30 /Tier1 /710-'+c['id'],c['rule']+' Nearest:'+({'CHECKPOINT_TREE':'IM27-STB;IM27-DAG;IM27-GEO','CHECKPOINT_ROOT':'IM19-AG8;IM27-RST','DIGIT_CARTESIAN':'IM28-DIGITS5;A69','DIGIT_PARTIAL_CARRY':'IM28-DIGITS5;710 DIGIT_CARTESIAN'}.get(c['id'],c['nearest_IDEAS_row'])),e['status']+': '+e['reason']+' New:'+str(e['scoped_new_after_review'])+'. [Report](MARATHON35_20261030.md).'])+'|')
 for a in ARMS:lines.append(f"|2026-10-30 /Tier1 /710-main-{a}|Fresh paired8192 blocks versusK0 and own512 protected nulls; frozen full-rule finalizer.|{v['all']['arms'][a]['verdict']}: corners{z[a]['group_corner']['count']}/8192,E{z[a]['E']['count']}/8192; K0 corners{z['K0']['group_corner']['count']},E{z['K0']['E']['count']}; ownnull corners{z[a+'_NULL']['group_corner']['count']},E{z[a+'_NULL']['E']['count']}. Exact intervals/languages in [report](MARATHON35_20261030.md); no key bits or recovery credit.|")
 lines.append(f"|2026-10-30 /Tier1 /710-controls|Prime proofs, actual faulty consumers, all verdict/count/quantile boundaries, full physical and seed/empty rebuild.|FAILED_CONTROL: delivery audit found omitted actual faulty E/corner consumers before groups after one earlier logic repair; descriptive power lower bound.902512905 under stated planning couplings; pooled{v['all']['verdict']},score delta{v['all']['weights']}. No raw Eye read/hash.|")
 for x in q:lines.append('|'+ '|'.join(['2026-10-30 /Tier1 /'+x['id'],x['task']+' Nearest:'+x['nearest'],'UNBUILT/UNTESTED, queue rank score'+str(x['score'])+';0 empirical or exclusion credit.'])+'|')
 own=('\n'.join(lines)+'\n\n').encode();folds=[];payload=[]
 for f in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  b=f.read_bytes();h=hashlib.sha256(b).hexdigest();folds.append(dict(path=str(f.relative_to(ROOT)),bytes=len(b),sha256=h));payload.append(('\n\n<!-- Step710 administrative fold: '+f.name+' sha256:'+h+'; research content not consumed -->\n').encode()+b+b'\n<!-- /Step710 administrative fold -->\n')
 p.write_bytes(summary.encode()+own+body+b''.join(payload))
 for f in folds:(ROOT/f['path']).unlink()
 save('LEDGER_FOLD.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=(load(D/'LEDGER_FOLD.json')['files'] if (D/'LEDGER_FOLD.json').exists() else [])+folds,research_content_used=False,all_present_at_snapshot_folded=True))
 (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** [Marathon35](notes/MARATHON35_20261030.md) reviewed 12 mechanisms, 7 scoped new, and tested two immediate two-letter deck machines on 8,192 fresh paired synthetic blocks each.

The verdict is **{v['all']['verdict']}**: required faulty E/corner consumer controls were missing before the cohorts. Numerical counts remain descriptive. K0 corners/E:{z['K0']['group_corner']['count']}/{z['K0']['E']['count']}; PAIR_CAGE:{z['PAIR_CAGE']['group_corner']['count']}/{z['PAIR_CAGE']['E']['count']}; PAIR_HINGE:{z['PAIR_HINGE']['group_corner']['count']}/{z['PAIR_HINGE']['E']['count']}. Own nulls, exact intervals and language results are in the report. E is rare in K0 too.

All 25,600 pilot/main originals independently re-encrypt and decode; slow, seed and empty-table checks pass. Only committed signature receipts were checked; no raw Eye read, key fit, family exclusion or recovery-gate credit follows.

See the [ledger](notes/IDEAS.md), [research map](research-map.html) and unchanged [98% plus proven-equivalence gate](AGENTS.md).

Next: Build actual faulty E and corner consumers and rehearse all reducers before another source cohort.
''')
 clock('ledger_fold_checkpoint',delivery=True)

def manifest():
 files=[digest(p) for p in sorted(G.rglob('*')) if p.is_file() and '__pycache__' not in str(p)];save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(x['bytes'] for x in files),regeneration='See REPRODUCE.md; generated corpora pinned inAUTHENTICATION; no raw Eye input.'))
 (D/'REPRODUCE.md').write_text('''# Reproduce710

Use `/Users/vycdev/eyeloop/venv/bin/python`, Node, numpy and scipy; numerical thread environment variables1, Node `--single-threaded --v8-pool-size=1`, inherited nice>=10. One worker only. All task output stays here; all bulk/cache/temp in ignored `generated/`.

The inherited closure and nine public corpus files are pinned by AUTHENTICATION.json. Frozen source is632 TB3/A+BE3, unchanged K0/protected-block null and661 detector/corner/E. Bootstrap copies only the allowlisted661 closure and public corpora. No saved trial results, private fixture or raw Eye input is needed. The two committed signature receipt paths are in SIGNATURE_PROTOCOL.

Use a separate clean task-local generated directory for replay, preserving delivered artifacts. Start with the authenticated code/config/public corpus closure. Run prepare710.py, mechanical710.cjs, stage2_710.py and controls710.py in order; historical clock constants must be updated only in a separately labeled reproduction, never in frozen files. The recorded period-one repair is already applied. Run run710.py for pilot, power710.py 1000 for planning and main710.py for main. Or replay the exact jobs/seed IDs saved in generated manifests through worker710.cjs, which is sufficient without any new selection. The source seed domain is 710000000+, pilot710100000+, main710200000+, power710090000; all quotas are deterministic balanced().

Run validate710.py only after all cohorts exist; it independently encodes/decodes all originals, checks nulls,16 distinct balanced blocks per cohort with every actual carrier, regenerates8 seed blocks per cohort, and rebuilds all tables from serialized rows in an empty directory. Dictionary display canonicalization changes no values. Deliver710.py writes the report/ledger fold and manifests; do not rerun its ledger mutation during read-only reproduction. Exact generation/scoring/validation receipts and UTC clocks are committed. No hidden answers or recovery methods are involved.
''')
if __name__=='__main__':
 {'report':report,'ledger':fold_and_ledger,'manifest':manifest}[sys.argv[1]]()
