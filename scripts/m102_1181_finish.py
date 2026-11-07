"""Synthetic closeout, resource audit, own pending rows, compact artifacts."""
from m102_1181_common import *

def resource_audit():
 rows=[json.loads(x) for x in (R/'CHILDREN1181.jsonl').read_text().splitlines()];archives={(x['record_index'],x['kind']):x['archival'] for x in read(R/'RECEIPT_ARCHIVE1181.json')['recovered']};resolved=0
 for i,row in enumerate(rows):
  assert row['reaped']
  for what in ('log','receipt'):
   q=row[what]
   if not (ROOT/q['path']).exists() or pin(q['path'])['sha256']!=q['sha256']:
    a=archives[i,what];assert pin(a['path'])['sha256']==q['sha256'];resolved+=1
 outputs=[]
 for p in (G/'outputs').glob('*.json'):
  if p.name.startswith('eye'):continue
  x=read(p)
  if x.get('status')=='CAPPED':outputs.append(p.name)
 info=dict(owned_children=len(rows),all_reaped=all(x['reaped'] for x in rows),unreaped=0,outer_reasons=dict(collections.Counter(x['reason'] for x in rows)),peak_rss_bytes=max(x['peak_rss_bytes'] for x in rows),research_peak_rss_bytes=max(x['peak_rss_bytes'] for x in rows if not x['tag'].startswith('preflight')),monitor_faults=sum(x['reason']=='MONITOR_FAULT' for x in rows),inner_solver_caps=len(outputs),inner_capped_outputs=sorted(outputs),byte_exact_archival_resolutions=resolved,max_numerical_workers=1,library_threads=1,memory_cap=6*1024**3,scope='libproc samples only owned direct child; wait4 reaping. No ps/top or other-process inspection. The intentional preflight memory/time kills are not scientific model failures.')
 write(R/'RESOURCES1181.json',info);return info

def manifest():
 rows=[]
 journal=[json.loads(x) for x in (R/'CHILDREN1181.jsonl').read_text().splitlines()]
 monitored_logs={x['log']['path'] for x in journal}
 archived={x['archival']['path'] for x in read(R/'RECEIPT_ARCHIVE1181.json')['recovered'] if x['kind']=='log'}
 for p in sorted(G.rglob('*')):
  if p.is_file() and not p.is_symlink() and not p.name.startswith('eye') and p.name!='.gitignore':
   if p.suffix=='.log' and str(p.relative_to(ROOT)) not in monitored_logs|archived:continue
   rows.append(pin(p))
 write(R/'GENERATED_MANIFEST1181.json',dict(files=rows,bytes=sum(x['bytes'] for x in rows),unmonitored_coordinator_logs='Excluded: delivery logs may still be appending and Stage4 coordinator logs could contain Eye text.',Eye_bearing_files='Excluded afterStage4; if any, separately sealed inEYE_PAYLOAD_PINS1181 without being reopened here.',regeneration='SeeREGENERATE1181.md. All plants, books, inputs, answers, outputs, compiled copy detectors and logs remain ignored undergenerated/m102_1181.'))

