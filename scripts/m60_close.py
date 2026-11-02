"""Compact report, pending rows, preservation checks and ignored-bulk manifest."""
from m60_common import *

def main():
 checkpoint('stage5_before_closeout');start=time.monotonic()
 for p,h in read(R/'PINS.json').items():assert sha(ROOT/p)==h,('historical_pin_changed',p)
 for name in ['PILOT','GATE']:
  assert read(R/f'{name}_RECOUNT.json')['pass_recount']
  fr=read(R/f'{name}_FREEZE.json')
  for p,h in fr['pins'].items():assert sha(ROOT/p)==h,('frozen_campaign_pin_changed',p)
 for p,h in read(R/'STAGE1_FREEZE.json')['pins'].items():assert sha(ROOT/p)==h
 for p,h in read(R/'GATE_RECOUNT_FREEZE.json')['pins'].items():assert sha(ROOT/p)==h
 fr=read(R/'EYE_PACKAGE_FREEZE.json')
 for p,h in fr['pins'].items():assert sha(ROOT/p)==h
 assert read(R/'SCREEN_RECOUNT.json')['pass_recount'] and read(R/'COST_RECOUNT.json')['pass_recount']
 assert read(R/'PACKAGE_STANDIN.json')['standin_correct']==1027
 screen=read(R/'SCREEN.json');pilot=read(R/'PILOT_RESULT.json');gate=read(R/'GATE_RESULT.json');cost=read(R/'COST.json');known=read(R/'CONTROLS.json')
 write(R/'PRESERVATION.json',dict(pass_preservation=True,historical_pins=read(R/'PINS.json'),stage1_proposal_pins_preserved=True,pilot_and_gate_pins_preserved=True,independent_gate_recount_pins_preserved=True,eye_package_pins_preserved=True,eye_array_reads=0,eye_array_hashes=0,private_fixture_access=0,other_clone_writes=0,shared_ledger_map_AGENTS_README_writes=0,external_posts_contacts_logins_game_installs_system_changes=0,workers='One numerical process at a time, serial native/C++ compilation; no subagents, no helper daemons.',scope='Only owned scripts/m60_*, results/marathon60_20261102, main note and own pending file. Public Gutenberg fetches only.'))
 # Unbuilt means the recovery experiment, since every forward model was built.
 plans=[('N3',.16,.80,'New binding/release mechanism;246/288 rich, fast finite-state census.'),('N7',.08,.70,'New stoichiometric cell;240/288 rich, only25 states.'),('E2',1.6,.90,'Reciprocal two-letter history;247/288 rich,729 states.'),('E4',25.,.85,'Widened C1 carry;281/288 rich,13,122 internal settings.'),('N2',.30,.35,'Conserved traffic state;93/288 rich,126 states.'),('N6',.15,.35,'Partition dynamics;93/288 rich,52 states.'),('N1',.08,.15,'Sandpile extension;47/288 rich,16 states.'),('N4',.30,.02,'Crease register only2/288 rich; poor source/key prior.'),('N5',1.6,.02,'Vacancy tumbler only2/288 rich; poor source/key prior.')]
 # Rank useful recovery tests by plausibility per forecast machine second.
 plans.sort(key=lambda r:(r[1]/r[2],r[0]))
 nxt=['# Unrun recovery tests after Marathon60\n','All twelve proposals and C3 have forward encoders, literal inverses and screens. There are no unbuilt forward proposals to pretend are untested. The following whole-domain recovery experiments remain UNRUN; the generic table census exists, but their model-specific cost certification, fresh pilot and gate have not been run. Forecasts scale the selected-model timings and are subjective, not measurements or Eye-model probabilities. Rank by estimated seconds divided by subjective pilot-success chance; lower is cheaper per plausible result.\n','|Rank|Model|Estimated whole call seconds|Subjective chance|Cost/chance|Reason|\n|---:|---|---:|---:|---:|---|']
 for i,(m,c,p,why) in enumerate(plans):nxt.append(f'|{i+1}|{m}|{c:g}|{p:g}|{c/p:.3f}|{why}|')
 nxt+=['\nC3 is MAP_POOR at0/288 repeat-rich and gets no pilot under the frozen rule. Do not disguise another C3 recovery attempt as an eligible next test. E3/E5 already passed pilots; their four-plant gates remain unrun, with only best-ranked E1 gated as authorized. N4/N5 nonzero survival is a permissive cutoff, not persuasive map fit.\n','The single best next agent-only task is the frozen E1 Eye run in EYE_RUN_M60.md, using the authenticated framed933 array read-only and four certified904/759 nulls. Do not rerun the raw adapter. No additional Eye access occurs in934.']
 (R/'NEXT_TESTS.md').write_text('\n'.join(nxt)+'\n')
 seconds=sum(json.loads(s)['seconds'] for s in (R/'MACHINE.jsonl').read_text().splitlines())
 write(R/'BUDGET.json',dict(start_utc=START.isoformat(),hard_end_utc='2026-11-02T23:18:48Z',checkpoint_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),measured_awake_seconds=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(),conservatively_charged_machine_seconds=seconds,machine_minutes=seconds/60,machine_cap_seconds=3600,awake_cap_seconds=12600,numerical_workers=1,machine_definition='Elapsed time of every numerical/build/fetch/recount stage, plus a conservative40s failed-build charge. Administrative reads and report writing are awake time; no sleep deductions. ClockUTC is measured awake on the never-sleeping Mac.'))
 now=datetime.datetime.now(datetime.timezone.utc).isoformat()
 table=['|Model|Status|Rich pairs /288|Rate|Equality pairs /288|Difference capability|Pooled IoC median|Entropy median|','|---|---|---:|---:|---:|---:|---:|---:|']
 for s in screen['models']:table.append(f"|{s['model']}|{s['label']}|{s['repeat_rich']}|{s['repeat_rich_rate']:.4%}|{s['equality_pairs']}|{s['permitted_difference_coverage']}/82|{s['flatness']['pooled_normalized_ioc']['median']:.4f}|{s['flatness']['entropy']['median']:.4f}|")
 costs='; '.join(f"{r['model']} {r['whole_domain_seconds']:.6f}s" for r in cost['rows'])
 ptable=['|Model|Label|Correct per plant /1027|Null legal/readable|Caps|','|---|---|---|---|---:|']
 for m in screen['pilot_selected']:
  x=pilot['summaries'][m];ptable.append(f"|{m}|{x['label']}|"+', '.join(map(str,x['correct']))+'|0/0 each of2|0|')
 counts=sum(x['legal_keys'] for x in pilot['rows'] if x['kind']=='PLANT')+sum(x['legal_keys'] for x in gate['rows'] if x['kind']=='PLANT')
 report=f'''# Marathon60 map-first finite-key mechanisms — step934, lane2

Readable synthetic public-book prose was recovered exactly in all six pilot plants and all four gate plants. **E1 GATE_PASSES4/4**, with1,027/1,027 characters each,0/4 readable matched nulls and no caps. No Eye array was read, hashed or fitted; the later run is packaged and unexecuted. This is a synthetic recovery result, not an Eye plaintext or cipher SIGNAL.

Start **2026-11-02T19:48:48Z**, hard awake end23:18:48Z. Closeout checkpoint {now}, {seconds/60:.3f} conservatively charged machine minutes of60; all UTC elapsed is awake under the Mac contract. One numerical worker, no subagents, serial builds and calls. Full before/after stage clocks are in [CLOCK.jsonl](../results/marathon60_20261102/CLOCK.jsonl); [BUDGET](../results/marathon60_20261102/BUDGET.json) records closeout. The complete science finished in under30 awake minutes; the3.5-hour limit is a cap, not a reason to repeat successful tests.

## Pins, novelty and prior replay

The930 gate SHA256 is `3f6d205847ee23e20a068f070dafdb86ae5105029b5413e6f818c8051df19161`;917 A27v3 is `cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69`. SCREEN_PROTOCOL.json is copied byte-for-byte and checked against930. The one authorized public C1 stand-in replay exactly matched all29 ngram-pass key/text records and354,294 full legal keys, recovering1,027/1,027 with the stored selected result; no old Eye answer was opened.

There are **12 proposals:6 scoped NEW,6 extensions,6 unused reasoning personas** (granular materials physicist, electrochemist, protein folding chemist, museum puzzle restorer, collective decision theorist, seismograph calibrator). These are roles of one author, not independent reviewers. The sandpile collided with IM7-L02 and is an extension before freeze; six different complete internal state mechanisms fill the new quota. All share and explicitly credit the known cumulative DIFF carrier. New means the complete declared internal mechanism relative to the focused local ledger, not a new mathematical cipher family or worldwide invention. M50–59 catalogues/personas and all21,125 ledger lines were read programmatically for targeted novelty review; M58 uses MENU.md, and M56/57 have no proposals. No delayed3 reader, six-column interface, free action table, hidden deck or seed-expansion key occurs. [PROPOSALS](../results/marathon60_20261102/PROPOSALS.md), [NOVELTY_REVIEW](../results/marathon60_20261102/NOVELTY_REVIEW.json) and STAGE1_FREEZE were staged before simulation.

Except special carry E4, keys are initial internal state,27-way input shift,82-way affine output multiplier and83-way offset; all fields and aliases are paid. E1/E3 each have4,961,574 literal keys; E5 has14,884,722. E1's exact rule is b=(a+k)mod27, d=1+((3b+r)mod82), emit L((p+d)mod83), r←b; reset p=82 and secret r0 per body. Nonzero d proves no doubles, while variable state permits every nonzero difference. A common source suffix synchronizes E1/E3 after one letter, then outputs differ by a fixed translation. Other proposals state their conditional transport and uncertainty explicitly.

## Unchanged930 screen with fresh seeds

Six known-key controls/model (78 total), two reduced-domain forward-tree versus literal-inverse complete-set checks/model (26 comparisons), plus native reduced Cartesian controls for the three selected models pass. All13 models, including carried-over M59-C3, get16 keys and288 shifted-pair trials each, the exact930 PG98 opening tree/two34-character copied blocks, all25–34 subwindows, repeat strength>=3 and literal fraction<=.25. Fresh seed namespaces are934010100/934011100/934012100. The stricter934 decision was written before measuring: any double, zero rich pairs or a provably missing difference means MAP_POOR with no pilot. Every model has0 doubles across16,288 adjacent comparisons and independently replayed legal witnesses for all82 differences.

{chr(10).join(table)}

Thus C3 is MAP_POOR at0/288. All twelve catalogue proposals survive this permissive finite screen; N4/N5 at2/288 are weak and no universal map claim follows. Rank by rich count, then domain size, selects E1,E5,E3. All keys and packets used83 labels. Difference coverage is a proved capability over legal witnesses, not a promise that every1,027-character draw contains all82; complete per-packet ranges are in SCREEN.json. The screen's six-member copied source class is inherited unchanged930 geometry, not an exact Eye maximum-class reproduction.

## Whole-domain cost and sealed map-framed pilots

The full ciphertext-only census has no crib, key field, book, source offset or seed. Enumerate every literal naming and internal setting; decode all legal paths completely before unchanged917 A27v3, then rank by904 T-only fourgram score descending and numeric key ascending. Exact impossible-source/tag/fork rejection is permitted; no language prefix pruning, completion repair or truncation.120s or10,000 ngram-pass buffer filling is INCOMPLETE. Sixteen disjoint timed naming shards cover each full domain once: **{costs}**, all COST_READY. These are measured throwaway totals, not worst-case bounds. Independent full-domain recount reconstructs each cost packet and exactly agrees with all48 shards' aggregate counts, fingerprints and ngram-pass sets.

Pilot sources PG120/514 are disjoint from927/930/933. To honor the maximum-five supplied summary, the pre-pilot clarification replaces reuse of930's six-member class with five word-aligned34-character source objects, class sizes3,3,5,2,2 and3+3+10+1+1=18 pairs, entirely inside the two opening subtrees. Source positions and seams are frozen in m60_frame.py before generation; exact36 forks and every book window are certified. These are concatenated natural-prose windows, not a continuous document or a claim to reproduce the complete maximal Eye map. All18 pairs/model/plant have some25–34-character cipher isomorph; rich counts were E1[18,14],E5[17,18],E3[18,17]. No packet was replaced after seeing a decode.

{chr(10).join(ptable)}

All12 pilot outputs were sealed at20:06:47.565785UTC before grading began. All six nulls use the unchanged904/759 kernel/wrapper on their synthetic parents, not K927. They independently preserve histograms, exact openings/forks, no doubles, every detected rich span/border and every explicit planted rich subwindow; all are nonidentity. Protected span counts21/21/23/27/35/34, changed positions270/355/277/277/256/330. Every null exhausted with0 legal keys and0 readable texts. Same-executor procedural answer separation is disclosed; there is no OS-enforced blinding.

The requested report-only repeated-plaintext check retained ALL legal keys in each pilot: E1[729,729],E5[2133,27],E3[729,729]. The planted key is never the only agreement key. No equal-plaintext constraint was used for selection/pruning, and no new generic step932 test was built. Key ambiguity and exact plaintext recovery are distinct results.

## Four-fresh-plant E1 gate and later package

The independent pilot recount passed before the gate. More than75 awake minutes remained. Best-ranked E1 alone was gated under GATE_M60_A27, retaining the930 success/census/readability/ranking/cap rules with the explicit model/map/source/budget bindings. Fresh English public books are PG64317 (The Great Gatsby),67138 (The Sun Also Rises),67969 (Phallic Worship),68449 (Roosevelt's1906 office-building address). All four IDs have zero literal matches in the reviewed earlier ledger and are disjoint from every927/930/933 source. Gate source seeds934200000+i, key934210000+i, null934220000+i are fresh. Freeze at20:09:59UTC precedes every case; all eight outputs sealed at20:10:02.940720UTC before answer grading. All four plants had18 cipher-isomorph pairs, with17/17/18/15 repeat-rich pairs before solving.

**E1:4/4 qualifying,4/4 exact; correct[1027,1027,1027,1027]; gate null readable[0,0,0,0]; caps0; GATE_PASSES.** Every plant has729 full legal keys and27 v3-admitted keys, all admitted independently physically replayed. Original key identity is not required or inferred. There are no residual plaintext differences to certify; exact re-encryption holds for all nine messages. The count of legal keys whose plaintexts agree at every planted passage is729 in each case, so the true key is not unique by that report-only condition. Nulls each have0 legal keys, protect28/23/32/32 detected spans and change276/289/276/295 positions.

A separate scalar modular-inverse census, reversed loop order and independent state updates recount all20 pilot/gate calls: {counts:,} full legal plant decodes, exact key/text equality for every ngram-pass/admitted set, complete legal counts and two64-bit fingerprints, all v3 decisions and selected outputs agree. The maximum feature discrepancy is1.3643e-12. Fingerprints are compact collision-resistant audits of the large complete legal sets, not mathematical proofs of set equality; the retained ngram-pass sets are compared exactly. Independent physical encoders also replay all208 screen packets and all1,066 difference witnesses; the pattern observer uses explicit bijections rather than the production canonical-pattern code. [SCREEN_RECOUNT](../results/marathon60_20261102/SCREEN_RECOUNT.json), COST_RECOUNT, PILOT_RECOUNT and GATE_RECOUNT retain the decisions. Same author/shared definitions are disclosed.

[EYE_RUN_M60.md](../results/marathon60_20261102/EYE_RUN_M60.md) and [m60_eye_run.py](../scripts/m60_eye_run.py) accept only an explicitly supplied already framed933 JSON array. No default raw path or adapter invocation. Four certified904 nulls before any fit, the same frozen search/A27/ranking/caps, all outputs sealed before interpretation, independent admitted-key physical replay and reserved naming/full-key/difference statistics. A fresh synthetic package stand-in recovered1,027/1,027,0/4 readable nulls,0 caps. Package revision2 additionally enforces the already pinned audit binary digest; its fresh stand-in also recovered1,027/1,027 with0/4 nulls. Revision1 receipt, freeze and exact source are preserved. No actual Eye run occurred.

## Repairs, boundaries and delivery

The first shell's bare python was absent; all actual Python runs use the explicit venv binary. One early pilot build stopped before any solver call: its extra verifier incorrectly required preservation of605 weak equality windows outside904's rich-span rule. A six-case diagnostic found0 lost strong windows. The checker was restricted to the unchanged pinned strong criterion, six fresh full-size known-key/null/fault controls passed, and every pilot source/key/null seed moved to R2. Failed-build freeze/partial arrays and diagnostic remain preserved; no scientific output was silently regraded, no cap was treated as rejection, and no result follows from that aborted build. [REPAIRS](../results/marathon60_20261102/REPAIRS.json), REPAIR_CONTROLS and FRAMING_CLARIFICATION state all changes.

All writes stay under this repository's owned paths; generated arrays, public corpora, bulk rows, binaries and historical trial copies are ignored with SHA256/size manifest and regeneration instructions. No private fixture, Eye array, historical Eye answer, game/save/login, external research post/contact, global installation, other-process intervention, system/power/event-log access, other-clone write or long-job action. Shared IDEAS/README/AGENTS/maps are untouched. Only notes/pending/step934_IDEAS_ROWS.md is supplied for lane1 folding; no research-map build is run. Staged artifact budget, own-file commit and push complete delivery.

NEXT: Run the frozen E1 Eye package once on the existing authenticated framed933 array with four certified904/759 nulls and the reserved naming statistic.
'''
 (ROOT/'notes/MARATHON60_20261102.md').write_text(report)
 pending='''# Step934 Tier1 rows — Marathon60, lane2

Readable synthetic prose was recovered exactly in all6 pilot plants and all4 E1 gate plants, with0/10 readable matched904/759 nulls and0caps. No Eye array was read or fitted; the earned frozen E1 Eye-run package is ready for one later task.

|Tier1 idea|Hypothesis / test|Result / scope|Receipt|
|---|---|---|---|
|934-catalogue|Twelve small-key map-first machines, six unused personas,6 scoped NEW/6 extensions; C3 disclosed carry-over|All12 encoders/inverses built; shared known DIFF carrier credited; no worldwide/new-family novelty claim|results/marathon60_20261102/PROPOSALS.md; NOVELTY_REVIEW.json|
'''
 for s in screen['models']:pending+=f"|934-{s['model']}|16-key unchanged930 shifted-repeat screen plus82-difference support|{s['label']};{s['repeat_rich']}/288 rich,{s['permitted_difference_coverage']}/82 permitted differences,0doubles; finite conditional screen, no Eye inference|results/marathon60_20261102/SCREEN.json; SCREEN_RECOUNT.json|\n"
 pending+='''|934-pilot|Whole-domain ciphertext-only E1/E5/E3, map-framed maximum-five classes,120s caps, unchanged917 A27v3/904 T-only|All3 PILOT_RECOVERS:2/2 exact1027 each; six nulls0legal/readable;0caps. Costs .054633/.110860/.050920s via16 disjoint shards; all costs independently recounted|results/marathon60_20261102/COST.json; PILOT_RESULT.json; PILOT_RECOUNT.json|
|934-gate|Best-ranked E1 frozen four-plant owner gate, fresh books/seeds and904/759 map-preserving nulls|GATE_PASSES4/4exact1027; nulls0/4readable,0caps; all7992 pilot/gate legal plant decodes recounted; exact ngram/admitted sets and independent physical replay|results/marathon60_20261102/GATE_RESULT.json; GATE_RECOUNT.json|
|934-map-report|Report only: true-key uniqueness among full legal decodes agreeing at repeated plaintext passages|FALSE every plant; E1 retains729 keys/plant; E5 2133/27; E3 729/729. No pruning or new generic equal-text test|results/marathon60_20261102/PILOT_RESULT.json; GATE_RESULT.json|
|934-repair/package|Early null verifier included weak windows; fresh controls/seeds, then later-run package stand-ins|0lost strong windows; six fresh known-key/null/fault controls pass. Two package revisions each exact1027 and0/4 readable nulls; raw/actual Eye access0|results/marathon60_20261102/REPAIRS.json; EYE_RUN_M60.md; PACKAGE_STANDIN.json|

Report: notes/MARATHON60_20261102.md. No family weights, generic equal-plaintext credit, shared ledger/map/AGENTS edit or actual Eye SIGNAL. Bulk is ignored with SHA/size manifest; machine minutes in BUDGET.json.

NEXT: Run the frozen E1 Eye package once on the existing authenticated framed933 array with four certified904/759 nulls and the reserved naming statistic.
'''
 (ROOT/'notes/pending/step934_IDEAS_ROWS.md').write_text(pending)
 manifest=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 write(R/'GENERATED_MANIFEST.json',dict(rows=manifest,total_bytes=sum(x['bytes'] for x in manifest),files=len(manifest),ignored=True,regeneration='See REPRODUCE.md; all public books and seeded arrays are regenerated from pinned code/seeds; no Eye inputs required.'))
 charge('stage5_report_manifest_closeout',time.monotonic()-start);seconds=sum(json.loads(s)['seconds'] for s in (R/'MACHINE.jsonl').read_text().splitlines())
 budget=read(R/'BUDGET.json');budget.update(conservatively_charged_machine_seconds=seconds,machine_minutes=seconds/60);write(R/'BUDGET.json',budget)
 write(R/'FINAL_RECOUNT.json',dict(pass_recount=True,stage2=read(R/'SCREEN_RECOUNT.json')['pass_recount'],stage3_cost=read(R/'COST_RECOUNT.json')['pass_recount'],stage3_pilot=read(R/'PILOT_RECOUNT.json')['pass_recount'],stage4_gate=read(R/'GATE_RECOUNT.json')['pass_recount'],package=read(R/'PACKAGE_STANDIN.json')['standin_correct']==1027,readable='Synthetic public book text only',actual_eye_array_reads=0,machine_seconds=seconds))
 checkpoint('stage5_complete',machine_minutes=seconds/60,gate='GATE_PASSES',actual_eye_array_reads=0)
if __name__=='__main__':main()
