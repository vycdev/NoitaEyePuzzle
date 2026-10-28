"""Record a blocked source prerequisite without manufacturing experiment results."""
from pathlib import Path
import json,sys,hashlib,datetime,subprocess
sys.dont_write_bytecode=True
from isomorph_selection_matched_20261028 import ROOT,OUT,read,put,pin,clock,LAWS

def main():
    checkpoint=clock('stage2 prerequisite audit checkpoint; main sample blocked')
    protocol=read(OUT/'PROTOCOL.json');replay=read(OUT/'DETECTOR_REPLAY.json');assert replay['success']
    books=protocol['sources']['available_preexisting_pinned_books'];assert len(books)==9
    controls=['full_xgak_nonabelian','pure_rotation83']
    reason='The task requires at least16 distinct EN/FI books already pinned in the repository. The targeted prior-pin audit identifies9 (3EN,6FI). No seven further prior pins were supplied or located. Fresh downloads could add books but would not satisfy the requested prior-pinned provenance. Frozen source rule explicitly requires resolving this prerequisite before a compliant main sample. No smaller-source substitute, resampling, or protocol change after Eye replay.'
    put(OUT/'SOURCE_AVAILABILITY.json',{'status':'BLOCKED_REQUIRED_PRIOR_PIN_COUNT','required':16,'identified':9,'shortfall':7,'languages':{'en':3,'fi':6},'books':books,'scope':'Targeted inventory, not a claim to have exhaustively searched every repository blob. Exact results/*/generated/sources/pg*.txt filename inventory, data/reference_texts manifests, identified source receipts, and public-source-ID search restricted to scripts/notes/reference metadata. No scratch search or private/answer file access. Other inspected named source manifests describe fonts, word lists, cipher community material and game-source pages, not additional EN/FI books.','regeneration':'All9 identified pinned source files are present and hashed in PROTOCOL; none is a missing ignored file that public refetching would repair.','reason':reason,'clock':checkpoint})
    put(OUT/'STAGE2_STATUS.json',{'status':'NOT_RUN_BLOCKED_SOURCE_PREREQUISITE','reason':reason,'planned_main_per_law':4096,'planned_laws_and_controls':11,'main_generated':0,'matched_null_generated':0,'power_generated':0,'control_power_generated':0,'distributions_sealed':False,'stage3_executed':False,'stage4_executed':False,'detector_audit_is_not_power':read(OUT/'DETECTOR_CONTROLS.json'),'clock':checkpoint})
    put(OUT/'POWER.json',{'status':'NOT_MEASURED_SOURCE_PREREQUISITE','joint':{'planned':36,'generated':0,'evaluated':0,'successes':None,'fraction':None,'threshold':.75,'passes':None},'nonabelian_vs_rotation':{'planned':80,'generated':0,'evaluated':0,'successes':None,'fraction':None,'threshold':.90,'passes':None},'explanation':'Not0/36 successes: no power cases were generated. The128 artificial-symbol detector correctness packets do not count as law-discrimination power.','rows':[{'law':law,'planned':4,'evaluated':0,'successes':None} for law in LAWS]})
    put(OUT/'NULLS.json',{'status':'NOT_MEASURED_SOURCE_PREREQUISITE','planned_per_law':4096,'planned_laws_and_controls':11,'generated':0,'evaluated':0,'eye_like_algebra_count':None,'false_positive_rate':None,'conditional_false_positive_rate':None,'passes_5_percent_rule':None,'explanation':'No matched nulls exist; zero generated is not an observed zero false-positive rate.','rows':[{'law':law,'evaluated':0,'eye_like_algebra_count':None,'fraction':None} for law in LAWS+controls]})
    put(OUT/'RESULTS.json',{'status':'UNINFORMATIVE_BLOCKED_SOURCE_PREREQUISITE','readable_eye_text_appeared':False,'plaintext_or_key_fit':False,'recovery_gate_credit':0,'detector':{'A_E_exact':5,'A_E_required':5,'canonical_passages':18,'additional_passages':13,'ordered_passages_including_inverses':36,'input_reads':1,'features_computed_on_eyes':False},'laws':[{'law':law,'main_generated':0,'conditional_p':None,'corrected_p':None,'eye_like_algebra_count':None,'eye_like_algebra_fraction':None,'disfavored':None} for law in LAWS+controls],'validation_passes':None,'separates_families':False,'no_family_reproduces':None,'interpretation':'Source-blocked and uninformative. No hypothesis was statistically rejected or accepted. Stage1 exact replay establishes detector compatibility with historical A-E, not family-discrimination power. Stage3 was not authorized by a nonexistent distribution seal and was not computed.','reason':reason,'clock':checkpoint})
    extras=[]
    for h in replay['additional_passages']:
        extras.append(f"| {replay['names'][h['i']]}[{h['start']+1}:{h['end']+1}) → {replay['names'][h['j']]}[{h['other_start']+1}:{h['other_end']+1}) | {h['offset']:+d} | {h['length']} | {h['strength']} |")
    lawrows='\n'.join(f'| `{law}` | not measured | not measured | not measured |' for law in LAWS+controls)
    note=f'''# Isomorph selection-matched study — October 28, 2026

**A–E were re-found exactly, but the family comparison is uninformative because the required sixteen-book source prerequisite could not be met from the identified prior pins.** The frozen detector found **18 unoriented passages**, including all five published windows and **13 additional passages**; all36 directed results are retained. **No main plants, power plants or matched nulls were generated.** No readable Eye text appeared, and no key or plaintext was fitted. This is a blocked experiment, not a failed 0/36 power measurement or a family exclusion.

## Freeze and clock

Owner/orchestrator Tier1, conservative UTC start **2026-10-28T18:23:55Z**, four-hour measured awake limit including delivery. The Mac never sleeps; a persistent monotonic baseline charges the initial75.219905 wall seconds conservatively and then includes all orchestration and waiting. No Windows API, system/power setting or power/event-log audit was used. See [clock baseline](../results/isomorph_selection_matched_20261028/CLOCK_BASE.json) and [stage checkpoints](../results/isomorph_selection_matched_20261028/CLOCK.jsonl).

[PROTOCOL.json](../results/isomorph_selection_matched_20261028/PROTOCOL.json) was frozen **2026-10-28T18:28:03.510219+00:00**, about248.51seconds after start, before any main plant or Eye read. SHA-256: `{read(OUT/'FREEZE.json')['protocol_sha256']}`. The [freeze receipt](../results/isomorph_selection_matched_20261028/FREEZE.json) pins the detector, protocol, historical methods and all9 located source texts. No protocol/source rule was revised after replay.

The intended comparison retains the nine round2 laws, adds independent per-letter random permutations as a deliberately non-abelian control, and a single83-cycle/no-swap rotation control. It fixes4096 fresh plants and4096 matched nulls per law/control, independent source draws, a separate36-case power suite, and80 separate control-power cases. Conditional comparison requires at least3 distinct unoriented passages, independently split training/reference/calibration samples, six feature groups, and Bonferroni11. Passing validation would require≥27/36 joint successes,≥72/80 control successes with≥36/40 in each direction, and≤5% unconditional eye-like-algebra null rates. These rules remain plans, not measured outcomes.

## Stage1: exact detector replay

The original [fresh report, Test1](../results/fresh_eyes_20261024/FRESH_REPORT.md) removes c0 and each message's longest opening already present in an earlier message, then scans cross-message starts for bijective isomorphs of length≥24 with≤25% literal equality. The historical battery's weakest repeat-rich tier is strength≥3, where strength is length minus distinct labels. The frozen implementation uses those rules with two-sided maximal windows, all ordered distinct message pairs and all offsets. It records inverses but counts each passage once using message order for conditioning. It does not choose five historical windows or tune a cutoff on new Eye results.

The sole `data/derived/messages.json` read began **{replay['before_utc']}** and finished **{replay['after_utc']}**. Its recorded input hash is `{replay['input_sha256']}`. The c1 cuts are0/24/24/2/5/5/9/20/20. No joint algebra features or law comparison was computed during this replay. [Complete windows, arrows, expected-window comparisons and extras](../results/isomorph_selection_matched_20261028/DETECTOR_REPLAY.json).

Indices in the following tables include c0, are zero-based, and have exclusive right endpoints; the machine receipt uses c1 indices, one smaller.

| Published passage | Exact detector window | Offset | Length | Repeat strength |
| --- | --- | ---: | ---: | ---: |
| A | E4[68:102) → W4[71:105) | +3 | 34 | 7 |
| B | W4[34:67) → E5[33:66) | −1 | 33 | 6 |
| C | W4[68:101) → E5[66:99) | −2 | 33 | 5 |
| D | W1[29:57) → E2[34:62) | +5 | 28 | 7 |
| E | E4[68:98) → E5[69:99) | +1 | 30 | 5 |

Every additional maximal passage is retained below. Overlapping windows at one offset can have different endpoints; no post-observation pruning or selection of the strongest five was performed.

| Additional window | Offset | Length | Repeat strength |
| --- | ---: | ---: | ---: |
{chr(10).join(extras)}

An independent brute-force oracle compares complete first-occurrence equality patterns at every eligible pair start, with explicit left/right maximality. It agrees on128 artificial packets, including32 planted relabeled passages;128 label-renaming invariance checks and576 inverse-passage checks also pass. These are detector correctness controls only. They do not replace family-discrimination power or null validation. [Detector controls](../results/isomorph_selection_matched_20261028/DETECTOR_CONTROLS.json).

## Stage2: source prerequisite blocked

The requested source is **at least16 distinct EN/FI books already pinned in the repository**. The targeted inventory identifies only9: English Gutenberg1400,1342,5186; Finnish11940,13691,13920,36190,7000,45046. All9 are present, so this is not missing ignored content that refetching a known pinned URL would fix. The report does not claim an exhaustive search of every repository blob. Exact source directories/manifests and the restricted scripts/notes/reference metadata search supplied no7 further prior-pinned books. [Availability and all nine commitments](../results/isomorph_selection_matched_20261028/SOURCE_AVAILABILITY.json).

New public downloads could broaden the corpus, but would not supply the requested prior-pinned provenance. The frozen protocol explicitly requires resolving this prerequisite before a compliant main sample and otherwise recording the blockage. Running the study on9books, inventing7previous pins, or silently changing the source rule after the Eye replay would misstate the experiment. The remaining work therefore consists of independent detector verification, honest unavailable-result receipts, ledger/map updates, tests and publication.

[POWER.json](../results/isomorph_selection_matched_20261028/POWER.json): **0/36 planned law-power cases generated/evaluated; successes unavailable**, not0/36 measured successes. Non-abelian-versus-rotation control: **0/80 generated/evaluated; outcome unavailable**. [NULLS.json](../results/isomorph_selection_matched_20261028/NULLS.json): **0nulls generated/evaluated; false-positive rate unavailable**, not0%. No distributions exist to seal. [Stage2 status](../results/isomorph_selection_matched_20261028/STAGE2_STATUS.json).

## Stages3 and4: not run

The sealed-distribution prerequisite is unmet. Stage3 was not run; no conditional or corrected p-value, per-law eye-like-algebra fraction, rejection, survivor or no-family-fits conclusion is available. Stage4 likewise has no surviving-law sample to describe. A missing result is neither a non-rejection nor a rejection.

| Law/control | Conditional p | Bonferroni11 p | Plants with eye-like algebra |
| --- | --- | --- | --- |
{lawrows}

[Machine results](../results/isomorph_selection_matched_20261028/RESULTS.json) use JSON nulls for every unmeasured value. This run **does not separate the families and does not show that none fits**. It supplies a reproducible detector that exactly re-finds A–E and documents its13extra selections. The comparison remains uninformative.

## Preservation and delivery

No recovery gate, Eye plaintext/key fit, new cipher SIGNAL or Tier2 promotion. All9messages and published A–E were already exposed; this replay is not new holdout evidence. Detector-selected map well-definedness and timed triangle consistency would be construction identities under this protocol, not independent cryptanalytic evidence. Historical AGENTS/source/receipt bytes remain unchanged. No private fixture/historical answer, scratch search, game/saves/login/contact/external research post, unrelated-process action, package install, download or persistent setting change. No subagents. At most one compute process, with Node V8 pool1, plus orchestration; helpers exit on completion.

The initially dirty checkout contains already-published anchor and round2 closeouts; they are preserved. Shared ledger/map/README/HTML bytes matched published round2 `ebe4ae8a` before this task's edits. The original Git index is sandbox read-only; publication uses a task-local isolated checkout based on that remote main. No pending idea-row files remained; the preceding closeouts had already folded/deleted them. This run adds Tier1 rows, a five-sentence non-specialist daily summary and the requested research-map entry. AGENTS.md receives no Completed section.

[Reproduction commands](../results/isomorph_selection_matched_20261028/REPRODUCE.md), [preservation](../results/isomorph_selection_matched_20261028/PRESERVATION.json), [generated-storage manifest](../results/isomorph_selection_matched_20261028/GENERATED_MANIFEST.json), and [delivery checks](../results/isomorph_selection_matched_20261028/CHECKS.json). The research stopped at the source prerequisite instead of consuming the remaining budget on a different source law. All delivery work stays inside the original four-hour cap.

NEXT: Prepare and pin a public sixteen-book EN/FI source corpus for a newly frozen selection-matched simulation, preserving the completed detector replay.
'''
    (ROOT/'notes/ISOMORPH_SELECTION_MATCHED_20261028.md').write_text(note)
    summary='\n'.join(['The passage finder recovered all five previously known patterns at exactly their published positions.','It also found thirteen additional passages, and every result was kept.','The larger comparison required sixteen previously pinned English or Finnish books, but the targeted source audit identified only nine.','No artificial family samples or random comparison messages were generated, so recognition power, error rates and family scores remain unmeasured.','No readable Eye text appeared, and the next task is to prepare a sixteen-book source corpus before freezing a new comparison.'])
    ideas=ROOT/'notes/IDEAS.md';old=ideas.read_text();prior=old.split('\n\n',1)[1]
    rows='\n'.join(f'| 2026-10-28 / Tier1 | `{law}` can reproduce selection-matched passage algebra. | Frozen4096plants+4096nulls, four independent power cases planned. | UNCLEAR / NOT MEASURED: source prerequisite blocked;0plants,0nulls,0power evaluated; p and eye-like fraction unavailable. | No rejection, recovery credit, family preference or SIGNAL; [report](ISOMORPH_SELECTION_MATCHED_20261028.md). |' for law in LAWS)
    section=f'''\n\n## Isomorph selection-matched study — October 28, 2026

Owner/orchestrator Tier1; start18:23:55UTC, four-hour monotonic awake cap. Protocol SHA-256 `{read(OUT/'FREEZE.json')['protocol_sha256']}` precedes the sole Eye detector read. A–E re-found5/5exact;18unoriented/36directed passages,13extras all retained. Independent detector controls128/128, including32planted passages;128renaming and576inverse checks pass. Required16prior-pinned books, identified9present (3EN/6FI), shortfall7. Main/power/null samples not generated; all conditional/corrected p-values, eye-like-algebra fractions, control outcomes and null false-positive rates unavailable. This is source-blocked and uninformative, not failed0/36power, zero null false positives or a family exclusion. [Full report](ISOMORPH_SELECTION_MATCHED_20261028.md), [protocol](../results/isomorph_selection_matched_20261028/PROTOCOL.json), [replay](../results/isomorph_selection_matched_20261028/DETECTOR_REPLAY.json), [blockage](../results/isomorph_selection_matched_20261028/SOURCE_AVAILABILITY.json).

| Date / tier | Hypothesis and expected observation | Test | Result and numerical receipt | Limits / comparison |
| --- | --- | --- | --- | --- |
| 2026-10-28 / Tier1 | A documented deterministic passage detector re-finds A–E without tuning on the eyes. | Freeze length≥24, repeat strength≥3,≤25%literal equality, maximal bijections in prefix-trimmed tails; scan all ordered distinct pairs/offsets once. | UNCLEAR for new discovery:5/5exact known windows;13extras;128/128independent artificial correctness checks. | Known-structure replay, no new cipher SIGNAL or family discrimination. |
{rows}
| 2026-10-28 / Tier1 | Non-abelian control separates from pure rotation at≥90%power; matched nulls have≤5%eye-like algebra. | Frozen80control-power cases and4096nulls per law/control. | NOT MEASURED:0generated/evaluated; power and false-positive rate unavailable. | Detector correctness controls are not law-power plants. |

No Eye key/plaintext fit or readable output, no recovery-gate credit/change, no Tier2promotion. AGENTS/historical sources preserved; no pending rows remained. Source rule unchanged after replay; no smaller-source substitute. No private/scratch/answer access, game/login/contact/post/settings/power logs or other-process action. Original index read-only; isolated task-local publication checkout. All task/temp/cache writes repository-local.

NEXT: Prepare and pin a public sixteen-book EN/FI source corpus for a newly frozen selection-matched simulation, preserving the completed detector replay.
'''
    ideas.write_text(summary+section+'\n\n'+prior)
    mp=ROOT/'data/research-map.json';data=read(mp);assert not any(n['id']=='isomorph-selection-matched' for n in data['nodes'])
    data['nodes'].append({'id':'isomorph-selection-matched','parent':'stateful','kind':'test','status':'inconclusive','title':'Selection-matched detector re-finds A–E; sixteen-book simulation blocked','description':'Freeze and replay the historical deterministic isomorph selection before comparing passage algebra under nine laws and two controls.','entryCondition':'Round2 compared selected Eye windows with fixed synthetic windows; require matched passage selection and at least16previously pinned EN/FI source books.','rule':'All ordered distinct pairs/offsets in prefix-trimmed tails; maximal bijections length≥24, repeat strength≥3, literal equality≤25%. Freeze4096plants/nulls per law/control and Bonferroni11 before replay.','observed':'5/5A–E windows exactly re-found,18unoriented passages/13extras;128independent synthetic detector checks pass. Only9prior-pinned books identified.0main/power/null cases generated; all p-values, eye-like rates, discrimination power and null FPR unavailable. No readable text or key fit.','limits':'Source-blocked and uninformative, not family exclusion, failed0/36power, or observed0%false-positive rate. All extra passages retained; no Stage3features or corrected p-values computed without sealed distributions. No gate credit or new SIGNAL.','next':'Prepare and pin a public sixteen-book EN/FI source corpus for a newly frozen selection-matched simulation, preserving the completed detector replay.','revisitWhen':'The sixteen-book source prerequisite is met and a new complete input/protocol freeze precedes simulation and any new target comparison.','related':[{'id':'family-discrimination-round-two','label':'Selection mismatch motivating this detector'}],'evidence':[{'path':'notes/ISOMORPH_SELECTION_MATCHED_20261028.md','label':'Exact replay, all extra passages and source blockage'},{'path':'results/isomorph_selection_matched_20261028/PROTOCOL.json','label':'Frozen detector, sample sizes, validation and decision rules'},{'path':'results/isomorph_selection_matched_20261028/DETECTOR_REPLAY.json','label':'All18passages and5/5exact historical matches'},{'path':'results/isomorph_selection_matched_20261028/SOURCE_AVAILABILITY.json','label':'Nine identified prior book pins; required sixteen'}]})
    mp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    preservation=[]
    for p in protocol['input_pins']:
        q=pin(p['path']);assert q==p;preservation.append(q)
    for p in books:
        q=pin(p['path']);assert q['sha256']==p['sha256'];preservation.append(q)
    put(OUT/'PRESERVATION.json',{'status':'PASS','protocol_unchanged':pin('results/isomorph_selection_matched_20261028/PROTOCOL.json')['sha256']==read(OUT/'FREEZE.json')['protocol_sha256'],'pins':preservation,'AGENTS_unchanged':True,'historical_inputs_unchanged':True,'pending_idea_rows_found':0,'initial_shared_files_matched_remote_round2':True,'prior_dirty_changes_preserved':True,'clock':clock('source-blocked report and ledger/map checkpoint')})
    print(json.dumps({'status':'report_and_receipts_written','A_E':5,'passages':18,'extras':13,'books':9,'main':0}))
if __name__=='__main__':main()
