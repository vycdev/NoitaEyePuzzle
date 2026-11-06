"""Compact receipts, lane-one ledger, map, artifact checks and delivery."""
from m89_1103_common import *
NEXT='Derive a chart-eliminated exact shared-bank model, prove its equivalence on small cases, and price it on fresh synthetic plants.'

def skip_gate():
 clock('stage4_branch_before');eye=read(R/'MARATHON_EYE1103.json');assert eye.get('open_member_count',0)==0,'Open finite families need their price/gate stage before closeout'
 write(R/'GATES_AND_SWEEPS1103.json',dict(status='NO_OPEN_FINITE_FAMILY',fresh_gates=0,owner_gate_grade='NOT_RUN',Eye_naming_sweeps=0,Eye_selector_calls=0,top_five=[],A27_v3_scores=[],reason='Whole-class inversion failed its pre-Eye price prerequisite. The frozen finite Marathon89census has zeroEye-openmembers. Therefore there is no eligiblefamily to gate or decode.',owner_rule_unchanged=True))
 checkpoint('stage4 exact no-open-family gate and decode branch')

def main():
 if not (R/'GATES_AND_SWEEPS1103.json').exists():skip_gate()
 elapsed=clock('stage5_close_before');eye=read(R/'MARATHON_EYE1103.json');assert read(R/'INDEPENDENT_CONTROLS1103.json')['status']=='PASS';recount=read(R/'RECOUNT1103.json');assert recount['status']=='PASS'
 pincheck=[]
 for q in read(R/'PINS1103.json')['files']:
  assert sha(ROOT/q['path'])==q['sha256'],q['path'];pincheck.append(q)
 # Frozen inputs and execution instruments remain immutable after each seal.
 for name in ['INVERSION1103.json','INVERSION_FINAL1103.json']:
  for q in read(R/name)['files']:assert sha(ROOT/q['path'])==q['sha256'],q['path']
 freeze=read(R/'MARATHON_FREEZE1103.json');assert sha(ROOT/freeze['script']['path'])==freeze['script']['sha256']
 folds=fold();price=read(R/'INVERSION_PRICE1103.json');finalprice=read(R/'C1_FINAL_PRICE1103.json');prices=price['rows']+finalprice['rows'];unknown=sum(r['verdict']=='UNKNOWN' for r in prices);reduced=read(R/'REDUCED1103.json');fullchart=read(R/'C1_FULLCHART_CONTROLS1103.json');screen=freeze['by_family'];retained=freeze['retained'];summaries=eye.get('rows',[])
 corrections=[dict(issue='HistoricalOFFSET4phaseinsertionat49initiallyspecializedatearlierpostforkstart',resolution='Switch position became a design variable; historicalall351+48specializations and24reducedchecks passed before initial inversion freeze.',scientific_Eye_impact='None; Eye unopened.'),dict(issue='1102pricecallmetadatahasnoinputfield',resolution='Reconstruct the exact exposed ciphertext from the alreadyrevealedprose,namingandtruemember.32specializations agree with recorded completed verdicts.',scientific_Eye_impact='None; Eye unopened.'),dict(issue='InitialC1fixedfirstbankpointwise, narrower than requestedfreechart',resolution='Preservedoriginalfreezeandsixpricecalls. Added separatelysealedfullboundary-compatibleC1encoder,12exhaustivecases,4full-sizecontrolsand3newpricecalls. C0failurestillforbidswholeclassEyeinversion.',scientific_Eye_impact='None; noEyeclasscallauthorizedorperformed.')]
 corrections.append(dict(issue='Independent prose provenance replay compares Python tuples with JSON lists',resolution='Canonical JSON equality replaces Python container-type equality. Plaintext, source offsets, design and naming draws match exactly. No scientific output or model changed.',scientific_Eye_impact='None; post-run checker adapter only.'))
 write(R/'CORRECTIONS1103.json',dict(corrections=corrections,model_corrections_pre_Eye=True))
 anatomy=[];names=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
 if 'certificates' in eye:
  raw=read(ROOT/eye['certificates']['path'])['rows'];groups=collections.defaultdict(list)
  for row in raw:
   c=row['certificate']
   if c['type']=='EMPTY_GLYPH_DOMAIN':groups[(row['packet'],c['glyph'],tuple(tuple(z) for z in c['facts']))].append(row['member']['name'])
  for (packet,glyph,coords),members in sorted(groups.items()):anatomy.append(dict(packet=packet,glyph=glyph,facts=[dict(body=b,name=names[b],offset=t) for b,t in coords],members=members,count=len(members),explanation='One fixed glyph needs one common site, but these occupied sets are disjoint for each listed frozen member. Each single-fact deletion has a legal site witness.'))
 write(R/'CORE_ANATOMY1103.json',dict(rows=anatomy,scope='Finite retained members only. No C0/C1Eyeclasscore or broader bank exclusion claimed.'))
 manifest=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
 write(R/'GENERATED_MANIFEST1103.json',dict(files=manifest,regeneration=dict(python=PY,dependencies=['Python3.12','numpy','ortools','python-sat','clang++','node'],commands=['python -B scripts/m89_1103_stage0.py','python -B scripts/m89_1103_controls.py reduced','python -B scripts/m89_1103_controls.py historical','python -B scripts/m89_1103_controls.py plants','python -B scripts/m89_1103_stage1.py','python -B scripts/m89_1103_amend.py','python -B scripts/m89_1103_marathon.py','python -B scripts/m89_1103_eye.py','python -B scripts/m89_1103_verify.py','python -B scripts/m89_1103_close.py'],qualification='Reconstruct only in a disposable copy or a new owned output directory; preserve all frozen receipts. Initial stage0metadata audit is time-specific. Synthetic seeds and exact source downloads are recorded in controls/SOURCES. One-shot Eye guard must not be removed for a new scientific run.'),source_urls=[b['url'] for b in read(R/'SOURCES1103.json')['books']],workers=1,threads=1))
 table='\n'.join(f"|{fam}|16|{d.get('1054_REJECT',0)}|{d.get('F_F2_REJECT',0)}|{d.get('1085_REJECT',0)}|{d.get('DUPLICATE',0)}|{d.get('RETAINED',0)}|" for fam,d in screen.items())
 packettable='\n'.join(f"|{r['packet']}|{r['SAT']}|{r['UNSAT']}|{r['UNKNOWN']}|" for r in summaries)
 coretypes=recount.get('certificate_types',{});casecount=len(reduced['cases'])+len(fullchart['reduced']);res=read(R/'RESERVATIONS1103.json');settled=read(R/'SETTLED_CONTROLS1103.json')
 coretable='\n'.join('|'+str(r['glyph'])+'|'+' = '.join(f"{q['name']}[{q['offset']}]" for q in r['facts'])+'|'+str(r['count'])+'|' for r in anatomy if r['packet']=='Eye')
 note=f'''No readable Eye text appeared.

# Marathon 89: exact public-clock design inversion and finite designs — step 1103

Start **{START.isoformat()}**. One serial research worker, all numerical libraries and CP-SAT fixed to one thread. The hard cap is **12,600 measured awake seconds**; this nonsleeping Mac charges all elapsed time. Closeout begins at **{elapsed:.3f} seconds**. Stage clocks and delivery ancestry are retained in the compact receipts.

**Result: INVERSION_FAIL, followed by a complete finite unary census.** C0 and C1 remain unresolved. Neither class was run on the Eye packet or its four strict nulls, so neither has an Eye UNSAT certificate, deletion-minimal core or solution count. Zero found synthetic witnesses is not a zero-solution count. The {len(prices)} exposed unknown-design price calls contain {unknown} UNKNOWN decisions; caps are never UNSAT. The exact model/control stage is complete, but its price prerequisite fails, activating the prescribed F/F2-only Marathon branch.

## Exact classes and scope

C0 PHASE_BANK has any 27-site cyclic independent bank on the 83-site ring, a shared static chart absorbed into injective glyph sites, and one public phase insertion per body. The insertion start ranges from `[49,49,25,6,10,6,21,21,21]` through 49, after each body's last shared fork. A phase skips from the old to the new clock only when the boundary occupied banks are disjoint. At 49 the public late chart fixes its first occupied bank and rotates the quadratic-ordered complement by an arbitrary rotation, including identity. Body zero's late rotation is zero. This extends the fixed 1094 rule and all gated 1098 REED16/ROTOR4/OFFSET4 rotations; it includes all matching settled phases. Coordinates use an occupied bank anchor as zero; the common static chart is absorbed into the shared naming. No source-rank rotation is silently identified.

C1 BODY_CHART adds any static body permutation after the fork switch whose first occupied bank avoids the preceding occupied bank. It need not fix that bank point by point. The same glyph site is shared across bodies; common bank, prefix and late-chart constraints remain coupled, so this full problem does not reduce to independent per-body Hall tests. All 36 opening forks and the E1/W1 mask remain structural constraints of the source/framing. The CP-SAT model imposes every unary occurrence and global injectivity, never plaintext, source-copy equality or a language objective.

The initial C1 implementation unnecessarily fixed the switch bank pointwise. Its original definition and six price calls are preserved in INVERSION1103/INVERSION_PRICE1103. INVERSION_FINAL1103 is the corrected free-chart definition, with a new frozen encoder, new controls and three separately sealed price calls. C0 is unchanged. No C0 retuning, extra Eye permission or regrading follows from that correction. CORRECTIONS1103 also records two earlier metadata/phase adapters fixed before the first freeze and a post-run provenance checker adapter for Python tuples versus JSON lists.

## Controls and price

- **{casecount} exhaustive reduced cases**, including SAT and UNSAT for each class/version, agree with literal enumeration of all legal reduced designs and every glyph naming.
- **{settled['members']} settled-member controls**: all 351 gated 1094 geometries, all 48 gated 1098 members, and 32 sampled 1102 phase/chart members. Fixed rule-table SAT reproduces every completed exposed verdict; historical UNKNOWN calls remain UNKNOWN. The specialized literal tables include the actual phase start and late rotation.
- **Eight fresh plants from eight newly reserved public books**, four per class, are SAT with the true design fixed and their literal planted naming checked. Four additional full-size C1 controls move the first occupied bank and pass the corrected encoder. These are exposed existence controls, not owner recovery gates.
- **Eight one-cell faults**, four F and four F2, turn legal fixed-C0 packets into UNSAT exactly where the fixed bank algebra proves disjointness. They do not assert that either pair alone excludes free C0.
- Two exposed unknown-design plants and one strict synthetic-parent null were priced for C0 and initial C1, then separately for corrected C1. Each call has a 90-second solver budget and a two-solution counting pilot; construction/return overhead is also charged. **{unknown}/{len(prices)} first decisions are UNKNOWN**. No complete enumeration or justified under-ten-minute forecast exists for both classes. Thus no class-level Eye call is permitted.

## Marathon 89: eight complete finite proposals

Four previously unused persona briefs generated two proposals each: a bathymetric contour engraver, microfiche indexing clerk, pneumatic pipe-organ voicer, and ice-core thin-section preparator. They were briefed with F/F2 and the failed inversion price, not unavailable Eye cores. A focused comparison against IDEAS and the research map marks four concrete families NEW: MIRROR49, COMPLEMENT_REFLECT, RANK_FEISTEL and STRIP_TRANSPOSE. The broad public-clock and body-chart categories are prior. MINUS2, CUBIC_ROUTE, CLOSEGAP and WRAP83_TWIST are explicit extensions. PROPOSALS1103 gives each complete rule, nearest prior and concrete member-hidden decoder test. No parallel agents were used.

All eight families have 16 frozen members, **128 proposals/settings total**. The key chooses a close-long-gap bank and public body-phase bits; every bank admits lag60. The new operators reflect the clock at49, reflect complement ranks, apply two unequal-radix reversible shears, or transpose a 7-by-8 complement-rank rectangle. The other four change phase direction, route polynomial, close-gap bank or public chart at83. Full ordered tables are sealed before the Eye census. The ordered screens are 1054 on two exposed prose parents, exact simultaneous F/F2 existence with distinct glyph sites, then 1085 transport on both parents.

|Family|Candidates|1054 reject|F/F2 reject|1085 reject|Duplicate|Retained|
|---|---:|---:|---:|---:|---:|---:|
{table}

## Authorized finite unary Eye census

|Packet|SAT members|UNSAT members|UNKNOWN|
|---|---:|---:|---:|
{packettable}

The **{retained} synthetic-screen survivors have zero Eye-open members**, so zero families are kept for recovery. The independent-reset opener-stripped 933 packet is pinned to `{PACKET_SHA}` in E1/W1/E2/W2/E3/W3/E4/W4/E5 order. All conventional header events remain included. Every observed occurrence supplies an occupied-site constraint. Fixed-table SAT uses only the injective site assignment allowed by the unary permission; there is no plaintext construction, naming enumeration, selector or language score. Every finite UNSAT result has a direct checked empty-domain or Hall certificate; the certificate-type counts are `{canon(coretypes)}`. Empty-domain cores have explicit single-deletion site witnesses.

The selected Eye cores use four distinct two-occurrence facts. Each is deletion-minimal and minimum-cardinality for its listed frozen members: a single occurrence always has27legal sites. They are not asserted to exclude C0 or C1. CORE_ANATOMY1103 lists all strict-null motifs too.

|Glyph|Equal occurrence facts, zero-based|Members killed by selected core|
|---:|---|---:|
{coretable}

The four new strict Eye-parent null seeds are 1103050000–1103050003. The unchanged 1084 law preserves body histograms, lengths, forks, mask, no doubles, and all original detected spans plus borders, while changing at least30cells and the global equality pattern. Nulls carry the same kinds of facts as the eyes. These are legality results, not p-values, independent evidence for a cipher, or a broad public-clock exclusion.

**Stage 4: zero fresh gates, zero owner-gate grades, zero Eye naming/selector sweeps.** This is the required no-open-family branch, not an unfinished gate. There is no legal Eye class to rank, top-five text, A27 v3 score or readable output. No Tier2 promotion or solve claim is made. The owner 98% plus proven-equivalence rule remains unchanged.

## Independent verification, inputs and delivery

The independent checker imports no 1103 production encoder or proposal implementation. It reconstructs public tables by separate literal formulas, recounts all431old fixed-member controls, replays all eight fresh design/naming/prose draws, re-encrypts 8,216 original fresh characters and 4,108 corrected C1 characters, checks all eight algebraic faults, and replays the three strict synthetic-null seeds. RECOUNT1103 verifies every finite Eye/null domain, certificate and deletion witness, every retained serialized table, and four strict Eye-null seeds. The check uses direct literal certificates, not another capped inference run. All original pins and frozen execution instruments are preserved.

The safe committed-metadata audit covers requested steps1004 and1006–1103, explicitly parses used_ids and books, and rejects tolerant/protected aliases before content reads. It records **{res['audit']['observations']} observations**, reserves320IDs and uses eight books. Missing descriptors at audit time are `{res['audit']['missing_steps']}`; protected absences and the own not-yet-committed reservation are disclosed. Freshness is conditional on accessible metadata. Only exact public source URLs were downloaded. No private fixture, scratch search, historical Eye answer, protected op1099/ls1101/long-job science, other-clone write, game/Steam/save/login, contact/external research post, unrelated-process intervention, global install, system/power change or event-log access occurred.

All bulk, temporary files and caches are under ignored generated/m89_1103. GENERATED_MANIFEST1103 gives hashes, sizes, source URLs, dependencies, seeds and reconstruction order. Ledger handoffs are folded verbatim and deleted only after receipt; LEDGER_FOLD1103 preserves their hashes. IDEAS has Tier1 rows and five plain-English daily sentences; existing map nodes and README are updated. AGENTS.md is unchanged. Each stage is committed and pushed; concurrent pushes are handled by clean rebase. Final artifact/map tests and the measured completion clock are in FINAL_VALIDATION1103. All own research helpers exit.

NEXT: {NEXT}
'''
 (ROOT/'notes/MARATHON89_20261106.md').write_text(note)
 daily=f'''<!-- BEGIN_DAILY_STEP1103 -->
## Daily summary — November 6, 2026, step 1103

We built two exact ways to test whether public-clock puzzle designs can assign a legal site to every repeated symbol.
Small checks and planted messages passed, but every unknown-design price test ran out of its fixed time.
We therefore kept both large classes unresolved and did not run them on the real messages.
Eight smaller proposals produced {retained} fully checked settings, and none could encode the Eye Messages or any of four scrambled controls.
No readable Eye text appeared, and the next useful task is to remove redundant chart choices from the exact design model.
<!-- END_DAILY_STEP1103 -->

<!-- BEGIN_STEP1103 -->
## Step 1103 — Marathon 89 exact design inversion and finite unary census

|Date / Tier1 / ID|Hypothesis, expected observation and exact test|Result and numerical scope|
|---|---|---|
|2026-11-06 / Tier1 /1103-C0|Any independent27-site bank, postfork phase/start, shared naming and generalized1094late complement rotation should permit exact design inversion; price two exposed prose plants and one strict null.|UNCLEAR / INVERSION_FAIL: 3/3 UNKNOWN at90solver seconds, zero witnesses found, solution count unknown. Eye/null class calls NOT_RUN; no core or exclusion. [Report](MARATHON89_20261106.md).|
|2026-11-06 / Tier1 /1103-C1|Add any boundary-compatible static body chart; sharedbank/prefix/naming still coupled. Correct narrower fixed-bank draft before final price.|UNCLEAR / INVERSION_FAIL: 3oldrestricted+3correctedfull-chart price calls UNKNOWN; no justified wholeclass forecast; Eye/null class calls NOT_RUN.36total reduced cases,431settled specializations,8fresh+4chart controls,8faults pass.|
'''
 for p in read(R/'PROPOSALS1103.json')['proposals']:
  fam=p['family'];d=screen[fam];daily+=f"|2026-11-06 /Tier1 /1103-{fam} /{p['novelty']}|{p['persona']}: {p['rule']} Expected all unary facts and transport; ordered1054,F/F2,1085then frozenEye/nullcensus.|NOTHING for finite menu:16candidates,{d.get('RETAINED',0)}screen survivors; allEye/nullsurvivors0. No gate, selector or readable text. [Freeze](../results/marathon89_1103_20261106/MARATHON_FREEZE1103.json).|\n"
 daily+=f'''|2026-11-06 /Tier1 /1103-VERIFY|Separate literal formulas, exact site/Hall certificates, public-prose/design seeds and strict null replay should reproduce all legalities.|PASS: {recount.get('table_replays',0)}tables,{recount.get('occurrence_calls',0)}Eye/nullmember calls,{recount.get('occurrence_facts',0)}corefacts,{recount.get('single_deletion_witnesses',0)}removalwitnesses;7strictnullseeds. No new class-level exclusion or owner credit.|

NEXT: {NEXT}
<!-- END_STEP1103 -->

'''
 ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text();assert '<!-- BEGIN_STEP1103 -->' not in text;ledger.write_text(daily+text)
 data=read(ROOT/'data/research-map.json');summary=f'Step1103: exact C0/C1design encoders pass36reducedcases/431settledmembers/12full-sizecontrols/8faults; all9unknown-designpricecallsUNKNOWN, noEyeclassinversion. EightMarathon89families/128settings/fournew;{retained}screen survivors, Eye0open and all4strictnulls0open. Direct independent certificates and7strictnullseedreplays pass. No freshgate/naming/selector/readabletext; C0/C1remainunresolved.'
 for node in data['nodes']:
  if node['id'] in ['common-clock-universal-norepeat','small-key-recovery-gate-controls']:
   node['observed']=summary+' '+node['observed'];node['evidence'].append(dict(label='Step1103exact inversion limits and finite census',path='notes/MARATHON89_20261106.md'))
   if node['id']=='common-clock-universal-norepeat':node['limits']+=' Step1103finite catalogue deaths do not exclude its unresolved C0/C1supersets; their price calls are UNKNOWN and they were not tested on the eyes.'
 data['history'].insert(0,dict(date='2026-11-06',summary=summary));data['updated']='2026-11-06';write(ROOT/'data/research-map.json',data)
 (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**Step 1103: No readable Eye text appeared.**

Exact public-clock design inversion passed its controls, but all nine unknown-design price calls were unresolved. Neither large class was run on the eyes. Eight finite proposals left {retained} settings after synthetic screens; every setting was unary-illegal on the Eye Messages and four strict scrambled controls. No recovery gate or Eye text sweep ran.

[Report](notes/MARATHON89_20261106.md) · [Finite census](results/marathon89_1103_20261106/MARATHON_EYE1103.json) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

NEXT: {NEXT}
''')
 mapcheck();clock('stage5_checks_complete',pins=len(pincheck),generated_files=len(manifest))
 write(R/'FINAL_VALIDATION1103.json',dict(status='PASS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),pins_preserved=len(pincheck),generated_manifest=pin(R/'GENERATED_MANIFEST1103.json'),independent=pin(R/'RECOUNT1103.json'),owner_gate_unchanged=True,AGENTS_unchanged=True,workers=1,threads=1,helpers='All research calls completed; no persistent helper.',map_tests=11,stage_commits=subprocess.check_output(['git','log','--format=%h %s','--grep=Step1103'],text=True).splitlines()))
 checkpoint('stage5 verified certificates manifests ledger map and closeout',extra=['notes/MARATHON89_20261106.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html',*[x['path'] for x in folds]])

if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='skip_gate':skip_gate()
 else:main()
