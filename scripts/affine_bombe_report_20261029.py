"""Build compact report and ledger/map updates from frozen receipts."""
import sys
sys.dont_write_bytecode=True
from affine_bombe_20261029 import *
import re

NEXT='Add joint last-disturbance path propagation to the synthetic anchor-site bombe, with equivalence-aware scoring.'

def human(s):
 s=s.replace('October29,2026','October 29, 2026').replace('Tier1','Tier 1').replace('Tier2','Tier 2').replace('PartsB–D','Part B').replace('PartA','Part A').replace('PartB','Part B')
 terms='affine translation dihedral random true false fresh wrong clean fixed corrupted legal named shared distinct independent maps labels points characters card cards reader readers alternatives traces rejections cases calls plants packets keys bodies seconds workers positives extras prefix subsets sets main additional input prior representative complete full selected existing synthetic old natural direct single native forced components per bits EN FI files figures at and of supply such separate maximum endpoints'.split()
 s=re.sub(r'(?<=\d)(?=(?:'+ '|'.join(terms)+r')\b)',' ',s)
 s=re.sub(r'\b(all|through|with|at|of|in|each|every|first|last|max|size|across|only|and)(?=\d)',r'\1 ',s)
 s=s.replace('clean15','clean 15').replace('6×single','6× single').replace('60-second CP-SAT search limit.','60-second CP-SAT search limit (60.063 seconds including model/return overhead).')
 s=s.replace('Part B use ','Part B uses ').replace('its60','its 60').replace('length6','length 6').replace('length1','length 1').replace('Separate32','Separate 32').replace('active98%','active 98%').replace('are1','are 1').replace('than3','than 3').replace('or2(','or 2 (').replace('3(affine)','3 (affine)').replace('IDs+','IDs +').replace('Tier 2promotion','Tier 2 promotion')
 return s

