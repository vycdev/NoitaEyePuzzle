"""Control diagnostics, frozen comparisons, compact report and publication ledger."""
import json,datetime,hashlib,os,sys,subprocess,re
from pathlib import Path
from passage_map_group_structure_20261029 import ROOT,DATA,OUT,GEN,read,put,pin,clock
from passage_map_group_structure_stats_20261029 import KEYS
NAMES=['block','random','cycle83_swap1_100','nonabelian_letter_permutations','affine']
def polish(value):
 parts=re.split(r'(`[^`]*`|\[[^\]]*\]\([^)]+\)|\b\w*_\w*\b)',value)
 for i in range(0,len(parts),2):
  t=parts[i]
  t=re.sub(r'(\d)([A-Za-z])',r'\1 \2',t)
  t=re.sub(r'(?<=[a-z])(?=\d)',' ',t)
  t=re.sub(r'\b(and|or)(?=[A-Z]|\d)',r'\1 ',t)
  t=re.sub(r'(\d{4}-\d\d-\d\d) T(\d\d)',r'\1T\2',t)
  for x,y in [('C++on','C++ on'),('CP-SAToneworker','CP-SAT one worker'),('UVpool','UV pool'),('AGENTS.mdreceives','AGENTS.md receives'),('%plus','% plus'),('requested.005','requested 0.005'),('meet.005','meet 0.005'),('lack.005','lack 0.005'),('way.005','way / 0.005')]:t=t.replace(x,y)
  parts[i]=t
 return ''.join(parts)
def diagnostics():
 import numpy as np
 from selection_matched_families_diagnostics_20261028 import diagnostic
 clock('stage5 before new block-null mixing diagnostics');rows=[json.loads(s) for s in (GEN/'block_diagnostics.jsonl').read_text().splitlines()]
 assert len(rows)==8192 and [(r['chain'],r['draw']) for r in rows]==list(__import__('itertools').product(range(8),range(1024)))
 ds={k:diagnostic(np.array([r[k] for r in rows]).reshape(8,1024)) for k in ['changed','extra']};ok=all(x['pass_rule'] for x in ds.values())
 put(OUT/'BLOCK_DIAGNOSTICS.json',dict(N=8192,chains=8,burn_in=65536,thinning=256,diagnostics=ds,passed=ok,qualification='Frozen empirical mixing thresholds only, not a finite-time stationarity proof. Previous step60 PASS does not substitute for this cohort check.',clock=clock('stage5 block diagnostics checkpoint')))
 print('block diagnostics',ok,flush=True)
def compare():
 clock('stage5 before frozen comparisons');eye=read(OUT/'EYE_STRUCTURE.json');P=read(OUT/'PROTOCOL.json');M=P['inference']['M'];rows=[]
 for name in NAMES:
  file=GEN/(name+'_stats.jsonl');a=[json.loads(s) for s in file.read_text().splitlines()];n=len(a);resolution=M/(n+1);cert=name!='block' or read(OUT/'BLOCK_DIAGNOSTICS.json')['passed']
  for key in KEYS:
   tail=P['tails'][key];v=eye[key];hits=sum(r[key]>=v if tail=='upper' else r[key]<=v for r in a);raw=(1+hits)/(1+n);adjust=min(1,M*raw)
   rows.append(dict(comparator=name,statistic=key,observed=v,N=n,tail=tail,exceedances=hits,empirical_raw_rank=raw,bonferroni40_rank=adjust,minimum_corrected_rank=resolution,p_value_available=resolution<=.005 and cert,reason=None if resolution<=.005 and cert else 'Insufficient attained Monte Carlo resolution' if resolution>.005 else 'New block cohort fails frozen mixing diagnostics',conditional_tail_flag=bool(resolution<=.005 and cert and adjust<.05),cipher_family_exclusion=False,inference='Retrospective conditional screen; pooled independent-key maps are not a same-key cipher-family null. Affine pilot failed; no family exclusion.'))
  rows.append(dict(comparator=name,statistic='affine_max_subset_if_pilot_passes',N=n,p_value_available=False,reason='Pilot failed; no affine subset solver applied to eyes or cohorts.'))
 put(OUT/'COMPARISONS.json',dict(M=M,alpha=.05,rows=rows,secondary_identity_provenance='Post-observation syntactic flags classify2480words through timed subwords but do not certify off-overlap actions. A stricter semantic audit certifies396consequences of shorter identity partial maps and leaves2084not certified. No new p-value or independence claim.',clock=clock('stage5 comparisons checkpoint')))
 cols=['comparator','statistic','observed','N','tail','exceedances','empirical_raw_rank','bonferroni40_rank','p_value_available']
 (OUT/'COMPARISONS.tsv').write_text('\t'.join(cols)+'\n'+'\n'.join('\t'.join(str(r.get(k,'')) for k in cols) for r in rows)+'\n')
 print('comparisons',len(rows),flush=True)
