"""Render only sealed rows; no raw Eye access, stochastic work or source draws."""
import os
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import datetime as dt, hashlib, json, pathlib, shutil, sys
sys.dont_write_bytecode=True
from run650 import D,G,ROOT,START,clock,pin,save,rows,Own
from stats650 import TARGET,P,ARMS,ORDER,render,summarize
NEXT='Derive and test a content-clocked batch rule whose phase is forgotten after a bounded common passage, while retaining aggregate-collision mask reachability.'
def read(n):return json.loads((D/n).read_text())
def canon(q):return json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)
def tables():
    menu=read('MENU.json');m=read('MECHANICAL_CONTROLS.json');e=read('EYE_RESIDUES.json');ref=read('PHASE_REFERENCE.json');gate=read('PHASE_GATE.json')
    out={}
    out['MECHANICAL_TABLE.md']='|Arm|Toy words|Characters|Same-phase paths / violations|Cross-phase paths / violations|Doubles|\n|---|---:|---:|---|---|---:|\n'+''.join(f"|{a}|{m['arms'][a]['codec_words']}|{m['arms'][a]['codec_characters']}|{m['arms'][a]['same_phase_cases']} / {m['arms'][a]['same_phase_violations']}|{m['arms'][a]['cross_phase_cases']} / {m['arms'][a]['cross_phase_violations']}|{m['arms'][a]['doubles']}|\n" for a in ARMS)
    out['MASK_EXACT_TABLE.md']='|Arm|N|Exact mask cases /4096|Exact probability on the stated binary analogue|\n|---|---:|---:|---:|\n'+''.join(f"|{a}|{v['N']}|{v['exact_mask_numerator']} / {v['exact_mask_denominator']}|{v['exact_mask_numerator']/v['exact_mask_denominator']:.9f}|\n" for a in ARMS for v in m['arms'][a]['conditional_mask'])
    out['EYE_RESIDUE_TABLE.md']='|Pair|Left start|Right start|Length|Difference|Difference mod4|\n|---|---:|---:|---:|---:|---:|\n'+''.join(f"|{r['i']}/{r['j']}|{r['start']}|{r['other_start']}|{r['length']}|{r['difference']}|{r['residue']}|\n" for r in e['passage_rows'])
    out['MENU_TABLE.md']='|ID / persona|Exact rule|New? / nearest prior|Mechanical / static naming / deduced bits|\n|---|---|---|---|\n'+''.join(f"|{r['id']} / {r['persona']}|{r['rule']}|{r['new_scoped']} / {r['nearest_prior']}|{r['mechanical_bits']:.6f} / {r['static_label_naming_bits']:.6f} / {r['deduced_bits']}|\n" for r in menu['rows'])
    out['PHASE_REFERENCE_TABLE.md']='|K0 trial|Language|Passages|Residue0 /1 /2 /3|Maximum share|\n|---|---|---:|---|---:|\n'+''.join(f"|{r['trial']}|{r['language']}|{r['passages']}|{' / '.join(map(str,r['counts']))}|{r['concentration']:.9f}|\n" for r in ref['rows'])
    unavailable='NOT_RUN: the frozen phase gate drops every arm before pilot. No empirical best arm or population card is selected.\n\n|Cell|Pilot n|Main n|Floors / joints / corners / S2 / E8 / occupancy / H / flatness / mask / concentration / A/B/F / R/J/M|\n|---|---:|---:|---|\n'
    unavailable+=''.join(f'|{a}|0|0|Unavailable under NO_COVARIANT_ARM; not zero event estimates|\n' for a in ORDER)
    out['PILOT_TABLE.md']=unavailable;out['MAIN_TABLE.md']=unavailable
    out['TABLE_FACTS.json']=dict(menu_size=menu['size'],new_count=menu['new'],stage2_arms=ARMS,main_kept=[],mechanical={a:{k:m['arms'][a][k] for k in ('codec_words','codec_characters','doubles','same_phase_cases','same_phase_violations','cross_phase_cases','cross_phase_violations')} for a in ARMS},eye_counts=e['counts'],eye_concentration=e['concentration'],K0_interval=ref['central95'],phase_status=gate['status'],pilot_n=0,main_n=0)
    return out