def word(c):
 if c is None:return 'none through6'
 return ' '.join('M'+str(i//2)+('^-1' if i%2 else '') for i in c['word'])
def table(headers,rows):return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+['| '+' | '.join(map(str,row))+' |' for row in rows])
def report():
 clock('stage4 before report and housekeeping');A=read(OUT/'A_SUMMARY.json');pilot=read(OUT/'A_PILOT.json');bp=read(OUT/'B_PILOT_DECISION.json');single=read(OUT/'B_BENCHMARK_SINGLE.json');six=read(OUT/'B_BENCHMARK_SIX.json');cost=read(OUT/'B_COST_AND_INFORMATION.json');long=read(OUT/'B_LONG_SINGLE.json');swap=read(OUT/'B_SWAP_SINGLE.json');eq=read(OUT/'B_BENCHMARK_EQUIVALENCE.json');freeze=read(OUT/'FREEZE.json')
 allsingle=[read(OUT/f'B_{n}_SINGLE.json') for n in ['PILOT','BENCHMARK','SWAP','LONG']]
 true=sum(r['n'] for s in allsingle for r in s['summary'] if r['kind']=='true');false=sum(s['true_false_rejections'] for s in allsingle);verified=sum(s['all_rejections_independently_verified'] for s in allsingle)
 assert false==0 and true==768 and verified==9610
 arows=[]
 for mode,r in A['summary'].items():
  arows.append([mode,'refuted' if r['refuted']['all18'] else 'unresolved','refuted' if r['refuted']['A-E'] else 'unresolved','refuted' if r['refuted']['W1-E2'] else 'unresolved',r['max_certificate_free']['size'],r['decider_status']])
 brows=[]
 for r in single['summary']:
  if r['kind']=='true':continue
  s=next(s for s in six['rows'] if s['kind']==r['kind'] and s['level']==r['level']);brows.append([r['level'],r['kind'],f"{r['rejected']}/{r['n']} ({r['rejection_rate']:.2%})",f"{r['latency_us']['median']:.1f}",f"{r['latency_us']['p95']:.1f}",f"{r['engine_guesses_per_s']:.0f}",f"{s['guesses_per_s']:.0f}",f"{r['undecided_fraction']:.2%}"])
 crows=[[r['level'],f"{r['rejection_rate']:.2%}",f"{r['single_guesses_per_s']:.0f}",f"{r['six_guesses_per_s']:.0f}",f"{r['bank100000_six_s']:.2f}s",f"{r['bank10000000_six_s']/60:.2f}min"] for r in cost['rows']]
 lrows=[]
 for level in ['48','64','96','200']:
  rr=[r for r in long['summary'] if r['level']==level and r['kind']!='true'];lrows.append([level if level!='200' else 'full bodies',f"{sum(r['rejected'] for r in rr)}/{sum(r['n'] for r in rr)}",*[f"{next(r for r in rr if r['kind']==k)['rejection_rate']:.2%}" for k in ['natural','mutated','random']]])
 eqrows=[[r['level'],r['certified_full_ciphertext_renaming_alternatives'],f"{r['fraction']:.2%}",f"{r['sound_rejection_rate_ceiling']:.2%}"] for r in eq['summary'] if r['kind']=='mutated']
 speeds='/'.join(f"{r['single_guesses_per_s']:,.0f}" for r in cost['rows']);b1min=min(r['bank100000_single_s'] for r in cost['rows']);b1max=max(r['bank100000_single_s'] for r in cost['rows']);b7min=min(r['bank10000000_single_s']/60 for r in cost['rows']);b7max=max(r['bank10000000_single_s']/60 for r in cost['rows']);br=cost['rows'][0];special=read(OUT/'B_TRACE_EXAMPLE.json');q=special['steps'][2]['forced_equality'][1]-83-special['A']
 text=f'''# Affine certificates and synthetic bombe — October29,2026

**No readable Eye text appeared.** The 18 saved passage maps cannot all be affine under one labelling: the shortest obstruction is **M8^-1 M9**, read left to right. A–E and W1→E2 remain **unresolved for the general affine family** through the frozen length6 menu. The exact largest certificate-free subset has **10 maps**, and its60-second affine decider is UNKNOWN. This is a structural result on saved maps, with no plaintext, key recovery or decoding.

The compiled synthetic rejection engine has **0 false rejections in {true} true crib tests** across208fresh key packets, plus **208/208 feasible fixed-true-key checks** with the existing exact solver. All **{verified} rejection traces** are independently verified. Main wrong-guess rejection is **4.67% /8.61% /13.90% /20.80%** at shared openings/16/24/32, at **{speeds} guesses/s/worker**. Speed passes;99% rejection fails. NOT_REFUTED always means undecided.

## Freeze, scope and clock

Owner/orchestrator Tier1, conservative UTC start **{START}**, four-hour measured-awake cap including delivery. Protocol SHA-256 **{freeze['protocol']['sha256']}**, frozen at{freeze['utc']} before reading or computing statistics on the saved maps. [Protocol](../results/affine_certificates_and_bombe_20261029/PROTOCOL.json), [freeze](../results/affine_certificates_and_bombe_20261029/FREEZE.json), [clock journal](../results/affine_certificates_and_bombe_20261029/CLOCK.jsonl). The owner-declared never-sleeping Mac uses a persistent monotonic clock; no power/event logs or system settings were inspected.

PartA uses **only results/passage_map_group_structure_20261029/MAPS.json** as scientific Eye input. No detector, raw ciphertext, language scorer or bombe was run on the eyes. The limited CP-SAT structural decider attempts a common affine coordinate witness on the selected map subset; it does not infer a cipher key or plaintext. PartsB–D use fresh public synthetic packets only. The active98% plus proven-equivalence recovery gate is unchanged and receives zero credit. No gate protocol or actual-input engine run is authorized here.

One isolated checkout, one executor, no subagents. At most six direct, single-thread native children run at once; the sole controller blocks on its own children. Native workers request background QoS; numerical-library thread limits are1. All retained task writes, binaries, temporary/compiler storage and bulk files are repository-local under ignored generated/. No download or package install was needed.

## PartA: exact fixed-point obstructions

If an affine permutation fixes two distinct field points, subtracting their equations gives a=1 and then b=0, so it fixes every point. A partial word with two fixed points and a moved point therefore forbids every common affine labelling. A translation fixing one point is identity. For the dihedral restriction, every square and every word in which each generator appears an even number of times is a translation. These proofs are invariant under every bijective relabelling of the83 labels.

The frozen scan runs in increasing word length1..6, then oriented IDs+M0,−M0,+M1,−M1,... . Words act left to right. Immediate inverse cancellations and identity prefixes can be deleted without changing the action on the remaining domain, while enlarging that domain; therefore pruning them cannot lose an obstruction or improve a certificate-free subset. Prefix domains smaller than3(affine) or2(special cases) cannot support their respective witnesses. A certified map-set also makes every superset forbidden. The empty word supplies no obstruction.

Pilot results are **0 certificates in32 affine sets**, **all15 clean maps retained in the deterministically selected exact maximum in32/32 three-corruption sets**, and **64/64 fixed-support random sets refuted**. Separate32translation and32dihedral positives have zero false certificates. Source domains/cardinalities match the saved maps; arbitrary affine image sets cannot additionally preserve their observed ranges, whereas the random power cohort preserves both exact source and range support sets. Every emitted certificate is independently composed in Python. The pilot is sound on the requested samples and is **not weak**. [Pilot](../results/affine_certificates_and_bombe_20261029/A_PILOT.json).

{table(['Restriction','all18','A–E','W1→E2','max certificate-free','selected-subset decider'],arows)}

For all18, M8^-1 M9 is defined on19labels, fixes17, and moves54→82 and73→14. Labels5 and6 are two explicit fixed points. No length1 affine certificate exists, so length2 is minimal. M8 is A; M9 is the separate extra window with the same message pair/offset. Their agreement on much of the overlap plus their disagreement elsewhere is an obstruction to common global affine extensions, not an extra plaintext clue. It is consistent with the historical17agreements/59failures of off-overlap extensions.

Shortest named witnesses are:

{table(['Restriction','all18','A–E','W1→E2'],[[m,*[word(r['shortest'][s]) for s in ['all18','A-E','W1-E2']]] for m,r in A['summary'].items()])}

The affine maximum is10, with selected IDs**[0,1,2,3,5,6,7,8,13,16]**,8extras; there are6maximum subsets. Translation maximum is4, and dihedral maximum6. Exhaustive upward closure covers all262144subsets; an independent combination check finds an obstruction in every31824subset of size11(affine),8568of size5(translation), and31824of size7(dihedral), while verifying the selected lower witnesses are free. These are exact **certificate-free** maxima, not exact compatible-subgroup maxima. [Maximum audit](../results/affine_certificates_and_bombe_20261029/A_MAXIMUM_AUDIT.json).

The selected affine10-map subset has UNKNOWN after the60-second CP-SAT search limit. The selected dihedral6-map subset is INFEASIBLE; the other maximum subsets are not decided. The4-map translation maximum does not trigger the stipulated≥5maps/≥2extras decider. Gauges phi(0)=0,phi(1)=1 lose no affine solution. No SAT coordinate witness was found or saved. A–E and W1→E2 have no general-affine certificate in the frozen scan; neither is declared compatible or excluded. [Affine](../results/affine_certificates_and_bombe_20261029/A_AFFINE.json), [translation](../results/affine_certificates_and_bombe_20261029/A_TRANSLATION.json), [dihedral](../results/affine_certificates_and_bombe_20261029/A_DIHEDRAL.json), [decider](../results/affine_certificates_and_bombe_20261029/A_AFFINE_DECIDER.json).

All three18×18pair tables and all816triple tables per restriction are saved as A_*_PAIRS.csv and A_*_TRIPLES.csv. A blank cell means no certificate through6, never SAT. During the minimum-word audit, squared witnesses of length2k were found to have been scheduled for pruning at prefix lengthk. Every original witness and feasibility bound was sound, but a shorter competing word might be missed. Pruning now waits for its actual length. A deterministic replay of the identical saved-map/menu calculation and32additional dihedral positives corrected this ordering; all three named verdicts and every maximum were unchanged. Original output is preserved under generated/. This is a disclosed implementation replay, not an independent second Eye experiment. [Audit](../results/affine_certificates_and_bombe_20261029/A_ORDER_AUDIT.json). PartA including the audit finished inside30minutes.

## PartB: engine, soundness and benchmark

The engine uses a small law interface and a modular partial-permutation store with trail/undo. A repeated card must reach its next reader either by ordinary rotation from its last emitted destination, or through its **last intervening destination hit**. The latter sends it to a known reader+1, followed by a known number of clock advances. First appearances similarly start at an initial card coordinate or a last hit. A reader+1 cannot be the next output site, because the bank is nonadjacent. These exhaustive alternatives form necessary equality menus shared across all nine resets.

Smallest menus run first. Component merges force card and reader identities and check initial-card injectivity, reader/nonadjacent-bank collisions, outside-bank destinations and the own-reader+1 exclusion. One viable alternative forces a merge; zero rejects immediately; two or more remain unresolved. A rejection trace contains only the forced menu IDs followed by its empty menu. Every guess undoes its trail. The independent Python checker reconstructs the menus, uses explicit integer-coordinate sets rather than native bitsets/union-find, and verifies every forced step and contradiction. [Proof and omitted constraints](../results/affine_certificates_and_bombe_20261029/B_ENGINE_PROOF.md), [source](../scripts/bombe_20261029.cpp), [checker](../scripts/bombe_check_20261029.py).

A saved four-step example first forces r[0]=z[{q}]+1, then requires r[4]=z[{q}]+1. This puts two distinct readers at one coordinate. Its two earlier reset equalities and final empty menu are independently checked in the self-contained [trace example](../results/affine_certificates_and_bombe_20261029/B_TRACE_EXAMPLE.json). The discarded alternatives of each forced step are checked too; the conclusion is not merely a score or an unverified key inconsistency.

The pilot uses16fresh packets,8EN8FI,64true cribs and8064wrong guesses over the opening/16/24/32levels. It gives **0 false rejections**,606verified rejections, and208/208existing-solver cases feasible with their fixed true keys also survive. These208calls use13prefix lengths on the16plants; they are not208independent keys. The original slower implementation and the optimized binary make identical pilot decisions. The optimization stops testing a menu once two viable options establish that it cannot force an equality, and avoids own-destination scans when no reader/destination components can connect. [Pilot decision](../results/affine_certificates_and_bombe_20261029/B_PILOT_DECISION.json), [old solver comparison](../results/affine_certificates_and_bombe_20261029/B_OLD_SOLVER_AGREEMENT.json), [engine freeze](../results/affine_certificates_and_bombe_20261029/B_ENGINE_FREEZE.json).

The main benchmark uses **128fresh packets,64EN64FI**, distributed across all9pinned public books, with independent keys and P2source draws. This prospectively increases the initial32-packet target to provide128distinct true cribs per level. All nine lengths and36opening relationships match; all131456main characters independently replay physically. Natural wrong cribs are **unedited exact-tree windows from a different book of the same language**. Only six books have qualifying natural roots; roots/excerpts can repeat in this arm. Mutations change1–3distinct shared-tree events, propagating the change to every body sharing that event; random guesses are drawn on the same tree. Both preserve the tree, so manufactured reset conflicts do not inflate rejection. Rates are conditional on this source/key/guess law, with no population or independent-book confidence claim. [Sources](../results/affine_certificates_and_bombe_20261029/B_SOURCES.json), [plants](../results/affine_certificates_and_bombe_20261029/B_BENCHMARK_PLANTS.json).

There are10368wrong guesses at each level,3456per kind, and128true cribs. All512true cribs survive and all4975main rejection traces verify. The final full-input audit found two mutant sibling forks that had accidentally merged; the generator now checks current as well as original sibling values. It consumes the same RNG stream and repairs only those two guesses. All planted packets and the3068other bank/input files are byte-identical. The corrected cohort repeats the full single-worker, trace-check and six-worker measurements; original inputs/outputs/receipts stay in generated/tree_v1. Rejection counts and all true-crib decisions are unchanged. [Correction](../results/affine_certificates_and_bombe_20261029/B_TREE_CORRECTION.json), [complete62976-crib physical/tree audit](../results/affine_certificates_and_bombe_20261029/B_INDEPENDENT_INPUT_AUDIT.json). Latency is native single-worker time including menu construction, propagation, trace construction and undo, excluding parse/write. Six-worker throughput includes direct child launch, parsing, native compute and output; each fixed input is repeated20times for stable timing, without increasing the validation sample size. Batch cache/scheduling effects explain why six-worker figures are not exactly6×single-worker figures. All helpers are awaited.

{table(['Crib/body','Wrong kind','Rejected','Median µs','p95 µs','Guesses/s/worker','6workers/s','Undecided'],brows)}

{table(['Crib','Combined reject','Single/s','6workers/s','10^5 bank/6workers','10^7 bank/6workers'],crows)}

These bank estimates cover **filtering only**, under the measured equal mixture and batched timing. Single-worker10^5banks take{b1min:.2f}–{b1max:.2f}s and10^7banks{b7min:.2f}–{b7max:.2f}minutes. At openings,95.33%remain undecided. If each survivor still costs the historical180s continuation attempt,10^5opening guesses would require about**33.1days with6workers**, and10^7about**9.1years**. That is a conditional cost illustration, not a measured end-to-end attack or a successful crib generator.

## Why rejection is weak

Shared-opening lengths24/24/24/5/9/5/20/20/20 supply151characters but only**42distinct prefix events**. Uniform16/24/32supply144/216/288characters and59/107/179distinct events. The short leaves stop before their distinguishing fork character, and the long triples duplicate many events. Thus a uniform16crib can constrain more branches than the nominally longer opening menu.

The engine keeps separate possible last-hit explanations for each card and omits the earlier trajectory required to arrive at that destination. It does not require those local explanations to share one physical swap history, propagate the entire moving deck, or exploit uncribbed suffix membership. Those missing correlations, rather than native execution speed, are the exact practical bottleneck. On true main cribs the median forced merges remain small and the median largest forced **card-coordinate** component contains just1card; p95is2. The corresponding forced-relative-coordinate lower bound removes0bits at the median, at most6.3576bits in these main cases, from **{cost['labelling_bits']:.4f}bits=log2(83!)**. Mean of this lower bound is0.5960bits at every main level. This is information exposed by this propagator, **not** an entropy estimate or a global key/label survivor count for the full crib. Absolute coordinates retain the83-fold rotation gauge.

Even the first two events impose a small additional inequality when their letters differ:80of82nonzero relative card differences remain, for log2(82/80)=0.0356bits; when the letters agree, the relative offset is fixed, giving log2(82)=6.3576bits. There are123/5such main plants. These partial information bounds do not pretend to answer the still-unknown total information in the complete crib. [Cost/information receipt](../results/affine_certificates_and_bombe_20261029/B_COST_AND_INFORMATION.json).

Some named wrong guesses are legally equivalent. A one-to-one renaming m gives r_new[m(a)]=r_old[a],z_new[m(a)]=z_old[a],phi unchanged. It preserves every action and every ciphertext character in all nine bodies, not merely the crib. The post-answer audit finds these certified counts among mutation guesses:

{table(['Crib','Full-ciphertext renamings/3456','Fraction','Sound rejection ceiling within mutation arm'],eqrows)}

Every counted map extends to a full bijection, every such case survives, and8representative alternative keys independently re-encrypt8216characters. The mutation-arm99%target is impossible at opening and16on these exact draws; that does not alone exclude99%in the combined three-kind bank. Many other survivors are still probably false; these counts neither explain the whole power deficit nor certify those survivors. [Equivalence witnesses](../results/affine_certificates_and_bombe_20261029/B_BENCHMARK_EQUIVALENCE.json).

A prospectively specified secondary test uses32additional fresh anchor-site plants,2112wrong guesses/level, and128true cribs across48/64/96/full-body levels. All true cribs survive; all4029rejections verify. **No tested length reaches99%, even when every body is completely guessed.** Therefore no shortest99%length is established; untested lengths and a stronger engine remain unknown.

{table(['Crib/body','Total rejected/2112','Natural','Mutated','Random'],lrows)}

The optional full-body generator initially indexed tree nodes past a body's available length. No long-engine output existed then. It was corrected to min(requested,available), and all192existing48/64/96input/case files replay byte-for-byte before the full-body run. Seeds and plants were preserved; no case was replaced. [Prospective extension](../results/affine_certificates_and_bombe_20261029/B_LONG_PROTOCOL.json), [correction](../results/affine_certificates_and_bombe_20261029/B_LONG_CORRECTION.json), [long results](../results/affine_certificates_and_bombe_20261029/B_LONG_SINGLE.json).

## Second-law interface

cycle83_swap1_100 adds two arbitrary, distinct post-clock swap endpoints per letter. Its last-hit menu can end at either endpoint, so the anchored-destination constraints are replaced by endpoint inequality and a broader necessary menu; the common reader/card store, trail, ordering, first-contradiction status and independent checker interface stay the same. The legal no-double generation prior is preserved, but its extra action restriction is not propagated. This law-specific relaxation is especially weak.

Reduced test:32fresh plants,16EN16FI;2112wrong guesses each at openings and16, **0/4224rejected,0/64false true-crib rejections**. Single-worker speeds are3779/3783/3775per second for natural/mutated/random openings, and4178/4219/4188at16. Six-worker aggregate is17831/s and19844/s. Its zero rejection gives no practical discrimination and no family evidence. [Swap results](../results/affine_certificates_and_bombe_20261029/B_SWAP_SINGLE.json), [six-worker runs](../results/affine_certificates_and_bombe_20261029/B_SWAP_SIX.json).

## Preservation, reproducibility and delivery

All208fresh key packets independently replay213616characters. Across the distinct plant suites there are0/{true}false true-crib rejections and{verified}verified rejection traces; the208old-solver checks are additional repeated-plant prefix tests. No output is called a decode. Readable source passages are known supplied public plants only; no readable Eye candidate was generated, fitted or inspected. No recovery/null-selection gate was attempted.

The note, compact protocols/receipts, compiled-engine sources, ledger and research map are updated. No pending *_IDEAS_ROWS.md files existed at discovery; closeout folds any later arrivals. AGENTS.md has no new Completed section and remains byte-identical. Historical sources/receipts remain unchanged. No private fixture or historical Eye answer, broad scratch/results/raw/truth search, game/saves/login, contact/external post, unrelated-process action or power/security/system-setting change occurred.

[Reproduction](../results/affine_certificates_and_bombe_20261029/REPRODUCE.md) gives the exact generation, compile, validation and benchmark commands. Bulk packets, keys, source windows, full output traces and binaries remain ignored, with a compact committed hash/size manifest pointing to the full generated file manifest. Research-map checks and the staged artifact-budget check are recorded in CHECKS.json; commit/push and all delivery work remain under the same four-hour cap.

NEXT: {NEXT}
'''
 (ROOT/'notes/AFFINE_CERTIFICATES_AND_BOMBE_20261029.md').write_text(human(text))
 # Compact machine-readable main table, independent of the prose.
 import csv
 with (OUT/'B_MAIN_TABLE.csv').open('w') as f:csv.writer(f).writerows([['level','kind','rejected','median_us','p95_us','guesses_s_worker','six_workers_s','undecided']]+brows)
 update_ledger(cost,verified);update_map()
 put(OUT/'RESEARCH_CHECKPOINT.json',dict(clock=clock('stage4 report ledger/map checkpoint'),new_tier2=False,recovery_gate_credit=0,eye_engine_runs=0,readable_eye_outputs=0,true_cribs=768,false_rejections=0,verified_traces=9610))
 print('Report, ledger and map source updated')

def update_ledger(cost,verified):
 p=ROOT/'notes/IDEAS.md';s=p.read_text();oldfirst,rest=s.split('\n\n',1);speed_text='/'.join(str(round(r['single_guesses_per_s'])) for r in cost['rows']);banklo=min(r['bank100000_six_s'] for r in cost['rows']);bankhi=max(r['bank100000_six_s'] for r in cost['rows'])
 daily='''On October29,2026, a short exact check proved that the eighteen saved passage maps cannot all follow one simple arithmetic rule after the symbols are reordered.
Artificial examples passed the safety check, while the five original maps and the West One to East Two cluster still leave that question open.
A new fast program tested guesses only on artificial messages and kept every correct guess.
It checked thousands of guesses each second, but it ruled out only a small share of wrong openings and some different letter names remained equally valid.
No readable Eye text appeared, and the next task is to strengthen the artificial-message checks while respecting those equivalent answers.'''
 pending=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));folded=[]
 for q in pending:rest+='\n\n'+q.read_text();folded.append(str(q.relative_to(ROOT)));q.unlink()
 rows=[
 ['2026-10-29 / Tier1 / AB-affine','A common labelling makes all18partial maps affine.','Frozen words<=6;32affine/32corrupted/64fixed-support random pilot.','NOTHING for common global affine: shortest M8^-1 M9 fixes17/19and moves2;0/32false certificates,32/32clean15retained,64/64random refuted.','A–E and W1→E2 unresolved; exact certificate-free maximum10,selected affine decider UNKNOWN at60s; no cipher exclusion.'],
 ['2026-10-29 / Tier1 / AB-special','Translation/dihedral restrictions survive the same maps.','Exact necessary special-case words,pair/triple tables and262144subset maximum.','NOTHING scoped: translations refuted for all18/A–E/cluster;dihedral refuted all18/A–E,cluster unresolved;max4/6.','Selected dihedral6subset INFEASIBLE; other maxima not decided; deterministic squared-word ordering correction preserved.'],
 ['2026-10-29 / Tier1 / AB-pilot','Last-disturbance menus can soundly reject wrong synthetic cribs.','16fresh8EN8FI;64true/8064wrong; independent proof checker and208old fixed-true-key cases.','UNCLEAR for useful attack:0/64false rejections,606verified contradictions;208/208old-feasible true-key cases survive.','Prefix necessary relaxation; NOT_REFUTED is undecided; optimized/native pilot decisions identical.'],
 ['2026-10-29 / Tier1 / AB-benchmark','A compiled bombe reaches1000wrong guesses/s and99%opening rejection.','128fresh64EN64FI;10368wrong+128true per opening/16/24/32;6direct native workers.',f'UNCLEAR:0/512false;reject4.67/8.61/13.90/20.80%;single{speed_text}s^-1;4975verified traces.',f'Speed passes,power fails;6worker10^5banks{banklo:.2f}–{bankhi:.2f}s filtering only;95.33%opening survivors.'],
 ['2026-10-29 / Tier1 / AB-equivalence','Every named wrong mutation can be soundly refuted.','Extend crib-name partial injections to full legal key renamings; independent physical witness replay.','NOTHING scoped:62/3456opening and59/3456length16mutants are full-ciphertext legal alternatives;mutation rejection ceiling98.21/98.29%.','Post-answer diagnostic; does not explain entire engine weakness or exclude99%combined-bank rejection.'],
 ['2026-10-29 / Tier1 / AB-long','Longer guesses rescue the menu engine.','32additional fresh plants;2112wrong each at48/64/96/full,128true.','UNCLEAR:0/128false;4029verified rejects;full natural93.18%,mutants4.26%,random83.66%;no99%tested rung.','Missing joint histories and initial-destination arrival constraints dominate; corrected long-input bound replays192earlier files exactly.'],
 ['2026-10-29 / Tier1 / AB-plugin','The same engine can handle cycle83_swap1_100.','32fresh16EN16FI;2112wrong each opening/16,64true.','UNCLEAR:0/64false,0/4224wrong rejected;~3.8k/4.2kper worker,6worker17.8k/19.8kper second.','Two endpoint variables and broad last-hit alternatives replace anchor axioms; no practical power.']]
 section='## Affine certificates and synthetic bombe — October29,2026\n\nOwner/orchestrator Tier1; no readable Eye text, engine-on-Eye run, recovery gate credit or Tier2promotion. [Report](AFFINE_CERTIFICATES_AND_BOMBE_20261029.md), [main table](../results/affine_certificates_and_bombe_20261029/B_MAIN_TABLE.csv).\n\n'+table(['Date / tier / ID','Hypothesis and expected observation','Test','Result and numerical receipt','Limits'],rows)+'\n\nNEXT: '+NEXT+'\n\n'
 if re.search(r'## Affine certificates and synthetic bombe — October\s*29,\s*2026',rest):rest=rest[rest.index('## Passage-map group structure'):]
 p.write_text(human(daily+'\n\n'+section+rest))
 put(OUT/'HOUSEKEEPING.json',dict(pending_folded=folded,initial_pending_directory_absent=True,daily_summary_full_sentences=5,AGENTS_completed_sections_added=0))