def report():
 clock('before report and ledger stage');eye=read(OUT/'EYE_STRUCTURE.json');pil=read(OUT/'PILOT.json');comp=read(OUT/'COMPARISONS.json');diag=read(OUT/'BLOCK_DIAGNOSTICS.json');prov=read(OUT/'RELATION_PROVENANCE_AUDIT.json');strict=read(OUT/'STRICT_RELATION_AUDIT.json');power=read(OUT/'W1_E2_POWERS.json');fr=read(OUT/'FREEZE.json');H=read(OUT/'MAPS.json');po={k:read(OUT/(k+'_POOL.json')) for k in NAMES[2:4]};summ={k:read(OUT/(k+'_SUMMARY.json')) for k in NAMES};NEXT='Develop a finite-field affine-compatibility solver on fresh matched synthetic maps, passing the planted and corrupted-map pilot before any Eye test.'
 def fmt(v):return f'{v:.7g}' if isinstance(v,float) else str(v)
 table=[]
 for name in NAMES:
  s=summ[name]['statistics'];r=next(r for r in comp['rows'] if r['comparator']==name and r['statistic']=='identity_words_extra');mark='' if r['p_value_available'] else ' (descriptive rank; p unavailable)'
  table.append(f"| {name} | {r['N']} | {fmt(s['identity_words_extra']['median'])} | {fmt(s['identity_words_extra']['q025'])}–{fmt(s['identity_words_extra']['q975'])} | {r['exceedances']} | {fmt(r['empirical_raw_rank'])} / {fmt(r['bonferroni40_rank'])}{mark} |")
 maps=[]
 for h,s in zip(H,eye['map_structure']):
  name=next((r[0] for r in [('A',6,7,67,34),('B',7,8,33,33),('C',7,8,67,33),('D',1,2,28,28),('E',6,8,67,30)] if (h['i'],h['j'],h['start'],h['length'])==r[1:]),'extra')
  lengths=[len(x)-1 for x in s['paths']];hist={k:lengths.count(k) for k in sorted(set(lengths))};cy=[len(x) for x in s['cycles']]
  maps.append(f"| {h['id']} ({name}) | {h['i']}→{h['j']} / {h['offset']:+} | {h['length']} / {len(h['arrows'])} | {cy or 'none'} | {', '.join(f'{k}×{n}' for k,n in hist.items())} | {s['closed_parity']} |")
 pools='\n'.join(f"| {k} | {v['packets']} | {v['passages']} | {v['sets']} | {v['decoded_characters']:,} | {v['min_corrected_p']:.6g} |" for k,v in po.items())
 diagnostic='\n'.join(f"| {k} | {v['Rhat']:.6f} | {v['bulk_ESS']:.2f} | {v['tail_ESS']:.2f} | {v['pass_rule']} |" for k,v in diag['diagnostics'].items())
 note=f'''# Passage-map group structure — October 29, 2026

**No readable Eye text appeared, and no Eye key or plaintext was fitted.** The partial maps do not determine one full permutation group. Their union has components **81 + 1 + 1**, with labels **28 and 35** untouched. A saved, independently checked completion has exactly those three orbits, so **an intransitive completion is possible**. The four W1→E2 maps **cannot be powers of one permutation**: at label17, composing the −25 and +10 maps in opposite orders gives0 and10. The common affine question remains **UNKNOWN**, because its required synthetic pilot failed and the Eye affine solver was not run.

The frozen word scan finds **2,480** oriented identity words through length4 after its direct timed-word and inverse-backtrack exclusions. A post-observation syntactic audit classifies1,098as conjugates and1,382as products of timed subwords, but that syntax does not prove that off-overlap label actions are forced. A stricter semantic check certifies **396consequences of shorter identity partial maps** and leaves **2,084not certified**. The frozen count is preserved, with no claim of2,480independent new relations. No cipher law is identified or excluded.

## Freeze, clock and input scope

Owner/orchestrator Tier1; conservative start **2026-10-28T21:09:26UTC**, cap **10,800 measured awake seconds**, including publication. The owner-declared never-sleeping Mac uses a persistent Python monotonic baseline, with elapsed UTC charged conservatively by Node. [Clock](../results/passage_map_group_structure_20261029/CLOCK.jsonl). No power/event logs or settings were examined. Protocol frozen **{fr['utc']}**, SHA-256 **`{fr['protocol']['sha256']}`**, before new Eye statistics. [Protocol](../results/passage_map_group_structure_20261029/PROTOCOL.json), [freeze](../results/passage_map_group_structure_20261029/FREEZE.json).

The scientific Eye input is exactly the **18 canonical maps** in the committed detector replay. The unchanged detector replays **36/36directed and18/18canonical** results exactly against the previously saved INPUT packet, used only for that requested check and the requested frozen block-null generator. No raw Eye file was read or hashed. Saved EYE_SCORES supplies context; it does not itself contain the maps. Every structural calculation uses the saved maps. No new detection rule, plaintext, language scorer or unknown cipher key is introduced. [Replay](../results/passage_map_group_structure_20261029/REPLAY.json), [maps](../results/passage_map_group_structure_20261029/MAPS.json).

The frozen inferential menu has **8 endpoints ×5comparators =40**, retained even when affine or pooled endpoints are unavailable. Inclusive add-one tails and Bonferroni40 give minimum corrected probability **40/8193={40/8193:.9g}**, below the requested.005. Exactly8,192sets were fixed for the block, random and supplied-affine cohorts. Pooled-law cohorts target the same count but stop at65,536packets or1,800seconds/law; scarcity is reported rather than sampling passages repeatedly. Attained counts below7,999 cannot meet.005resolution at this correction, so their numerical ranks are descriptive and p-values unavailable. All target maps and earlier structure were exposed historically; this is no holdout or independent cipher discovery.

Independent synthetic generation/enumeration overlapped the pilot to conserve elapsed time. The completion-free Eye calculation began once the pilot had already failed, before its remaining random cases finished. No Eye affine solve occurred. The original protocol is preserved. A prospective [word-enumeration clarification](../results/passage_map_group_structure_20261029/WORD_ENUMERATION_CLARIFICATION.json), before the first structure statistic, fixes an important partial-map issue: free cancellation changes domains, so distinct-map counts include unreduced words. Relation counts separately exclude immediate inverse backtracks and whole-word timed identities. The later syntactic and strict semantic audits are explicitly post-observation, receive no new discovery p-value, and leave the frozen primary count unchanged. An early commentary summary wrongly treated all timed syntax as positional proof; the strict audit corrects that overstatement before publication.

## Affine pilot and skipped Eye affine test

The exact CP-SAT model uses83all-different field coordinates, nonzero per-map multipliers and modular affine equations, with legal normalization φ(0)=0,φ(1)=1. Exact integer products and quotient equations avoid approximate arithmetic. Maximum-subset optimization chooses enabled maps; independently verified SAT witnesses are saved. Cycle/path filters use possible multiplier orders1,2,41,82. The initial frozen cap is **5seconds/case**, within the owner's60second ceiling; failure at5seconds does not establish failure at60seconds or under another solver. No tuning or case substitution was made after these results.

| Pilot | Cases | Required result achieved | Solver statuses |
| --- | ---: | ---: | --- |
| Random affine, including translations and −1 |32|**{pil['summary']['affine']['success']}/32 exact φ up to affine equivalence**|3OPTIMAL,29UNKNOWN|
| Affine with3corrupted maps |32|**0/32 maximum subsets proved**|22FEASIBLE,10UNKNOWN; largest selected subset1|
| Random partial bijections |64|**52/64 proven UNSAT**|52INFEASIBLE,12UNKNOWN|

The supplied planted φ independently certifies **≥15compatible maps in32/32corrupted cases**; that is an oracle check, not a recovered maximum. Per-map source domains and lengths are matched exactly. Arbitrary random affine images cannot also be assumed to retain all the Eye range and cross-overlap sets; this mismatch is disclosed and further prevents a claimed full matched-power pass. The random primary structural control below does preserve every support-set intersection.

**Pilot FAIL.** All18, A–E, W1→E2, maximum subset, dihedral and cyclic affine-solver results are **UNAVAILABLE / NOT RUN**. Maximum compatible subset size is **unknown**, not0. No fitted Eye φ or Eye affine coefficients are saved. [Pilot](../results/passage_map_group_structure_20261029/PILOT.json), [stage3status](../results/passage_map_group_structure_20261029/AFFINE_STAGE3_STATUS.json), [model audit](../results/passage_map_group_structure_20261029/AFFINE_MODEL_AUDIT.json). An independent full83-cycle control caught and corrected a translation-filter omission; no partial pilot/map domain exceeds30, so every original pilot outcome is unchanged and none is regraded.

## What the degree83 theorem does and does not say

83is prime: none of2,3,5,7 divides it. For q≥2,d≥7 the projective sum is≥127, and q≥83,d≥2 gives≥84. Exhaustively checking q=2..82,d=2..6 leaves only the integer solution q82,d2, but82=2×41is not a prime power. Therefore83is not(q^d−1)/(q−1) for any prime power q,d≥2. [Finite arithmetic certificate](../results/passage_map_group_structure_20261029/DEGREE83_PROOF.json).

Galois/Burnside and the finite-simple-group classification then leave affine subgroups, A83andS83 as the **transitive** degree83groups; the exceptional prime degrees11and23do not apply. See Jones and Zvonkin, [section1](https://arxiv.org/html/2106.00346v2#S1). This is a classification of full transitive groups, not of partial passage maps. If a future validated test proves affine incompatibility, any **transitive** completion must be A83orS83. The present union graph permits intransitive completions, and the affine gate failed; therefore neither premise is established here.

Every arrow joins vertices in the same union component. Conversely, completing each partial injection independently within each component is always possible, because unused sources and unused images have equal counts. The saved completion verifies every original arrow and has orbits **81,[28],[35]** by independent BFS of generators and inverses. Every orbit of every completion is a union of those components. Explicit unused-entry changes realize every coarsening:81+2,82+1fixing either singleton, and a transitive83completion. Thus both transitive and intransitive groups are concretely possible; see [coarsening witnesses](../results/passage_map_group_structure_20261029/COMPLETION_COARSENINGS.json). Both parities of a generator's full completion remain available through swapping unused images. Closed-cycle parity is not full-generator parity. [Completion witness](../results/passage_map_group_structure_20261029/INTRANSITIVE_COMPLETION.json).

## Per-map structure and finite inverse monoid

Indexing is zero-based on83labels and the historical nine-message order; path length means number of arrows. The only fully closed cycle is a fixed point in extra map0. All other components are open paths, the longest having6arrows. Every closed restriction has even parity; this gives no parity of a full completion.

| Map | Messages / offset | Window length / domain size | Closed-cycle lengths | Open paths: length×count | Closed parity |
| --- | --- | --- | --- | --- | --- |
{chr(10).join(maps)}

All maps together touch81labels. The length≤4 inverse-monoid truncation has **{eye['distinct_maps_ge10_all']}distinct partial maps with domain≥10**, including the empty-word identity; **{eye['distinct_maps_ge10_extra']}** have a word involving at least one extra map. These are exact maps, not hashes used as equality tests. Distinct counts include unreduced words. Identity counts are oriented syntactic words, so inverses, rotations, conjugates and correlated copies are not independent observations. All **{eye['identity_words_all']}** retained identity words have length4 and involve extras; direct positional exclusions by length1..4 are **{eye['excluded_positional_by_length']}**, and immediate-backtrack exclusions are **{eye['excluded_backtrack_by_length']}**. The numeric noncommutation count **119/173defined comparisons** repeats the historical extras-dependent endpoint; it is not new independent evidence. [Structure](../results/passage_map_group_structure_20261029/EYE_STRUCTURE.json).

The independent pair-composition audit reproduces all2,480words. Its syntactic grouping is not sufficient: a timed word can act on labels outside the aligned interval and need not be identity on that whole domain. The strict check requires shorter partial maps to be identity on their entire domains; it certifies288conjugate and108product consequences, leaving2,084not certified, including470whose factors only fix the observed restriction. Those2,084are not claimed independent. Unordered saved arrows do not identify which labels occupy a positional overlap. No complete monoid, group order, presentation, proof of positional origin for every agreement or minimal independent relation basis is claimed. [Strict semantic check](../results/passage_map_group_structure_20261029/STRICT_RELATION_AUDIT.json). [Provenance audit](../results/passage_map_group_structure_20261029/RELATION_PROVENANCE_AUDIT.json).

## W1→E2 stepping and context charts

For offsets−25,+5,+10,+40, the −25and+10maps have one jointly defined two-order composition: at x17, −25then+10gives0, and +10then−25gives10. Thus no permutation g can have all four as restrictions of powers g^k, **for any exponents**, including offset/5 and any common exponent shift. The arithmetic gcd5does not identify a physical step. The +5map squared and +10map have0jointly defined comparisons, so that tempting equality alone supplies no test. [Full composition table and witness](../results/passage_map_group_structure_20261029/W1_E2_POWERS.json).

This does not refute different context charts or a coset h∘g^k; those need not commute. In the optional chart exercise, noncommutation proves at least3base permutations are needed, and identity plus18independent completions constructs an upper bound19. A star packing with one common identity base needs18different target charts; all18conflict pairwise in that restricted packing. The global minimum with arbitrary source and target charts is not solved: **3≤B≤19**. [Chart bounds](../results/passage_map_group_structure_20261029/CHART_BOUNDS.json).

## Matched controls and empirical comparisons

The primary random cohort preserves every map's exact domain and range support sets, hence **all within-domain, within-range and cross-domain/range set intersections**; each map's pairing is independently uniform. The supplied-affine positive cohort retains source domains and lengths and uses random φ with slopes1,−1and random nonzero values. Neither is a selected-passage detector null. Both contain8,192sets.

The block cohort uses unchanged step60independent Sampler, eight dispersed legal starts,65,536burn-in and256thinning,1,024retained draws/chain. Every generated packet checks exact counts, opening tree, no doubles and common block relabeling. The unchanged detector then supplies all canonical passages, including extensions under the historical exact-A–E rule. Only extras-dependent statistics are compared; A–E-only statistics are not assigned p-values. New cohort certification **{'PASS' if diag['passed'] else 'FAIL / UNCERTIFIED'}**:

| Diagnostic | Max rank/folded Rhat | Bulk ESS | Tail ESS | Pass |
| --- | ---: | ---: | ---: | --- |
{diagnostic}

Passing these diagnostics is empirical evidence about mixing, not a mathematical stationarity bound or a proof that Monte Carlo ranks are exact. Previously certified step60mixing does not silently certify a failing new cohort.

Fresh P2plants reuse the step60edited-source mechanism, exact opening tree,12%independent substitutions, unchanged laws and9pinned public books. Natural200-character windows are drawn with replacement under new seeds. Every message is checked by exact supplied-key decryption, and packets retain the no-double property and all36opening relations. Detected passages are pooled in exact window-length bins and consumed once in FIFO order; each completed set has18maps and exactly the Eye length multiset. Positions and source-packet IDs are retained, so timed exclusions never join different packets. Pooling independent keys and unmatched support overlaps strongly limits any cipher interpretation.

| Law | Fresh packets | Detected passages | Matched18-map sets | Exactly replayed characters | Minimum corrected rank |
| --- | ---: | ---: | ---: | ---: | ---: |
{pools}

The per-law cap is checked at128packet boundaries; actual durations are{po['cycle83_swap1_100']['seconds']:.3f}and{po['nonabelian_letter_permutations']['seconds']:.3f}seconds, a bounded single-batch overshoot disclosed in IMPLEMENTATION_NOTES.json. The overall three-hour hard cap remains respected. The target8,192sets is not attained for these laws within the frozen cap. Both exceed the requested128sets, but they lack.005corrected resolution; p-values are unavailable, and no extra bootstrap, reused passage, invented hit or reduced correction is substituted. Exact passage-length bin counts and unused shortages are retained in each POOLreceipt.

The following table compares the **frozen2,480whole-word identity count**, including the inherited identities identified later. Intervals are2.5%–97.5%control quantiles. For the Eye every identity involves extras, so the extras-dependent observed count is also2,480.

| Comparator | Sets | Median identities | Control interval | ≥Eye | Raw / Bonferroni40 |
| --- | ---: | ---: | --- | ---: | --- |
{chr(10).join(table)}

The frozen word count differs from independent random pairings of the same support sets:2,480versus median2, with correctedp0.00488222. This shows reuse of label relations in the selected maps, not a small generated group. Labels28/35are absent by construction in that random control, so their absence alone is not evidence against chance. The supplied-affine positive sets are always affine by construction; their low tail rank tests that particular source/multiplier prior and does not decide the existence of an affine completion. The block and pooled-law ranks are not valid rejection p-values under the frozen validation rules.

All7available frozen scalar endpoints, their tails, exact exceedances, descriptive ranks and corrected values appear in [COMPARISONS.tsv](../results/passage_map_group_structure_20261029/COMPARISONS.tsv). The eighth affine maximum endpoint remains unavailable everywhere. A raw count difference can reflect repeated positional evidence or different source/support selection; it does not rescue the failed affine pilot, make the2,480correlated words independent, or identify a cipher family. The clean positive finding is the explicit single-permutation power obstruction; the completion witness establishes the precise intransitive option.

## Verification, preservation and delivery

A separate exhaustive Python enumerator agrees with C++on **48/48finite word cases**. A slow own-worker prefix was stopped through its tool session, optimized without changing inputs, and replayed exactly. Its preserved prefix and later full-core replay audits prevent silent sample substitution. The affine model checks576true slope filters plus full-translation, contradictory-two-fixed-point and empty controls. The independent relation audit checks all2,480retained Eye words. Supplied-key plant checks cover every generated character; a separate physical card-path replay covers saved synthetic audits. [Checks](../results/passage_map_group_structure_20261029/CHECKS.json), [reproduction](../results/passage_map_group_structure_20261029/REPRODUCE.md), [generated manifest](../results/passage_map_group_structure_20261029/GENERATED_MANIFEST.json).

One executor, no subagents. At most6active worker threads/processes; Node uses V8pool1and UVpool1, CP-SAToneworker, numerical-library threads1; helpers are awaited or stopped through their own sessions. A failed exact-name pkill request could not enumerate processes and touched none; no unrelated process was inspected or changed. All task/temp/cache/bulk writes are repository-local under the isolated task worktree. The standard Python alias was absent, so the explicitly provided venv interpreter was used. No installation was needed. No private fixture, scratch search, historical answer, raw Eye file, game/saves/login/contact/external research post, persistent settings or power/event logs were accessed. Recovery gate98%plus proven equivalence remains unchanged; zero gate credit and no Tier2promotion. AGENTS.mdreceives no Completed section, historical receipts/sources remain intact, and pending idea rows are folded if present.

NEXT: {NEXT}
'''
 note=polish(note)
 (ROOT/'notes/PASSAGE_MAP_GROUP_STRUCTURE_20261029.md').write_text(note)
 # Fold only explicitly named pending ledger files; never traverse unrelated inputs.
 pending=ROOT/'notes/pending';folded=[]
 if pending.exists():
  for path in sorted(pending.glob('*_IDEAS_ROWS.md')):
   folded.append((path.name,path.read_text()));path.unlink()
 ideas=ROOT/'notes/IDEAS.md';old=ideas.read_text();anchor=old.find('\n## ');assert anchor>=0;old=old[anchor:]
 if old.startswith('\n## Passage-map group structure — October 29, 2026'):
  following=old.find('\n## ',3);assert following>=0;old=old[following:]
 summary=f'''On October 29, 2026, the eighteen saved passage maps were studied as partial rearrangements of the eighty-three symbols.
They connect eighty-one symbols while leaving two untouched, and a checked completion keeps those two symbols fixed.
The four offsets between West One and East Two cannot all be powers of one rearrangement because two compositions disagree at a known symbol.
The control sampler narrowly failed its mixing check, and the affine solver recovered only three of thirty-two planted labellings and did not earn an Eye test.
No readable Eye text appeared, and the next task is to validate a faster affine solver entirely on fresh artificial maps.

## Passage-map group structure — October 29, 2026

Owner/orchestrator Tier1; start21:09:26UTC October28, three-hour monotonic cap. Frozen Bonferroni40, target8192sets/control. No Eye affine/key/plaintext fit, readable output, recovery-gate credit or Tier2promotion. [Full report](PASSAGE_MAP_GROUP_STRUCTURE_20261029.md), [all comparisons](../results/passage_map_group_structure_20261029/COMPARISONS.tsv).

| Date / tier / ID | Hypothesis and expected observation | Test | Result and numerical receipt | Limits |
| --- | --- | --- | --- | --- |
|2026-10-29 / Tier1 / PMG-affine|One relabelling makes all passage maps affine.|Exact CP-SAT and maximum subset;32affine,32corrupted,64random pilots.|**UNCLEAR / pilot FAIL:**3/32exact coordinates,0/32proved maxima,52/64random UNSAT; all Eye subsets and maximum size unavailable.|5-second initial caps; no post-failure Eye solve or family exclusion.|
|2026-10-29 / Tier1 / PMG-orbits|Every completion must be transitive on83labels.|Union graph and constructive componentwise completion.|**NOTHING for forced transitivity:**81+1+1,untouched28,35; verified intransitive completion with exact orbits.|Other completions may join components; affine/A83/S83question remains unknown.|
|2026-10-29 / Tier1 / PMG-relations|Short words add algebra beyond timed overlaps.|All inverse-monoid words through length4 and matched controls; independent provenance audit.|**UNCLEAR:**2480frozen identity words;396certified shorter-identity consequences,2084not certified;1491distinct maps domain>=10,1436extras-dependent.|Post-observation strict check corrects a syntactic-overlap overstatement; no independence or full positional-provenance claim.|
|2026-10-29 / Tier1 / PMG-powers|W1→E2offsets are powers of one step.|Defined compositions for−25,+5,+10,+40.|**NOTHING for one permutation:**at17,−25/+10orders give0versus10; arbitrary common powers impossible.|Context charts/cosets remain possible; gcd5is no identified step.|
|2026-10-29 / Tier1 / PMG-controls|Selected map structure differs from random and supplied-key P2laws.|8192block/random/affine sets; exact-length pooled fresh plants.|**UNCLEAR:**block certification {'PASS' if diag['passed'] else 'FAIL (bulk ESS386.17<400)'};P2sets{po['cycle83_swap1_100']['sets']}/{po['nonabelian_letter_permutations']['sets']},pooled pvalues unavailable at40-way.005resolution; frozen ranks in linked table.|Independent-key pooling and inherited identities prevent cipher exclusion; no readable text.|

NEXT: {NEXT}
'''
 for name,text in folded:summary+='\nIntegrated pending '+name+'\n\n'+text+'\n'
 ideas.write_text(polish(summary)+old)
 put(OUT/'HOUSEKEEPING.json',dict(pending_folded=[n for n,t in folded],daily_summary_full_sentences=5,AGENTS_unchanged=True))
 mpath=ROOT/'data/research-map.json';data=read(mpath);node=next(n for n in data['nodes'] if n['id']=='idea-marathon-five-passage-groupoid')
 node.update(title='Passage maps: intransitive completion, no common power; affine pilot fails',description='Extend the18saved passage maps with exact finite words, degree83group classification, an intransitive completion witness and synthetic affine power checks.',rule='Frozen40comparisons,8192target sets/control; exact affine gate32planted+32corrupted+64random. Enumerate inverse-monoid words through4, remove timed/inverse identities and disclose their inherited consequences.',observed=f'81+1+1components,untouched28/35; verified intransitive completion. W1/E2maps do not commute at17,so no common-permutation powers. Affine3/32exact,corrupted0/32proved maxima,random52/64UNSAT; Eye affine/max subset unavailable.2480short identities,396certified shorter-identity consequences and2084not certified. P2pooled sets{po["cycle83_swap1_100"]["sets"]}/{po["nonabelian_letter_permutations"]["sets"]}; no readable text.',limits='Partial maps do not determine a full group. Pilot fails; no affine/A83/S83conclusion or maximum subset size. Timed syntax does not certify off-overlap label actions; shorter-identity consequences and unresolved words are separated. Pooled independent-key laws have insufficient attained corrected resolution and unmatched support overlaps; no cipher identification, exclusion or recovery credit.',next=NEXT,revisitWhen='A fresh synthetic exact affine/subset solver passes the whole frozen pilot, or a genuinely new completion-independent relation survives identically computed matched controls.')
 for rel in [dict(path='notes/PASSAGE_MAP_GROUP_STRUCTURE_20261029.md',label='Degree83 structure, failed affine pilot and all controls'),dict(path='results/passage_map_group_structure_20261029/INTRANSITIVE_COMPLETION.json',label='Exact81+1+1orbit completion witness'),dict(path='results/passage_map_group_structure_20261029/W1_E2_POWERS.json',label='Explicit obstruction to any common-permutation powers')]:
  if rel['path'] not in [r['path'] for r in node['evidence']]:node['evidence'].append(rel)
 for field in ['description','rule','observed','limits','next','revisitWhen']:node[field]=polish(node[field])
 mpath.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n');print('report and ledger written',flush=True)
if __name__=='__main__':{'diagnostics':diagnostics,'compare':compare,'report':report}[sys.argv[1]]()
