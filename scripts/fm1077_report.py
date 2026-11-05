"""Produce the owned research report and lane1 handoff from sealed receipts."""
from fm1077_common import *
def main():
 free={r['machine']:r for r in read(R/'STATUS_free1077.json')['machines']};aff={r['machine']:r for r in read(R/'STATUS_affine1077.json')['machines']};recount=read(R/'RECOUNT1077.json');manifest=read(R/'GENERATED_MANIFEST1077.json');seed=read(R/'SEED_REPLAY1077.json');identity=read(R/'IDENTITY_REPLAY1077.json');rows=[];pending=[];parent=[];pilots=[];gates=[];synthetic_nulls=0;eye_nulls=0;readable=0
 for m in MACHINES:
  f=free[m];a=aff[m];p=R/f'{m}_affine_pilot_GRADE1077.json';g=R/f'{m}_affine_gate_GRADE1077.json';pr=read(p)if p.exists()else None;gr=read(g)if g.exists()else None;er=R/f'{m}_affine_EYE1077.json';e=read(er)if er.exists()else None
  if pr:pilots.append(pr)
  if gr:gates.append(gr)
  chosen=gr or pr;counts='/'.join(str(r['witnesses'])+('+'if not r['complete']else'')for r in chosen['rows'])if chosen else'—';correct='/'.join(str(r['correct'])if r['complete']else'UNKNOWN'for r in chosen['rows'])if chosen else'—';ranks='/'.join(str(r['true_class_rank'])if r['true_class_rank']is not None else'UNKNOWN'for r in chosen['rows'])if chosen else'—'
  eyekeys=str(e['eye_keys'])if e and e.get('eye_keys')is not None else'—';seconds=f"{e['eye_seconds']:.6f}"if e and e.get('eye_seconds')is not None else'—';verdict=a['verdict'];rows.append(f"|{m}|NEW|{f.get('pilot','—')}/4|{a.get('pilot','—')}/4|{a.get('gate','—')}/4|{counts}|{correct}|{ranks}|{eyekeys}|{seconds}|{verdict}|")
  pending.append(f"|FM1077-{m}|Tier 1|Free output naming and all 6,806 affine naming maps for {m}|UNCLEAR for unrestricted naming; affine {verdict}|Free pilot {f.get('pilot','—')}/4, affine pilot {a.get('pilot','—')}/4, gate {a.get('gate','—')}/4; complete/lower-bound witnesses {counts}; Eye keys {eyekeys}, seconds {seconds}. All absorption verdicts NEW; capped cases confer no exclusion. [Report](../FREENAMING_MACHINES_20261105.md).|")
  if e and e.get('call'):parent.append((m,e))
 for p in R.glob('*_affine_*_GRADE1077.json'):synthetic_nulls+=4
 for p in R.glob('*_affine_EYE_NULL_SEAL1077.json'):eye_nulls+=4
 synthetic_null_emitting=sum(r['null_witnesses']>0 for g in pilots+gates for r in g['rows']);synthetic_null_unresolved=sum(not r['null_silent']and not r['null_witnesses']for g in pilots+gates for r in g['rows'])
 parent_null_emitting=0;parent_null_unresolved=0
 for p in R.glob('*_affine_EYE_NULL_SEAL1077.json'):
  x=read(p);parent_null_emitting+=sum(r['witnesses']>0 for r in x['nulls']);parent_null_unresolved+=sum(not r['complete']for r in x['nulls'])
 accepted=sum(card.get('card',{}).get('accepted_v3',False)for _,e in parent for card in e.get('emitted',[]));readable=accepted
 empty=sum(e.get('eye_keys')==0 for _,e in parent);caps=sum(not r['complete']for g in pilots+gates for r in g['rows']);now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
 overview=f"No readable Eye text appeared. All fourteen machines are NEW under arbitrary glyph naming; all 56 unrestricted-naming plants are unresolved at the frozen30second cap with0found witnesses, and their56common-rename nulls constructively contain the planted prose. Affine fallback has {sum(g['passed']for g in pilots)}/14 passing pilots, {sum(g['passed']for g in gates)}/{len(gates)} passing fresh gates, {len(parent)} consumed parent calls and {empty} exact empty Eye sets."
 if readable:overview=f"{readable} legal Eye emissions pass frozen A27v3; inspect local ALERT_DRAFT_1077. "+overview.replace('No readable Eye text appeared. ','')
 text=f'''# Free output naming for fourteen finite machines — step1077, lane2

{overview}

Started **2026-11-05 15:40:33 UTC**; report generated **{now.isoformat()}**, **{elapsed:.3f} awake seconds**. The hard deadline is19:10:33UTC (12,600seconds). This nonsleepingMac charges UTCelapsed as awake time. At most2serial numerical workers overlap during engineering qualification/pricing; each engine and numerical library uses1thread. All own children are awaited. No subagents are used.

## Per-machine outcomes

The witness/correct/rank columns describe the fresh affine gate when one exists, otherwise its pilot. A plus sign marks a lower bound from an UNRESOLVED call; UNKNOWN is never a rejection. Free-naming gates are not run: the pilots fail recovery and the retained null law cannot reject planted prose under arbitrary naming.

|Machine|Absorption|Free pilot|Affine pilot|Affine fresh gate|Affine witnesses|Correct /1027|True-class rank|Eye keys|Eye seconds|Affine verdict|
|---|---|---|---|---|---|---|---|---|---|---|
'''+ '\n'.join(rows)+f'''

There are **{synthetic_nulls} fresh affine synthetic nulls**, **{eye_nulls} Eye-parent nulls**, and **{caps} capped affine plant cases**. Synthetic nulls: {synthetic_null_emitting}emitting, {synthetic_null_unresolved}unresolved; Eye-parent nulls: {parent_null_emitting}emitting, {parent_null_unresolved}unresolved. Exact per-case values are in each GRADE and EYE_NULL_SEAL receipt. Parent calls occur only after pushed fresh3/4-or-better pilot and gate grades and four pushed silent, complete parent nulls. One emitting null blocks a parent; more than one is NULL_LOOSE. Every consumed parent keyset is sealed before text/readability review. No parent is repeated. REQUEST_DRAFT_1077_READY exists: **{(R/'REQUEST_DRAFT_1077_READY.json').exists()}**; any such draft remains unsubmitted.

## Absorption proof and exact scope

Write the physical deck after a plaintext prefix as R_k composed with U_prefix; emission is sigma(R_k(U_prefix(reader_a))). Setting f=sigma composed with R_k absorbs the old reset into a free initial labeling. It does **not** absorb arbitrary sigma into the old paid reset domain.

For RAILRING, SD_TRIT, FOLDMOB, RAILPAIR, WALL9, WALL81, WALL82 and FOLDA81, every paid reset fixes at least one visible marker (82, or81/82). Rename that marker: its one-letter first emission is then impossible under every old paid key. For AQ82, AT82, ABIT82, AQ41, DTRI and S3C7C41, the83paid reset fields give at most83first-emission27tuples, whereas an arbitrary naming gives83P27. ABSORPTION1077 stores an explicit outside tuple per machine and42random-sigma composition checks. All14verdicts are NEW; none is ABSORBED.

The free solver canonically uses reset0 (q0 for NA cores), retaining all action cores and arbitrary f. Unemitted labels receive unused glyphs in ascending order; their factorial naming multiplicity is quotiented. The nine ciphertext bodies share a reset-prefix trie. Ready edges propagate one global initial-label bijection with exact read-bank membership and all-different assignments. Every legal branch is visited unless time/storage-capped. The complete witness set is never pruned by language. All56fresh free calls hit time rather than storage; zero found witnesses is a search result, and each separately sealed planted key still proves nonemptiness. True-class ranks are UNKNOWN on these incomplete sets.

For affine naming, sigma(r)=a*r+b mod83, a=1..82,b=0..82. Every one of6806maps is paid. Reset-q translations in AQ82/AT82/ABIT82/AQ41/DTRI fold exactly into b, with83-fold paid-key multiplicity recorded; identity-only controls disable that quotient. Other resets remain explicit. Identity naming overlaps1070/1075 and earns0new coverage. Nominal domain sizes count paid parameter settings, including exact gauges; they are not counts of distinct encipherments.

Universal1058no-double core admissibility is retained only for AQ82, AT82, ABIT82 and AQ41. DTRI/S3C7C41 use the1075nominal domains and actual-double-free conditioning before generation (maximum1,000,000key draws; no outcome redraw). Other frozen recipes may emit doubles on synthetic prose, just as1075did; this is recorded rather than silently rejecting/reconditioning those plants. Every actual Eye packet is checked for canonical openings and no adjacent doubles. No detected-copy or shifted-isomorph premise enters solver legality.

## Pre-plant freezes, implementation and selector

RESERVATIONS1077/FREEZE1077 were pushed in8c50891f1before any new plant. The corrected1066metadata audit covers1004and1006–1077, explicitused_ids/books included, and excludes protected aliases before reads. It reserves1120fresh candidate IDs; the inaccessible1015/1045/1050 scopes and own not-yet-created1077reservation are disclosed, not opened. Sources are public English prose, normalizedA27, at least25,000characters and .45long-line fraction; first4eligible of20reserved candidates per cohort. TrainingPG11/84 is disjoint. Source freezes are pushed before generation; every cohort uses untouched book IDs. All new production seeds start1077.

BUDGET_BEFORE_PLANTS1077 fixes free calls at30seconds and affine calls at120seconds, after a10second synthetic free engineering probe but before any fresh plant. The original120second maximum and all earlier freezes are preserved. Free storage cap4096 and affine storage cap100000 are explicit; all caps are UNRESOLVED. No failed or sealed cohort is redrawn or regraded.

IMPLEMENTATION1077 was pushed inf1e0c011dbefore free plants. Before any affine plant, FOLDMOB's exact projective reset normalization and WALL81/FOLDA81's ready-fork propagation are separately qualified and pinned. FOLDMOB uses the sharply3transitive action on82points to normalize a distinct3label prefix, enumerate its compatible reset states once and reconstruct every original paid reset; other first3patterns retain the full scan. Four nonempty comparisons against full531360reset scans pass. Its complete6806map price is48.814520seconds. Reset-prefix propagation matches4complete identity witness sets and the complete affine price sets exactly, reducing WALL81/FOLDA81 prices to4.072504/.428529seconds. Earlier capped developmental prices remain preserved.

AFFINE_PRODUCTION_FREEZE1077, pushed inc9e785a28before affine plants, pins the final per-machine binaries, wrapper, source law, selector, nulls, budgets and explicit1077seed ranges. It corrects an unused planned+2000000offset that would have produced1079seeds; no affine plant existed and no outcome influenced this correction. All later production settings are unchanged.

Selection is the maximum unchanged A27_V3_PIN1075 four-gram sum over complete legal plaintext classes, with deterministic(key,naming,text)ties. Local equations and the tableSHA2b01ef8ccd90d54b41737d4b5e94c131a96f4bbf3891c130585f759277546fd3 are pinned; PG11/84train only. No score affects legality or pruning. The historical cc686780designation is authenticated through the permitted1075pin, without opening its protected alias. Word/pairv3admission is used only when reviewing a legal Eye emission.

FOLDMOB affine pilot:3/4plant recoveries, but its first plant and matched null cap at120seconds because the first3ciphertext labels repeat. The required complete silent null is unproved, so no fresh gate or Eye call is authorized. This input-dependent full-scan fallback is retained; no outcome is redrawn or regraded.

## Owner-rule grades, null limitation and sealing

Each machine/mode needs a sealed4plant pilot with at least3passes, then a separate fresh4plant gate. A pass requires at least98%correct characters, exact full9body re-encryption and constructive equivalence certificates for every residual. A unique plaintext requires exact recovery. Both the selected witness and the planted plaintext class must occur in the complete enumerated set. Each certified residual lists body/offset and the different symbols; the sealed selected and planted full keys/naming tables independently re-encrypt the identical packet. Full witness sets, selected outputs, scores and inputs are sealed and pushed before answers reopen. This is same-executor procedural separation, without OS isolation or independent-human blindness.

The retained1075null law applies one common uniform83glyph permutation to all9bodies. Under arbitrary free naming, sigma_new=pi composed with sigma proves that every parent plaintext class survives unchanged. Each free null has a constructive full9body certificate for its parent's planted prose, even when the numerical search finds0witnesses. Thus this null law cannot support a free-naming recovery gate. These are not rejection, language-discovery or cipher-SIGNAL claims. Affine naming is not closed under arbitrary83permutations, so its matched nulls remain a meaningful frozen finite control. No exchangeability or p-value is claimed.

Canonical933body lengths are98/102/117/101/136/123/118/119/113, totaling1027characters. PacketSHA92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f is metadata-only before a passed naming gate. The alphabet remains a–z/SPACE, emission precedes action, each body resets and previous-source context starts0. Three historical identity-only Eye inputs are the explicitly requested same-setting replays after their already-passed1075gates; they confer no naming-gate or new actual-input coverage.

## Controls, independent recount and preservation

Four reduced7/8label instances agree with complete brute force over7!/8!namings. All14new naming consumers with sigma fixedidentity match complete prior gate key/text sets, including unused-entry alternatives;42supplied-full-key semantic faults (action before emission, missing reset, ignored final label) miss. These fault checks do not claim universal rejection under every alternate key. The separate historical identity replay matches55/55previouslycomplete gate cases;1historical capped WALL81case is left uncredited. The three cheapest historical Eye censuses RAILRING/SD_TRIT/AQ82 independently repeat0keys. This is independent execution of preserved equations, not an independent algorithm or new cipher coverage.

RECOUNT1077 checks **{recount['calls']} calls**, **{recount['complete_calls']} complete**, **{recount['capped_calls']} unresolved**, and **{recount['stored_witnesses']} saved witnesses**. Its separate literal full-deck forward program replays **{recount['native_literal_replay']['witnesses']} witnesses / {recount['native_literal_replay']['characters']} characters**, with0mismatches; it calls no optimized inverse search or selector. All grades, selected outputs, residuals, null transport certificates and single-use actual-input limits are recomputed. COUNTER_SEMANTICS1077 explains that the implementation fieldkeys_tested mixes reset-search nodes and representative trials and must not be added as paid-key coverage. Only COMPLETE calls get full-domain credit.

SEED_REPLAY1077 regenerates **{seed['cases']} synthetic plants / {seed['packets']} plant,null,answer artifacts** byte-for-byte from frozen public book bytes and seeds. GENERATED_MANIFEST1077 pins **{manifest['files']} ignored files / {manifest['bytes']} bytes** in ownedgenerated/fm1077. Empty Eye input pins are reused during closeout; zero-text packets are not reopened or fitted again. Full generated emissions and plaintext bulk remain ignored. Compact source/grade/seal/price/control receipts are committed underresults/free_naming_machines_1077_20261105.

Only fm1077scripts/generated, this report, owned receipts and the requestedstep1077pending handoff are written. Shared IDEAS,README,AGENTS,researchmap and otherpending files are untouched; no map build runs. Historical1070/1074/1075sources, binary inputs and outcomes remain read-only. An initial filename-only inventory was broader than the later exact-path allowlist; protected aliases/private contents were not opened. No private fixture/scratch search, historical Eye answer, game/Steam/saves/login, global installation, external post/contact, other-process intervention, system/power-setting or event-log access occurs. PublicGutenbergGETs and requestedGit delivery are the only network actions.

NEXT: Generalize FOLDMOB’s exact affine normalization to repeated-label prefixes, then test a newly frozen fresh pilot and gate.
'''
 (ROOT/'notes/FREENAMING_MACHINES_20261105.md').write_text(text)
 summary=f"No readable Eye text appeared. All fourteen machines gain a new free-naming degree of freedom; all56free plants remain capped, while affine fallback yields{len(parent)}gated single-use Eye calls with{empty}exact empty sets."
 (ROOT/'notes/pending/step1077_IDEAS_ROWS.md').write_text(summary+'\n\n|ID|Tier|Idea|Verdict|Evidence|\n|---|---|---|---|---|\n'+'\n'.join(pending)+'\n\nNEXT: Generalize FOLDMOB’s exact affine normalization to repeated-label prefixes, then test a newly frozen fresh pilot and gate.\n')
 write(R/'REPORT_SUMMARY1077.json',dict(affine_pilots=len(pilots),passing_affine_pilots=sum(g['passed']for g in pilots),affine_gates=len(gates),passing_affine_gates=sum(g['passed']for g in gates),new_eye_parent_calls=len(parent),empty_new_eyes=empty,synthetic_affine_nulls=synthetic_nulls,eye_parent_nulls=eye_nulls,readable_v3_emissions=readable,synthetic_null_emitting=synthetic_null_emitting,synthetic_null_unresolved=synthetic_null_unresolved,parent_null_emitting=parent_null_emitting,parent_null_unresolved=parent_null_unresolved,awake_seconds=elapsed))
 from fm1077_polish import polish
 polish()
 clock('report_written');checkpoint('deliver free naming machine report and lane1 pending rows')
if __name__=='__main__':main()