def additional_theorems():
    # The general frozen aggregate-equal fork theorem applies to every menu law.
    # Explicit witnesses below clarify catalogue-only rows after the eligibility stop.
    special={'D_BATCH_NET':[0,0,1,1],'D_BATCH_AREA':[0,0,1,1],'R_BATCH_CURVATURE':[0,1,1,0]}
    rows=[]
    for r in read('MENU.json')['rows']:
        a=special.get(r['id'],[0,1,0,1]);b=[1-v for v in a]
        rows.append(dict(id=r['id'],left_batch=a,right_batch=b,conditional_exact_mask_probability=1,fork_probability_under_named_source='1/256 under the binary analogue: independent uniform left4 words at the two fork blocks, right blocks their complements; common segments as in THEORY. Both specified left words occur with probability(1/16)^2.',TB3_fork_probability=None,empirical_execution=r['id'] in ARMS))
    save('MENU_FORK_CLARIFICATION.json',dict(chronology='Delivery clarification of the pre-group aggregate-equal conditional theorem, after the frozen Eye stop. It did not change rules, parameters, priority, controls, eligibility or any result; unselected12 remain unexecuted.',rows=rows))
def native_masks():
    packets=rows(G/'physical/packets.jsonl');out=[]
    for a in ARMS:
        p=next(q for q in packets if q['id']==a);u=[0,1,0,1];v=[1,0,1,0]
        common=[t%2 for t in range(24)];tail=[t%2 for t in range(13)]
        left=common+u+[0,0,1,1]+u+tail;right=common+v+[0,0,1,1]+v+tail
        x=Own.codec(p['key'],left);y=Own.codec(p['key'],right)
        mask=''.join('1' if x==y else '0' for x,y in zip(x,y));assert mask==TARGET
        assert Own.codec(p['key'],x,True)==left and Own.codec(p['key'],y,True)==right
        assert all(x!=y for s in (x,y) for x,y in zip(s,s[1:]))
        out.append(dict(arm=a,N=83,characters=98,mask49=mask,conditional_probability=1,method='Independent Python inverse-location encoder on supplied, unmodified physical-control key; no key chosen to fit the fork.'))
    save('NATIVE_MASK_WITNESSES.json',dict(status='PASS',rows=out,natural_source_rate=None,source_fork_probability_under_binary_analogue=1/256,pinned_TB3_source_fork_probability=None))
