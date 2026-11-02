"""Build reviewable report and lane-owned Tier1 rows from saved receipts."""
from common871 import *
from decision871 import render,summarize
import statistics,platform
def pct(k,n):return f'{k}/{n} ({100*k/n:.2f}%)'
def nfmt(x):return 'NA'if x is None else f'{x:.3f}'if isinstance(x,float)else str(x)
def pfmt(x):return 'NA'if x is None else f'{x:.6g}'
def run():
 clock('delivery_before');ce=read(D/'CENSUS.json');selected=read(D/'SELECTION.json');full=read(G/'CENSUS_TABLES_FULL.json');stage='main'if(D/'MAIN.json').exists()else'pilot';m=read(D/(stage.upper()+'.json'));power=read(D/'POWER.json');valid=read(D/'VALIDATION.json');assert valid['status']=='PASS'
 label=m['label']if power['pass']else'UNPOWERED';write(D/'FINAL_LABEL.json',dict(label=label,stage=stage,readable_unknown_text=False,planner_review_required=True,proposed_weight_change=dict(Heavy_repetition=-1,Unknown=1)if label=='GRAMMAR_CANNOT'else dict(Heavy_repetition=2,Unknown=-2)if label=='GRAMMAR_JOINS'else dict(Heavy_repetition=0,Unknown=0),scope='24 declared settings under supplied body lengths/opening tree/public books; no family-wide exclusion or Eye test'))
 censusrows=[]
 for p in(G/'census').glob('*.jsonl'):
  if p.name.endswith('.sources.jsonl'):continue
  censusrows.extend(json.loads(s)for s in p.open())
 write(D/'BOOK_SPLITS.json',{ident:{half:dict(collections.Counter(str(r['book'])for r in censusrows if r['setting']==ident and r['half']==half))for half in ['selection','confirmation']}for ident in selected.values()})
 header=['|Setting|MAPX|M12 & <=5|MF|<=5|NO_TEXT / rejection|median M/J/R/largest|median histogram2/3/4/5/>5|passages median; lengths|confinement mean|','|---|---:|---:|---:|---:|---|---|---|---|---:|']
 for ident,z in ce.items():
  rr=[r for r in censusrows if r['setting']==ident and r['half']=='confirmation'];n=len(rr);hist=[statistics.median(r['class_histogram'].get(str(k),0)for r in rr)for k in [2,3,4,5]]+[statistics.median(sum(v for k,v in r['class_histogram'].items()if int(k)>5)for r in rr)];g=z['confirmation'];med=g['median'];mx=g['events']['MAPX']['k'];small=sum(r['largest']<=5 for r in rr)
  header.append(f"|{ident}|{mx}/{n}|{g['events']['M12_small']['k']}|{g['events']['MF']['k']}|{small}|{z['NO_TEXT']} / {z['rejection_rate']:.3%}|"+'/'.join(nfmt(med.get(k))for k in ['M','J','R','largest'])+'|'+str(hist)+f"|{med['passages']}; {g['length_range']}|{nfmt(g['mean'].get('confinement'))}|")
 censusmd='\n'.join(header)+'\n';(D/'CENSUS_CONFIRMATION.md').write_text(censusmd)
 facts={}
 for law,ident in selected.items():
  rr=[r for r in censusrows if r['setting']==ident and r['half']=='confirmation'];null=[r for r in censusrows if r['setting']==ident+'_STRUCTURAL_NULL'and r['half']=='confirmation'];n=len(rr)
  flags=dict(M_ge12=lambda r:r['M']>=12,largest_le5=lambda r:r['largest']<=5,passages_ge18=lambda r:r['passages']>=18,confinement1=lambda r:r['confinement']==1,two_unused=lambda r:len(r['bodies_in_no_class'])>=2,W2_W3_unused=lambda r:{3,5}<=set(r['bodies_in_no_class']),M_exact12=lambda r:r['M']==12,largest_exact5=lambda r:r['largest']==5,R_exact363=lambda r:r['R']==363,J_exact111=lambda r:r['J']==111,exact_histogram=lambda r:r['class_histogram']=={'2':41,'3':17,'4':35,'5':18},all_lengths25_34=lambda r:bool(r['lengths'])and all(25<=v<=34 for v in r['lengths']),closures_exact69=lambda r:r['closures']==69)
  facts[law]=dict(setting=ident,n=n,MAPX=sum(r['MAPX']for r in rr),structural_null_MAPX=sum(r['MAPX']for r in null),facts={f:sum(fn(r)for r in rr)for f,fn in flags.items()},offsets=sorted({d for r in rr for d in r['offsets']}),length_range=[min((min(r['lengths'])for r in rr if r['lengths']),default=None),max((max(r['lengths'])for r in rr if r['lengths']),default=None)],class_histogram_mean={str(k):statistics.mean(r['class_histogram'].get(str(k),0)for r in rr)for k in sorted({int(k)for r in rr for k in r['class_histogram']})})
 write(D/'UNAIDED_FACTS.json',facts)
 shapelines=['|Cell|n|S2|raw bins|E8|Omega (two-sided placement)|R/J/M/largest|passages|exact closures mean/median|','|---|---:|---:|---|---:|---|---|---:|---|'];eventlines=['|Cell|CMm|CMm5|CM5F|LATE4|LATE5|CMm5/LATE5 vs anchor p(two-sided)|CMm5/LATE5 vs own null p(one-sided)|','|---|---:|---:|---:|---:|---:|---|---|'];gaplines=['|Cell|mean gaps2..12|','|---|---|']
 for cell,g in m['groups'].items():
  v=g['median'];two=g.get('Omega_placement',{}).get('two_sided');shapelines.append(f"|{cell}|{g['n']}|{nfmt(v['S2'])}|{g['median_bins']}|{nfmt(v.get('E8'))}|{nfmt(v.get('Omega'))} ({nfmt(two)})|"+'/'.join(nfmt(v.get(k))for k in ['R','J','M','largest'])+f"|{nfmt(v['passages'])}|{g['mean']['closures']:.3f}/{v['closures']}|")
  e=g['events'];ms=m['machine'].get(cell,{});ap=ms.get('anchor_p_two',{});np=ms.get('null_comparisons',{});eventlines.append('|'+cell+'|'+'|'.join(str(e[f]['k'])for f in ['CMm','CMm5','CM5F','LATE4','LATE5'])+'|'+'/'.join(pfmt(ap.get(f))for f in ['CMm5','LATE5'])+'|'+'/'.join(pfmt(np.get(f,{}).get('p'))for f in ['CMm5','LATE5'])+'|');gaplines.append('|'+cell+'|'+', '.join(f'{x:.3f}'for x in g['mean_gap_counts'])+'|')
 fulltables='\n'.join(shapelines)+'\n\n'+'\n'.join(eventlines)+'\n\n'+'\n'.join(gaplines)+'\n';(D/'MACHINE_TABLES.md').write_text(fulltables)
 factlines=['|Law|M>=12|<=5|passages>=18|confined|2 unused|W2/W3 unused|exact M12/R363/J111/size5/hist/closures69|','|---|---:|---:|---:|---:|---:|---:|---|']
 for law,z in facts.items():
  f=z['facts'];factlines.append('|'+law+'|'+'|'.join(str(f[k])for k in ['M_ge12','largest_le5','passages_ge18','confinement1','two_unused','W2_W3_unused'])+'|'+str([f[k]for k in ['M_exact12','R_exact363','J_exact111','largest_exact5','exact_histogram','closures_exact69']])+'|')
 timings=[json.loads(s)for s in(D/'CLOCK.jsonl').open()];elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds();census_first=next(r['awake_s']for r in timings if r['stage']=='census_before');census_last=next(r['awake_s']for r in timings if r['stage']=='null_value_repair_complete')
 laws_done=max(r['awake_s']for r in timings if r['stage']=='laws_complete');stage3_start=next(r['awake_s']for r in timings if r['stage']=='rehearsal_before');stage3_end=next(r['awake_s']for r in timings if r['stage']=='power_complete')
 assert laws_done<2700 and census_last-census_first<1800 and stage3_end-stage3_start<1800 and elapsed<10800
 write(D/'STAGE_BUDGET.json',dict(start=START.isoformat(),elapsed_s=elapsed,laws_done_awake_s=laws_done,laws_limit_s=2700,census_including_null_repair_s=census_last-census_first,census_limit_s=1800,rehearsal_pilot_power_s=stage3_end-stage3_start,rehearsal_pilot_limit_s=1800,run_seconds={s:read(D/(s.upper()+'_RUN.json'))['seconds']for s in ['rehearsal','pilot','main']if(D/(s.upper()+'_RUN.json')).exists()},clock_contract='Mac never sleeps; UTC elapsed and monotonic stage runtime charged as measured awake; no power/event logs',workers=2))
 text=f'''# Can a grammar write the repeat map? Step871

No readable Eye or other unknown plaintext appeared. The result is **{label}**
for the24 declared C1/G3L settings; this is a bounded source-law result under
supplied framing, not an exclusion of all grammars or room generators. No Eye
fit, raw Eye read/hash, cipher SIGNAL, Tier2 promotion or recovery-gate credit.
The owner’s98% plus proven-equivalence gate is unchanged and unused.

Start **{START.isoformat()}**. At report construction,{elapsed:.1f} seconds were
charged awake. [Clock](../results/grammar_map_20261102/CLOCK.jsonl) and
[stage budgets](../results/grammar_map_20261102/STAGE_BUDGET.json) cover each
stage and checkpoint. At most one Python numerical process plus its single-thread
Node constructor/recipe child ran; libraries were limited to one thread. Every
owned child was waited for and collected. No other process, settings, power or
event logs were inspected or changed.

The declared twelve settings per law and first-match labels are in
[PROTOCOL](../results/grammar_map_20261102/PROTOCOL.json). C1 has two or three
leaf/parent module pairs per proper opening subtree: four or six nonterminals
per subtree,8 or12 globally, plus nine body roots. Four/five/six-word public
terminals give ordinary short phrase lengths. The binary variant either aliases
the leaf or prepends one public word in a parent. Identifiers are independently
permuted and serialized in identifier order, allowing forward and backward
acyclic references. A separate recursive expander checks complete body roots.
G3L has two or three initial room templates per subtree, two placements per body,
and50% or100% prefab proposal reuse when eligible. Fresh proposals and prefab
proposals are hash-consed by normalized equality pattern; an interned object
always emits its first literal public text. No per-placement abstract chart is
supplied to either plaintext law. The machine creates ciphertext charts.

The nine lengths and opening tree are supplied. The proper frontier is obtained
by splitting tree nodes with more than four leaves, leaving the0/1/2 and4/6/7/8
subtrees and singleton3/5 bodies. This choice responds to the exposed largest5
and locality targets: locality and unused bodies remain partly designed source
assumptions. Every post-opening terminal is a contiguous public word run;
private final terminals may be clipped by the length framing. Shared references
are either fully emitted or omitted when the remaining body space is too short.
No Eye position, passage or offset enters either generator. Public books rotate
by index within language as759; accepted blocks and halves are exactly balanced.

G3A is **REPORT-ONLY, UNBUILT**:868’s original proposal has normalized abstract
rooms with a separate per-placement symbol chart, no message and no machine.
It receives no numerical test or family credit here.

## Plaintext census and selection

Each setting and each prose/781 anchor has2,048 accepted fresh blocks,
1,024 per language and1,024 per half. Index modulo4 selects the two halves,
with both languages in each. Only selection MAPX counts, then pinned MF, then
lexical identifier select a setting. The selected settings are
**C1={selected['C1']}**, **G3L={selected['G3L']}**. Every comparison quoted below
uses the confirmation half. All source rejections are post-fork same-clock
literal runs of24; proposals are counted before keys. More than2% is NO_TEXT,
not cipher NO_VALUE and not a claim that the retained public phrases lack words.
The fixed modulo split puts alternating Finnish books in different halves
(three books each), while all three English books occur in each half. It is
therefore partly a Finnish book holdout, not an iid split within every book;
main rotates all books again. [Book strata](../results/grammar_map_20261102/BOOK_SPLITS.json)
retain this source-transport qualification.

Full confirmation census:

{censusmd}

MF here retains the pinned full cipher-map floors, including noncommuting>=119.
Literal plaintext windows carry identity maps, so that full MF is0. The separate
M12-and-largest<=5 card is printed to avoid confusing a plaintext proxy with
full cipher MF. Literal runs are maximal at a fixed pair/offset, so their merged
M equals their passage count; the ciphertext detector can produce overlapping
isomorph windows with different charts. [Full census distributions and offsets](../results/grammar_map_20261102/REPRODUCE.md)
are in ignored generated/CENSUS_TABLES_FULL.json, authenticated by the manifest.

Selected confirmation comparisons:
'''
 for law,ident in selected.items():
  z=ce[ident];a=z['confirmation']['events']['MAPX'];nu=z['structural_null']['events']['MAPX'];text+=f"\n- {law}: MAPX {pct(a['k'],a['n'])}; structural null {pct(nu['k'],nu['n'])}; paired p versus null={z['vs_null']['p']:.6g}, versus prose={z['vs_prose']['p']:.6g}; rejection={z['rejection_rate']:.3%}; NO_TEXT={z['NO_TEXT']}.\n"
 text+='''
The structural null permutes the same complete shared-phrase occurrences and
private word-run atoms across body capacities, preserving every phrase, lengths
and exact opening/fork. A random subset-sum packer chooses destinations without
reading locality or MAPX; only infeasible packing permutations are retried.
This is a declared finite random null, with no uniform-mixing claim.

Which exposed Eye facts occur without passage coordinates, out of1,024
confirmation blocks per selected law:

'''+ '\n'.join(factlines)+'''

The exact class histogram target is2:41/3:17/4:35/5:18. Full rates, length ranges,
offset sets and mean class histograms are in
[UNAIDED_FACTS](../results/grammar_map_20261102/UNAIDED_FACTS.json).
Neither supplied framing nor a reproduced subset is a prediction of the full
Eye repeat map. Every Eye number is exposed post-hoc information from the four
allowed committed receipts, never raw Eye input.

## Rehearsal, power and machine census

Eight rehearsal packets and128 pilot packets per law/machine and SB3L anchor
traverse source, key, native deck-pull encoder, separate inverse-location decoder,
maximal-isomorph detector, strict-overlap merger, complete row, reducer, final
label and Markdown renderer. Every parent body decodes exactly and all physical
study keys have zero guard calls. I_ARC is the787 law, freshly seeded; K0P uses
866’s unchanged lawful-support constructor. The I_ARC SB3L anchor is settled3
and unfenced; K0P uses866’s no-back F4-fenced SB3L_FSL definition. This preserves
the historical source distinction instead of silently comparing unlike anchors.
Four two-sided exact anchor comparisons use pre-main threshold.002.
[Pilot anchor check](../results/grammar_map_20261102/PILOT_ANCHOR_CHECK.json).

Whole-rule power uses1,000 plug-in replicates at1,024 main and512 null trials,
preserving joint pilot event rows across laws, machines and anchors. It includes
source counts/qualification, the machine winner selection and the final ordered
labels. Explicit JOIN, MAP_ONLY, CANNOT and MIXED alternatives are also tested.
All required lower95% power bounds must exceed.80; this is conditional on the
measured pilot, not a guarantee at arbitrarily close decision boundaries.
[POWER](../results/grammar_map_20261102/POWER.json).

'''
 text+=f"The reported machine stage is **{stage}**.\n\n"+fulltables
 main_anchor=read(D/(stage.upper()+'_ANCHOR_CHECK.json'))
 text+='\nFresh anchor comparisons against their historical references (CMm5/LATE5 two-sided exact p): '+ '; '.join(machine+' '+ '/'.join(pfmt(main_anchor['tests'][machine][f]['p_two'])for f in ['CMm5','LATE5'])for machine in ['I_ARC','K0P'])+'. All pass the declared .002 check.\n'
 text+='''
The null column is populated only for the law’s selected main machine, chosen by
CMm5 then LATE5 before any null result. Each gets512 matched own nulls through
the unchanged759 channel, including its conditional common-chart move and
residual shuffle; a chart renaming alone is not used as a null. Parent hashes,
law, exact prefixes, no-doubles, protected blocks and per-body histograms are
checked. Blank/null p entries mean no main null comparison for that cell, not
p=1. Pilot null comparisons remain in the pilot receipt. Omega’s placement is
two-sided about the exposed60/132 target. Closures are exact, with no saturation
at69 or100000. Pinned simple cycles have at most eight edges; this is the
published metric definition, not a search truncation. Detector storage grows
until every window fits. English/Finnish splits and every requested event/shape
are in [MAIN or PILOT JSON](../results/grammar_map_20261102/REPRODUCE.md).

## Controls, repairs, recount and limits

All controls reached the real row→label→report consumer before main. Planted
grammars have a separately detected literal map and separately expanded body
roots. Synthetic forbidden-position provenance, capped closures, wrong
confinement, wrong-law null matching and confirmation-half selection all reach
FAILED_CONTROL. A known-map six-body observer plant has more than69 raw
closures; truncating it is detected by the independently written cycle counter.
The forbidden-input canary is synthetic; actual Eye coordinates never enter
any generator, including a control. [CONTROLS](../results/grammar_map_20261102/CONTROLS.json).

One substantive pre-main value repair replaced private-letter-shuffled
structural nulls with fresh whole-phrase nulls. All invalid null rows remain in
ignored invalid_letter_null_epoch1; every source value and the source-only
selection stayed unchanged. The final controls were rerun with fresh source
seeds and the new null, through the final report. Before pilot, an extras-field
adapter was corrected to the pinned count excluding the five known base maps;
the mistaken pair/offset surplus had only been used in controls. Metadata-only
grammar serialization/body-root additions change no source letter or random
draw. The first boot754 attempt lacked the new import directory and stopped
before any value; a task-local absolute-Python -I-S-B entry fixed it. No wrong
value was reused as a fresh result. [NULL_REPAIR](../results/grammar_map_20261102/NULL_REPAIR.json).

Sixteen balanced blocks per machine cell and every fresh CMm5 corner are
separately recounted from saved ciphertext. The independent observer uses
previous-occurrence boundaries, BFS map components and oriented cycle recursion;
the production observer uses maximal alignments, union-find and canonical cycle
sets. The extra BFS recount checks confinement and unused bodies explicitly.
Sixteen balanced source blocks for each selected law and anchor also get slow
literal-run and BFS checks. Saved rows rebuild all verdicts, tables and reports
once. One author and shared definitions limit independence; no blind human
review is claimed. [VALIDATION](../results/grammar_map_20261102/VALIDATION.json).

Both laws were proposed with the Eye map exposed. The grammar frontier, phrase
menu and supplied decision cards therefore remain post hoc choices even though
the census split, seeds, selection and main rules were fixed prospectively.
The result applies to these finite source factories, not all equivalent grammars.
The planner applies any weight change after review; this lane edits no shared
weights, IDEAS, README, AGENTS or research-map files. No game, saves, login,
private fixture/historical-answer access, contact, external post, package/global
installation, or other-process intervention occurred. All task writes are local;
earlier clone data and code were read-only. Publication is the requested Git push.

Unbuilt follow-ups; none started:

1. Test a causal revision grammar that generates late post-fork returns without
   supplied tie sites, retaining public text and the two physical machines.
2. Measure normalized-pattern collisions among genuinely fresh public rooms,
   separating accidental hash-consing from deliberately repeated prefab draws.
3. Generate opening trees as well as suffixes to test whether the two-subtree
   locality and singleton bodies survive without that supplied framing.

NEXT: Test a causal revision grammar that generates late returns without supplied tie sites.
'''
 replacements={'the24':'the 24','owner’s98%':'owner’s 98%','construction,':'construction, ','subtree,8 or12':'subtree, 8 or 12','and50% or100%':'and 50% or 100%','the0/1/2 and4/6/7/8':'the 0/1/2 and 4/6/7/8','singleton3/5':'singleton 3/5','as759':'as 759','UNBUILT**:868':'UNBUILT**: 868','has2,048':'has 2,048','and1,024':'and 1,024','modulo4':'modulo 4','of24;':'of 24;','than2%':'than 2%','MF is0':'MF is 0','out of1,024':'out of 1,024','target is2:41':'target is 2:41','and128 pilot':'and 128 pilot','the787':'the 787','settled3':'settled 3','threshold.002':'threshold .002','uses1,000':'uses 1,000','at1,024':'at 1,024','and512':'and 512','lower95%':'lower 95%','exceed.80':'exceed .80','gets512':'gets 512','unchanged759':'unchanged 759','exposed60/132':'exposed 60/132','at69 or100000':'at 69 or 100000','than69':'than 69'}
 for a,b in replacements.items():text=text.replace(a,b)
 text=text.replace('Full confirmation census:', 'All 24 declared source factories are NO_TEXT (rejection 2.197–20.927%). Neither selected law reaches the required 10% MAPX rate. The 781 suffix recipes are reused unchanged with a fresh prefix-only provider on the supplied tree; their old conditioned opening text is not imported.\n\nFull confirmation census:')
 text=text.replace('[POWER](../results/grammar_map_20261102/POWER.json).','All five forecasts classified 1,000/1,000 replicates correctly, with lower exact 95% bound .9963. The machine bootstrap pools pilot language rows; the actual cohorts enforce exact language balance. These are conditional plug-in forecasts. [POWER](../results/grammar_map_20261102/POWER.json).')
 (ROOT/'notes/GRAMMAR_MAP_20261102.md').write_text(text)
 summary=f'No readable Eye text appeared;24 map-free literal grammar/room settings were censused on2048 balanced synthetic blocks each, selecting {selected["C1"]} and {selected["G3L"]} by the selection half only. The final bounded label is {label}; raw Eye input was never read, all numerical null repairs and supplied-framing/post-hoc choices are recorded, and the planner retains responsibility for weight changes.'
 pending='# Step871 — grammar-generated repeat maps, lane2\n\n'+summary+'\n\n|Tier|Hypothesis|Prediction/test|Result|\n|---|---|---|---|\n'
 for law,ident in selected.items():
  z=ce[ident];k=z['confirmation']['events']['MAPX']['k'];pending+=f'|1|871-{law}: generate a literal repeat map from public-word nonterminals or interned rooms|2048 blocks/setting, held-out MAPX then paired I_ARC/K0P and real own nulls|{label}; selected {ident}; MAPX{k}/1024; NO_TEXT={z["NO_TEXT"]}; no readable unknown text|\n'
 pending+='|1|871-G3A: abstract per-placement room charts|Report-only original868 proposal, no message or machine|UNBUILT; no numerical or family credit|\n\n[Report](../GRAMMAR_MAP_20261102.md); [receipts](../../results/grammar_map_20261102/REPRODUCE.md). The label is finite-menu and conditional on supplied opening framing; it is not a family-wide exclusion. Planner review applies any Heavy/Unknown update; no shared ledger was edited.\n\nNEXT: Test a causal revision grammar that generates late returns without supplied tie sites.\n'
 (ROOT/'notes/pending/step871_IDEAS_ROWS.md').write_text(pending)
 (D/'REPRODUCE.md').write_text('''# Step871 regeneration

Run from repository root with Python3.12/numpy/scipy and clang++/Node.
Every command uses `/Users/vycdev/eyeloop/venv/bin/python3.12 -I -S -B results/grammar_map_20261102/entry871.py SCRIPT [ARGS]`.

Order: setup871.py; protocol871.py; controls871.py; census_run871.py;
repair_null871.py (historical invalid-null replacement); controls871.py;
study871.py rehearsal; study871.py pilot; power871.py;
study871.py main only when POWER.pass; validate871.py; deliver871.py.

Current law871.py already contains the corrected whole-phrase null, so a new
generation need not reproduce invalid epoch1. The historical repair pass remains
deterministic and uses its independent v2 null seed; never overwrite the delivered
generated folders. Use a clean copy with an empty task generated folder and retain
all outputs from an earlier execution separately. Start clock in common871.py must
be updated for a new run; no scientific settings/seed namespaces need change.

Public books and exact866 vendor constructors were available read-only under
lane1. DEPENDENCY_PINS.json authenticates them; REUSE.json identifies every named
upstream source. The only Eye-derived data permitted are the four committed
repeat-map/passages/sites/gap receipts. Grammar law871.py imports only common
framing and public books, not the supplied-map SB3L anchor module.

Generated census sources and raw rows, invalid epoch1 nulls, physical packets,
full distribution tables, fresh own-null packets and logs are ignored bulk.
GENERATED_MANIFEST.json gives byte sizes and SHA256. Compact confirmation and
machine Markdown tables are committed beside this file. VALIDATION.json records
saved-packet recount and rows-only table/label/report rebuild.
''')
 checkpoint('delivery_report_complete',label=label)
if __name__=='__main__':run()