def update_map():
 p=ROOT/'data/research-map.json';data=read(p);metrics=read(OUT/'B_COST_AND_INFORMATION.json')['rows'];speed_text='/'.join(str(round(r['single_guesses_per_s'])) for r in metrics);n=next(n for n in data['nodes'] if n['id']=='idea-marathon-five-passage-groupoid')
 n.update(title='Saved passage maps: all18not globally affine; subsets remain unresolved',description='Exact fixed-point certificates extend the earlier partial-map/groupoid study without plaintext or cipher-key fitting.',observed='Earlier81+1+1completion and common-power obstruction remain. New32affine/32corrupted/64random pilot:0false certificates,32clean15successes,64random refuted. M8^-1 M9 fixes17points and moves2,so all18cannot share global affine coordinates. General affine A–E and W1/E2 unresolved through6;exact certificate-free maximum10,selected60sdecider UNKNOWN. Translation max4,dihedral max6;selected dihedral6subset UNSAT.',rule='Freeze length<=6oriented partial-map words. Two fixed and one moved point refute common AGL(1,83) labelling. Translation/even-parity dihedral restrictions use one fixed and one moved. Exhaustive18variable hypergraph maximum is necessary only.',limits='Only18saved maps read; no raw Eye/engine/key/plaintext run. Intransitive completions remain possible. General-affine subset survival is not SAT; certificates do not identify or exclude a stateful cipher law. Earlier failed affine pilot and provenance corrections remain historical.',next='Use genuinely stronger exact affine-subset reasoning only after fresh synthetic validation; do not treat certificate-free as compatible.',revisitWhen='A new exact common-coordinate decider resolves the remaining saved-map subsets, or a new completion-independent invariant has independently verified witnesses.')
 for path,label in [('notes/AFFINE_CERTIFICATES_AND_BOMBE_20261029.md','Exact fixed-point certificates and synthetic bombe'),('results/affine_certificates_and_bombe_20261029/A_AFFINE.json','Shortest all18obstruction and exact certificate-free maximum')]:
  if not any(e['path']==path for e in n['evidence']):n['evidence'].append(dict(path=path,label=label))
 node=dict(id='anchor-site-bombe-rejection',parent='stateful',kind='method',status='inconclusive',title='Synthetic bombe: sound traces and fast checks, weak wrong-crib rejection',description='A pluggable compiled necessary-condition engine propagates modular card/reader identities from last-disturbance menus and independently verifies each contradiction.',entryCondition='Only fresh synthetic anchor_site or cycle83_swap1_100 packets and guessed prefixes; no Eye engine run before the owner recovery gate.',rule='Emit before clock+1then legal law swap;common83card initial permutation and key reset across9bodies. Reject only if forced equality menus violate exact legal-key axioms;every other result NOT_REFUTED.',observed=f'0/768false true-crib rejects across208fresh keys;208additional old true-key checks pass;9610contradiction traces independently verified. Main10368wrong/level reject4.67/8.61/13.90/20.80%atopening/16/24/32,{speed_text}guesses/s/worker. Some wrong mutants have certified equivalent keys. No99%rung even full cribs;swap law0/4224rejected.',limits='Menus omit arrival trajectories and shared physical last-hit consistency; uncribbed suffixes unused. Small forced-card components are information lower bounds,not global entropy/counts. Natural root reuse and source law limit rates. No decode,readable Eye output,recovery gate or Tier2credit.',next=NEXT,revisitWhen='A new joint-history propagation mechanism improves fresh synthetic rejection while retaining0false rejects,proof traces and certified-equivalence handling.',evidence=[dict(path='notes/AFFINE_CERTIFICATES_AND_BOMBE_20261029.md',label='Full soundness,benchmark,cost and limitations'),dict(path='results/affine_certificates_and_bombe_20261029/B_ENGINE_PROOF.md',label='Necessary-menu proof and law interface'),dict(path='results/affine_certificates_and_bombe_20261029/B_BENCHMARK_SINGLE.json',label='All main per-kind rates and timings')])
 old=next((i for i,x in enumerate(data['nodes']) if x['id']==node['id']),None)
 if old is None:data['nodes'].append(node)
 else:data['nodes'][old]=node
 for entry in [n,node]:
  for field in ['title','description','entryCondition','rule','observed','limits','next','revisitWhen']:
   if field in entry:entry[field]=human(entry[field])
 put(p,data)
if __name__=='__main__':report()