def main():
    clock('delivery_before',True);assert read('VALIDATION.json')['status']=='PASS';assert read('VERDICT.json')['verdict']=='NO_COVARIANT_ARM'
    native_masks();additional_theorems();t=tables()
    for name,value in t.items():
        if isinstance(value,str):(D/name).write_text(value)
        else:save(name,value)
    # Build every result table again into a previously empty directory.
    empty=G/'empty_table_rebuild';empty.mkdir(exist_ok=False);u=tables()
    for name,value in u.items():
        p=empty/name
        p.write_text(value if isinstance(value,str) else json.dumps(value,sort_keys=True,indent=2)+'\n')
        assert p.read_bytes()==(D/name).read_bytes()
    assert canon(t)==canon(u)
    save('EMPTY_REBUILD.json',dict(status='PASS',tables=list(t),canonical_json_equal=True,byte_equal=True,raw_eye_rereads=0))
    e=read('EYE_RESIDUES.json');ref=read('PHASE_REFERENCE.json');m=read('MECHANICAL_CONTROLS.json');v=read('VALIDATION.json');ctrl=read('CONTROLS.json')
    totals={k:sum(m['arms'][a][k] for a in ARMS) for k in ('codec_words','codec_characters','same_phase_cases','same_phase_violations','cross_phase_cases','cross_phase_violations','doubles')}
    source='The pinned632 closure and all nine public books authenticated. Missing task-local public copies were read at exact allowlisted paths in this clone or the owner main clone and copied locally; no package, network fetch or historical physical fixture was needed.'
    text=f'''# Marathon33: mask and two-pair concentration — step650, lane3

**NO_COVARIANT_ARM. No readable unknown text appeared or was sought.** The16-mechanism menu contains8 scoped new laws from4 unused personas. Four arms reached controls: **{', '.join(ARMS)}**; three are non-deck machines. All have exact same-phase covariance and constructive exact-mask reachability, but none retained the required phase argument. The single frozen Eye count is **residues0/1/2/3 =3/6/5/4** over18 canonical passages. Its maximum share **1/3** lies inside the64-group K0 central95% range **[{ref['central95'][0]:.9f}, {ref['central95'][1]:.9f}]**; the add-one upper-tail reference is31/65=.476923. Residue0 is not modal. The frozen rule therefore drops all four arms before pilot. **Pilot n=0; main n=0; weights unchanged.** This is a model-eligibility finding, not a failure to implement a stage or an absence-of-masks estimate.

## Clock, scope and inputs

Start UTC **{START.isoformat()}**, four-hour measured-awake cap14,400s, delivery reserve1,200s. The owner-described nonsleeping Mac is charged conservatively by UTC elapsed. Stage1 first freeze is10:24:30UTC, final control-code freeze10:25:20UTC after the allowed repair, and Stage2 finishes10:26:10UTC, about765.6s from start. All stage clocks/checkpoints are retained. The gate stop leaves no reason to spend the unused research budget. One active numerical worker, one numerical thread, absolute `/Users/vycdev/eyeloop/venv/bin/python`, Node single-thread flags and inherited nice10. An attempted additional nice10 was rejected by the sandbox; inherited priority already satisfied the requirement. No helper remains after delivery.

{source} [INPUTS](../results/marathon33_20261030/INPUTS.json) records byte/size/SHA pins. Reference code is copied and adapted only for owned paths and650000000 namespace; experimental mechanisms are new files. R_6_3 is a reference only. Source TB3/A+BE3, books, five floors, protected-block null and K0 are unchanged. No632 grid search, source-law change, LF repair,589 register census or excluded arm is rerun as an experimental candidate.

No results of613,635,639–644 or steps above638 were opened for research. There was no private-fixture read/hash/search, broad scratch search, historical-answer access, game/save/login, installation/download, contact/external research post, other-process action, power/event-log access or settings change. All task writes are in the three owned destinations. Python initially created local bytecode caches under the owned result path; delivery relocates them under ignored generated/cache and disables subsequent bytecode writes. The only actual Eye operation was one raw read, with0 raw hashes, labels/arrays/arrows saved, keys fitted or plaintexts inferred. Only18 passage positions/counts/residues were retained. The98%-plus-proven-equivalence recovery gate is unchanged and untested.

## Theory and novelty

[THEORY](../results/marathon33_20261030/THEORY.md), [MENU](../results/marathon33_20261030/MENU.json), [menu table](../results/marathon33_20261030/MENU_TABLE.md) and [PROTOCOL](../results/marathon33_20261030/PROTOCOL.json) give exact rules, parameters, priorities, key accounting, covariance conditions and verdict order before any group. The four personas are double-entry bookkeeper, music engraver, synchromesh gearbox fitter and tide-predicting machine operator. They are perspectives of one executor; no agents were spawned.

The broad batch mechanism predates this run: IM13-PD explicitly proposed complete ordered-batch release every fifth tick; IM23-DB8 and IM18-DT are further priors. The four-tick aggregate laws are a new scoped combination; 548 commits every tick and is different. The textual audit found no prior connection of24/28/32/36 to this exact Eye mask; it does not prove the connection was never examined. This remains post hoc. Likewise, openings2/5/9 refute the strong premise that every unequal block changes every output coordinate; ordinary block diffusion need not satisfy that premise.

Each emission uses one of two disjoint parity banks, alternating every tick. Only persistent state writes are batched. This proves zero doubles, including a commit boundary, and every current-letter bank is injective, proving decode. Non-deck state is a scalar additive translation or Z2 involution; its83-label table is static. D_BATCH_SUM alone stores a changing deck, with public bank-preserving aggregate actions. Formal static label naming is log2(83!)=413.899301bits, public state/action bits0, deduced bits0; the actual seed prior has at most32 effective naming bits. For equal commit phase, old partial batches clear within4 common letters and a fixed deck relabelling or scalar-group difference persists. Different phases do not flush into alignment; the guarantee is conditional.

## Controls and the phase finding

{t['MECHANICAL_TABLE.md']}

Totals: **{totals['codec_words']:,} exhaustive declared toy words /{totals['codec_characters']:,} characters**, zero doubles, encoder mismatches or decode mismatches. The two separately written JavaScript encoders use pull decks versus inverse face locations. All binary words of lengths0..9, every declared phase and scalar state are checked at N7,N8,N9; deck covariance additionally covers every two-letter binary prefix pair. These are exhaustive declared words/states for fixed public tapes, not every possible key. Same-phase covariance has **{totals['same_phase_cases']:,} cases /0 violations**; cross-phase has **{totals['cross_phase_violations']:,}/{totals['cross_phase_cases']:,} violations**. Native N83 periodic-word witnesses remain contradictory after256 common letters. A finite witness refutes the declared settling bound and is not a theorem excluding every later settling bound or every batch architecture.

Two fresh full1027-character groups per arm/reference, one EN/one FI, produce14 originals and14 own protected-block nulls. Both canonical detectors agree on every packet; independent Python physical re-encryption/decode checks all14 originals. All null histogram, opening/fork, protected-block and no-double constraints pass. Nulls are randomized controls, not claimed legal encryptions under their parent key; no invalid parent-key decode is attempted on nulls. The2,048-proposal protected null has no certified mixing claim.

Hand-worked mask fixture:17 lag1–32 returns, longest run13 and exact49-position mask; a one-bit injected mask fault is caught. Concentration fixture:18+11+37=66 returns, fixed and selected top-two shares29/66; a numerator fault is caught. A commit-every-tick encoder mutation is caught. **48 serialized finalizer cases** cover every actual arm and ordered verdict, including the zero tie as NONE and a merely higher nonsignificant corner as NONE. Frozen row order survives JSON key-order changes and renderer round trips.

One logic repair was used: the initial FLOOR_TRADEOFF arithmetic fixture allowed80 corners but8 joints. The corrected fixture has80 corners/128 joints against K0's256 joints and the finalizer asserts every corner is joint. All controls were rerun from empty owned storage before reference or Eye access; old artifacts are preserved under generated/pre_repair. No scientific arm, source, threshold, seed or observed result changed. A pre-freeze relative-path setup correction is separately recorded. No second logic fault or formatting repair occurred. See [REPAIR](../results/marathon33_20261030/REPAIR.json) and [CONTROLS](../results/marathon33_20261030/CONTROLS.json).

The64 fresh K0 reference groups are32EN/32FI, balanced across3/6 books within language. They were generated and the central interval sealed **before** the one Eye read. No reference floors were used for arm selection. Maximum residue share is the frozen statistic, with empirical central endpoints at sorted indices1 and62; passages are not treated as independent uncertainty units. [Reference rows](../results/marathon33_20261030/PHASE_REFERENCE.json), [Eye rows](../results/marathon33_20261030/EYE_RESIDUE_TABLE.md), [pre-read seal](../results/marathon33_20261030/PRE_EYE_SEAL.json) and [phase gate](../results/marathon33_20261030/PHASE_GATE.json) retain the exact arithmetic. The Eye's3/6/5/4 pattern supplies no phase foothold under that rule. The unrelated prompt constants81/47/3 and66returns were not recalculated or fitted.

## Mask and concentration routes

The three non-deck machines and deck arm physically realize the exact mask on two aligned0101/1010 source forks, separated by four common inputs and followed by13 common inputs. Both fork words have sum2, XOR parity0 and symmetric moment3. Starting equal, the batch signatures and resulting states remain equal, so injectivity forces exactly four unequal outputs and the common segments return immediately after the close. **Conditional probability1**, independent of label naming, was proved and checked at N83 with unmodified physical-control keys and the independent Python encoder. The specified left words have probability1/256 in the explicitly named binary analogue; their probability under the pinned natural source is unmeasured. This is constructive reachability, not a natural event-rate estimate.

{t['MASK_EXACT_TABLE.md']}

Each entry is an exhaustive4096-case probability under the artificial source named in THEORY; these are exact values with zero enumeration uncertainty, not Clopper–Pearson intervals for natural prose. A third Python encoder independently reproduces all nine non-deck census probabilities. Catalogue-only conditional-fork witnesses are clarified in MENU_FORK_CLARIFICATION after the gate stop; they did not select or rescue an arm.

Route credit is **MASK_CONDITIONAL on the stated binary fork only; no MASK_NATURAL credit**. Concentration is **CONC_NONE for route credit, empirical rate unassessed**. No natural/pilot/main mask or concentration population was drawn. Its natural rate bound is therefore the uninformative **[0,1]**, with denominator0; a0/n upper bound or a Clopper–Pearson interval would be invented evidence. The concentration-positive fixture is an instrument check, not an arm reaching the source phenomenon.

The predicted pair-level property is equality of completed-batch signatures, together with later common-input occupancy and matching phase. SUM keys this to modular batch balance, XOR to parity, MOMENT to symmetric weighted balance; the deck chooses the same write on equal signatures. No source modification or pair identifier is encoded. These properties could make some pairs relatively quiet, but two high-return pairs have not been demonstrated under the pinned source. A small quotient can also raise returns on many pairs; the mechanism alone does not guarantee two-pair concentration.

## Pilot/main and requested full card

The frozen phase rule bars pilot and main. No arm is retained and no empirical best arm is defined. The64-group selection/power instruments,512-group cohort,256fallback and their power allocations are **NOT_RUN_RULE_STOP**. This is a genuine rule forbidding the next stage, not missing data, unbuilt prerequisite or a runtime excuse. [Pilot table](../results/marathon33_20261030/PILOT_TABLE.md) and [main table](../results/marathon33_20261030/MAIN_TABLE.md) explicitly record denominator0 for every arm and K0/null/QT_TC6_3/R_6_3 comparison.

Consequently population five-floor/binding-floor hits, joints, corners/intervals, S2, E8, five occupancies, H, flatness all/b/bc, fixed/selected concentration tails, Lmax/13-run/mask intervals, A/B/F lower tails, repeat-map R/J/M and batch return profiles are unavailable. Full physical-control rows retain those counted controls where implemented, but are not promoted to pilot/main estimates. **No eligible arm reaches either route while keeping the corner.** No CANDIDATE, family-weight update, cipher SIGNAL, decoder or recovery-gate credit is claimed.

## Validation and delivery

[VALIDATION](../results/marathon33_20261030/VALIDATION.json) independently re-encrypts/decodes **{v['independent_characters']:,} characters** across every control original and all64 K0 references. All14 protected nulls pass independent checks. Both saved cohorts regenerate byte-for-byte. A slow specification-written detector and separate iterative floor/lag counters recount **{v['slow_blocks']} whole carriers /{v['slow_passages']} passages**, including every physical original/null and16 balanced reference carriers; floors, occupancy, concentration and masks agree. The whole-group unit is retained. There are no main corner groups to replay.

Every saved table is rebuilt into empty owned storage with byte equality and canonical JSON equality. The finalizer, detector fixtures, reference interval and saved Eye gate replay without reading raw Eye data again. [EMPTY_REBUILD](../results/marathon33_20261030/EMPTY_REBUILD.json), [GENERATED_MANIFEST](../results/marathon33_20261030/GENERATED_MANIFEST.json) and [REPRODUCE](../results/marathon33_20261030/REPRODUCE.md) give compact receipts and exact commands. Shared ledger, README, AGENTS and research maps remain untouched; only the step650 pending handoff is written. Artifact budget, own-file commit and origin/main push complete delivery.

NEXT: {NEXT}
'''
    (ROOT/'notes/MARATHON33_MASK_AND_CONCENTRATION_20261030.md').write_text(text)
    pending=ROOT/'notes/pending/step650_IDEAS_ROWS.md';pending.parent.mkdir(exist_ok=True)
    pending.write_text(f'''# Step650 Tier1 handoff — Marathon33

Marathon33 reviewed16 mechanisms, eight scoped new from four unused personas, and tested one deck and three non-deck batch machines with exact same-phase covariance and constructed mask reachability. No readable unknown text appeared; the single frozen Eye reading gave modulo4 residues3/6/5/4 within K0's central95% range, so all four arms were dropped as NO_COVARIANT_ARM before pilot or main, with no family-weight change.

|Tier1 row|Hypothesis and expected observation|Test and result|Limits|
|---|---|---|---|
|650-BATCH|A four-letter aggregate commit can preserve the exact mask and favor pairs with aggregate-equivalent source forks.|Four selected arms; {totals['codec_words']:,} exhaustive toy words, zero doubles; {totals['same_phase_cases']:,} same-phase covariance cases pass, {totals['cross_phase_violations']:,}/{totals['cross_phase_cases']:,} cross-phase cases violate; native witnesses after256 common letters.|NO_COVARIANT_ARM; strict phase premise unsupported; no whole-family exclusion.|
|650-MASK|Equal four-letter signatures let pointwise-unequal forks rejoin at once.|Exact N83 mask construction for all4 arms; binary analogue exact probabilities SUM/MOMENT9/64 atN7 and1/4 atN8/9, XOR1, deck169/1024 atN7 and1/4 atN8/9.|MASK_CONDITIONAL only on stated constructed fork; natural rate unknown [0,1], no cohort denominator.|
|650-PHASE|Canonical Eye passage offsets should show batch phase concentration beyond K0.|One counts-only Eye read: residues0/1/2/3=3/6/5/4, max1/3; fresh64 K0 central95 [.263157895,.592592593], add-one upper tail31/65.|No plaintext/key fit;0raw hashes; one control-fixture logic repair followed by all-control rerun before reference/Eye; no pilot/main.|

Report: [MARATHON33_MASK_AND_CONCENTRATION_20261030](../MARATHON33_MASK_AND_CONCENTRATION_20261030.md). NEXT: {NEXT}
''')
    (D/'REPRODUCE.md').write_text('''# Reproduction

Use one worker and one numerical thread. Run from the repository root with the absolute Python interpreter. Existing ignored generated output directories must first be moved to an owned archive path; worker output files deliberately use exclusive creation. Preserve EYE_STARTED and EYE_RESIDUES and never invoke eye again for validation. The Eye is not needed to reproduce any table from saved structural rows.

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon33_20261030/prepare650.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon33_20261030/run650.py controls
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon33_20261030/run650.py reference
```

The original one-shot `run650.py eye` operation is already sealed. It reads data/derived/messages.json once, strips each leading marker, applies both detectors, and persists only passage positions and residues. It is not part of a replay command.

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon33_20261030/validate650.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon33_20261030/deliver650.py
```

The historical first control attempt and the one fixture repair are retained under generated/pre_repair; current source implements the repaired, consistent finalizer. prepare650 authenticates its exact code closure and nine books before copying. Books were available at exact copied/public paths in the main or lane3 clone and have the committed SHA pins; no download was used. NumPy/SciPy are available in the owner venv; only SciPy's beta quantiles are used for arithmetic finalizer fixtures. Node encoders use builtins. Task seed namespace650000000; physical650000100, fresh phase reference650100000. There is no pilot or main seed output. Bulk files are ignored and pinned in GENERATED_MANIFEST.
''')
    clock('delivery_tables_checkpoint',True)
if __name__=='__main__':main()