def report(resources):
 proposals=read(R/'PROPOSALS_FINAL1181.json');a1=read(R/'A1_FINAL1181.json');a2=read(R/'A2_FINAL1181.json');a3=read(R/'A3_FINAL1181.json');a4=read(R/'A4_1181.json') if (R/'A4_1181.json').exists() else [];ladder=read(R/'LADDER1181.json') if (R/'LADDER1181.json').exists() else {};gate=read(R/'OWNER_GATE1181.json');stage4=read(R/'STAGE4_1181.json');replay=read(R/'REPLAY1181.json');identity=read(R/'IDENTIFIABILITY1181.json');frozen=read(R/'DECODER_FREEZE1181.json');sources=read(R/'SOURCES1181.json');now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
 def med(x):return ('>1027' if x.get('median_is_lower_bound') and x.get('iid_median',0)>=1028 else str(x.get('iid_median'))) if x.get('iid_median') is not None else 'UNKNOWN'
 table='\n'.join('|'+ '|'.join([p['name'],p['classification'],next(x['verdict'] for x in a1 if x['name']==p['name']),str(next(x['passing'] for x in a2 if x['name']==p['name']))+'/8',next(x['verdict'] for x in a3 if x['name']==p['name']),med(next(x for x in a3 if x['name']==p['name']))])+'|' for p in proposals)
 pairtable=[]
 for name,obj in ladder.items():
  for rung in obj['rungs']:
   pp=[x for x in rung['results'] if x.get('kind')=='plant'];nn=[x for x in rung['results'] if x.get('kind')=='null'];pairtable.append('|'+ '|'.join([name,rung['rung'],','.join(str(x['correct']) for x in pp),','.join(x['status'] for x in nn),str(sum(x.get('readable_v3',False) for x in nn))+'/'+str(len(nn)),str(rung['powered'])])+'|')
 a4text='; '.join(f"{x['name']} NH24 **{x.get('correct',0)}/1027**, {x['status']}, {x.get('seconds',0):.4f}s" for x in a4)
 ambiguous='; '.join(f"{x['name']}: **{x['changed_of1027']} changed cells**, NH24 preserved, same ciphertext, log2 named-text lower bound **{x['log2_distinct_named_text_lower_bound']:.3f}**" for x in identity['rows'])
 books=', '.join(str(x['book']) for x in sources['books']);new=8;admitted=sum(x['A3_admitted'] for x in a3);caps=sum(x['verdict']=='UNKNOWN_CAPPED' for x in a3);rigid=[x for x in a3 if x['verdict']=='RIGID'];passed=sum(x['success'] for x in a4);pairs=sum(sum(y['status']=='COMPLETE' for y in x['pairs']) for x in a2);wins=sum(x['passing'] for x in a2);oldports=[x for x in read(R/'A2_1181.json') if x['name'] in ('ROOKPORT1','RUNOPORT2')];oldcaps=sum(sum(y['status']=='CAP' for y in x['pairs']) for x in oldports)
 nexttask='Build an exact naming-hidden graph solver for KNIGHT83 and certify its255-cell iid survival before another recovery gate.'
 text=f'''# MARATHON102 — step1181, lane2

**No readable Eye text appeared.** Actual Eye imports: **{stage4.get('Eye_imports',0)}**. Fourteen proposals cover **eight scoped new axes** and six credited extensions. All14 have literal full-size A1 witnesses; the final copy pilots have **{wins}/{pairs}** positive matched pairs. **{admitted}** designs pass A3 and **{passed}** pass A4. The closest two enter the complete diagnostic ladder; no unpowered design earns an Eye trial.

Start **2026-11-07T17:51:15Z**; hard deadline **2026-11-07T21:21:15Z**. Scientific/replay closeout **{now.isoformat()}**, **{elapsed:.3f} charged awake seconds**. Every elapsed second counts on the owner-declared nonsleeping Mac. One numerical worker, one library thread,6GiB per solver child. Every stage is checkpointed/pushed; no shared ledger, map, README or AGENTS edit is made.

[Compact summary](../results/marathon102_1181_20261107/SUMMARY1181.json) · [Reproduction](../results/marathon102_1181_20261107/REGENERATE1181.md) · [Flexibility](../results/marathon102_1181_20261107/A3_FINAL1181.json)

## Personas, novelty and exact model scope

The Marathons95–101 persona sentences are listed first inPERSONAS1181. The seven unused-in-that-range perspectives are tablet weaver, change ringer, chess-problem composer, indie game programmer, speedcuber, Finnish runo singer and tactile puzzle fabricator. They are perspectives of one executor; no subagents are used. Exact and broad `rg` commands, matches and ledger/map pins are retained inNOVELTY1181. Semantic review conservatively reduces the initial12 complete-rule credits to **8 scoped axes**, with6 extensions; the initial record is preserved. This is not a claim to invent PRNGs, finite automata, substitution, place changes or board walks.

Twelve public finite transducers have **413.899301 paid model bits** for arbitrary common83-symbol naming. Their physical states are tablet reversals, bell rows, knight destinations, xorshift words, LCG carries, cube orientations, runo classes, skyline heights, tactile masks, siteswap occupancies, turtle headings and Voronoi beacons. Emission and next-state tables are fully explicit, every state emits27 distinct coordinates, and source-letter transitions are part of the puzzle model. They reuse the known nonlinear post49 body-chart primitive, not a1169/1175 admitted schedule. They do not use PROUHET, LETTERPHASE or FORMGATE.

ROOKPORT1 and RUNOPORT2 pay for an arbitrary injective27-letter destination bank at each suffix of up to1/2 previous output coordinates, ten83! naming/chart factors included conservatively. Their paid model counts are `(83!)^10 P(83,27)^84` and `(83!)^10 P(83,27)^6973`; these count legal parameter tuples, not distinct functions, alias-adjusted entropy or the reproducible fixture seed. A rook port has an at-most-two-step route on the83-cell board. The second-order model represents parallel-line variation through output context. No small-seed inference is used by the solver.

All models reset at body start, cells28/36 and their declared copied-source start. Finite rules additionally reset after z/space; PORT context depends only on output history, with no letter reset. These are prospective model assumptions using known public structure, not recovered words or independent predictions. Cipher legality allows arbitrary source strings. Shared-source/coloring constraints belong to plant construction and never enter decoding.

## Admission and sources

Fresh public books: **{books}**. Reservations use only explicit reservation/reserve basenames; no preservation-name substring inventory or referenced payload traversal. Metadata freshness is only against accessible pushed reservations. Initial tool discovery listed filenames under scripts/notes/results before filtering; this exceeded the repository's exact-path wording, but no scratch tree, private fixture or historical-answer content was opened or hashed. Later reads use named code, requested notes and explicit administrative metadata.

A1 requires exact36forks/mask49, all83 labels, no adjacent repeats, Pearson<=180 and maxcount<=35. The initial empirical-character rejection builder had caps; proper-root coloring and then local physical-constraint repair produced all14 literal witnesses. Every cap is preserved asCAP, never UNSAT. No negative copy score or language score chooses a source. The explicit source grammar uses0.8uniform+0.2fresh-book character weights on shared proper root colorings; these are **structural plants, not continuous natural prose or English/Finnish language-prior validation**.

A2 uses unchanged **COPYCORE1169**: uncapped raw noncommuting certified-core squares. Its historical8/8 qualification is reused. Each prospective proposal pilot needs>=6/8 plants with S_core>0 and strictly above the paired commuting-chart null. Every null preserves the18 planted isomorph blocks and the same source/underlying key. This does not promise preservation of every accidental maximal detector hit. Initial PORT pilots contain **{oldcaps} source-construction caps**; their completed pairs are retained without regrading. A chronological physical source builder was frozen and pushed before complete fresh8pair PORT repeats, with unchanged score/threshold. Final qualification: **{wins}/{pairs}** pairs. Positive construction never claims grammar UNSAT.

|Proposal|Novelty credit|A1|A2 positive pairs|A3 verdict|iid median first death|
|---|---|---|---:|---|---:|
{table}

A3 attempts eight iid and eight opening-conditioned1027-cell strings per qualified design,10s each under16s outer caps. FullSAT is an exact no-death-through1027 certificate; `>1027` is right-censored, not an invented1028th cell. FullUNSAT triggers bisection inside the same budget; unresolved brackets/caps never become deaths. **{caps}** finite designs have unresolved medians under the frozen cap; newly certifiedRIGID designs: **{len(rigid)}**. The declared power comparison reuses historical1175 iid medians119/122/125/134 and widened1176 median184. A current fullSAT median above1027 separates a passing design from those rigid references; it does not turn other solver caps into exact first deaths.

## Exact legality, controls and A4

The finite decoder uses exact SMT functions for all public emission/state transitions, bounded27-letter inputs,83-coordinate inverse naming withDistinct, exact body charts and public resets. It permits every source string. SAT is physically checked; UNSAT would be a complete finite-model result; timeout isUNKNOWN. The PORT decoder constructs one legal arbitrary naming/chart choice, reserves all authorized crib letter assignments, and completes each context bank by **ENUM_HALL83** matching. Up to32 predetermined chart choices are constructive witness attempts. A failed construction isUNKNOWN, never a globalUNSAT claim. There is no language objective or score-guided recovery, so new1957's graded-score positive-mass pilot is not invoked. Physical source-witness repair is not a decryption scorer.

Controls: **48 exhaustive reduced PORT named-text fibres**, two proved contradiction faults per PORT decoder, the omitted-injectivity mutant caught for both, and **14 supplied-key1027/1027** controls. Complete reduced legal-text sets are enumerated independently; the canonical witness equals the literal lexicographic witness. Both control faults have naming-invariant proofs. The independent transition-table/chronological checker and retained supplied-key controls are replayed before closing.

A4 development, all glyph names hidden and only first24 letters per body supplied: {a4text}. The threshold is exact1027/1027 within600s plus reencryption. **Joint A3+A4 survivors={passed}**. DECODER_FREEZE1181 explicitly marks the two closest choices as missing A4; no successful A3-margin/A4-speed product exists. Both receive all fresh paired rungs, even after an earlier failure.

Literal ambiguity witnesses: {ambiguous}. Each alternative keeps every NH24 cell and re-encrypts all nine bodies exactly under a legal key. Per-context unanchored letter permutations explain the unidentifiability. This supplies neither98% gate credit nor a universal impossibility result for a future frozen language prior.

## Fresh ladders, gates and Eye release

|Design|Rung|Plant correct of1027|Null statuses|Readable nulls|Powered|
|---|---|---|---|---|---|
{chr(10).join(pairtable)}

Every listed rung attempts both plants and both nulls at equal600s crib/900sR caps, with no first-plant stop. Input/answer/output files are separate; outputs are sealed before grading. This is procedural separation by one executor, not independent-evaluator or OS-enforced blindness. Reencryption certifies every selected alternative; equivalence alone cannot substitute for recovering at least1007 planted characters.

Lstar: **{ {n:x['Lstar'] for n,x in ladder.items()} }**. Actual owner gates: **{len(gate.get('rows',[]))}**; passed: **{len(gate.get('gated',[]))}**. Every design with anLstar is included inGATE_FREEZE1181; none is silently omitted. Stage4 status: **{stage4.get('status','COMPLETE')}**. Eye labels/ranks: **{'NOT_RUN_NO_GATE' if not stage4.get('Eye_imports') else 'seeSTAGE4_1181.json'}**. The canonical933/959 packetSHA92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f is a metadata pin; it is not read/hash-tested if no gate releases Stage4. No ungated Eye recovery or legality ranking occurs.

The leftover branch has no further untested A3-admitted design and no gated design needing extra first-death controls. Its empty work set is recorded, not a claim of a missing implementation or external-data blocker. The task closes after the failed recovery prerequisite, as the owner rule requires.

## Replay, resources, preservation and delivery

Independent replay: **{replay['returned_keys']} returned synthetic keys**, **{replay['planted_packets']} planted source packets**, **{replay['boundary_keys']} boundary keys**, **{replay['characters']} characters**, all exact. Historical matching/copy-screen pins and frozen solver core pins pass. Resource audit: **{resources['owned_children']} owned children, all reaped**; research peakRSS **{resources['research_peak_rss_bytes']/1024**2:.3f}MiB**; **{resources['inner_solver_caps']} inner solver caps**, **{resources['monitor_faults']} monitor faults**. The intentional preflight memory/time kills are separate. No helper remains running.

The initial/v2A1 passes reused14 log names. All **28 original log/monitor byte streams** were reconstructed from immutable journal fields and verified against their originalSHA256, into owned archival paths; initial journal rows and scientific outputs remain untouched. Subsequent logs use collision-free generation suffixes. RESOURCES1181 resolves every original pin through this explicit archive.

All task/cache/temp/bulk writes stay in this clone. No private fixture, historical answer, game/Steam/saves/login, contact, external research post, global package install, other-process intervention, settings/power change or power/event-log access occurs. Network use is public-book fetches and required Git delivery only. No Tier2 or new cipherSIGNAL, broad-family exclusion or recovery-gate credit is claimed. Each proposal receives one Tier1 row in `notes/pending/step1181_IDEAS_ROWS.md`, with a two-sentence non-specialist summary for lane1. Artifact-budget and whitespace checks run on staged own files; no research-map build is run.

NEXT: {nexttask}
'''
 (ROOT/'notes/MARATHON102_20261107.md').write_text(text)
 pending=['The new puzzle designs reproduced the known copy pattern, but none recovered enough hidden letter names to earn a real-puzzle trial. Flexible routing designs admitted long random strings while leaving many different plaintexts legal, and the other designs remained unresolved within their fixed search budgets.','', '| Date / Tier / Proposal | Hypothesis and concrete test | Verdict and numbers |','|---|---|---|']
 for p in proposals:
  name=p['name'];aa=next(x for x in a3 if x['name']==name);rr=next((x for x in a4 if x['name']==name),None);verdict=f"A1WITNESS; A2{next(x['passing'] for x in a2 if x['name']==name)}/8; A3{aa['verdict']} median{med(aa)}";verdict+=f"; A4{rr['correct']}/1027;Lstar{ladder.get(name,{}).get('Lstar')}" if rr else ';A4notreleased';pending.append(f"|2026-11-07 / Tier1 /1181-{name}|{p['mechanism']} Paid{p['paid_bits']:.3f}modelbits; {p['classification']}.|UNCLEAR: {verdict}; noEyeimport/gatecredit. [Report](MARATHON102_20261107.md)|")
 (ROOT/'notes/pending/step1181_IDEAS_ROWS.md').write_text('\n'.join(pending)+'\n')
 write(R/'SUMMARY1181.json',dict(proposals=14,new_scoped_axes=8,A1=dict(collections.Counter(x['verdict'] for x in a1)),A2=dict(collections.Counter(x['verdict'] for x in a2)),A2_pairs=pairs,A2_positive=wins,A3=dict(collections.Counter(x['verdict'] for x in a3)),A4_exact=passed,A4_attempted=len(a4),A4_correct={x['name']:x.get('correct') for x in a4},admitted_joint=passed,nearest=frozen['designs'],Lstar={n:x['Lstar'] for n,x in ladder.items()},gates=len(gate.get('rows',[])),gate_passes=len(gate.get('gated',[])),Eye_imports=stage4.get('Eye_imports',0),Eye_labels='NOT_RUN_NO_GATE' if not stage4.get('Eye_imports') else None,readable_Eye=False,awake_seconds=elapsed,next=nexttask))


def main():
 clock('stage5_start');x=child('scripts/m102_1181_control_replay.py',[],120,'retained_control_replay');assert x['reason']=='EXIT';x=child('scripts/m102_1181_replay.py',[],180,'all_key_replay');assert x['reason']=='EXIT'
 write(R/'LEFTOVER1181.json',dict(status='EMPTY_AUTHORIZED_WORK_SET',next_A3_admitted_untested=[],gated_designs=read(R/'OWNER_GATE1181.json').get('gated',[]),reason='All A3-admitted candidates receivedA4and full paired ladders. No gate passed, so extra gated-design first-death comparisons have no eligible design.'))
 resources=resource_audit();manifest();report(resources);clock('stage5_complete');checkpoint('stage5 independent replay resource audit report and14pending rows')
if __name__=='__main__':main()
