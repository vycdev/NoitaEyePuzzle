from instrument746 import *

def main():
 rep=load(D/'REPLICATION.json');band=load(D/'BAND_VERDICT.json');bt=load(D/'BAND_SPLIT.json');cross=load(D/'NULL_BAND_CROSS_644.json')['R63']['all'];sens=load(D/'SENSITIVITY.json');cc=load(D/'CLASS_SIZE_CENSUS.json');aud=load(D/'AUDIT_PHYSICAL_SLOW.json');seed=load(D/'SEED_REPLAY.json');timing=load(D/'TIMING.json');caps=load(D/'NECESSARY_TEST_CAPS.json');checks=load(D/'EMPTY_REBUILD.json');extra=load(D/'EXTRA_ARCHIVED_BAND_CROSS.json');start=clock('delivery_report_before',True)
 def lk(name,label=None):return '['+(label or name)+'](../results/repeat_map_instrument_redteam_20261030/'+name+')'
 def p(x):return f'{x:.10g}'
 def paired_text(z):
  from precision746 import exact_tail
  from decimal import Decimal
  value=format(Decimal(exact_tail(z)['decimal_p_45digits']),'.10E')
  return f"{z['wins']} wins, {z['losses']} losses, n={z['n']}, one-sided exact p≈{value}"
 def row(arm,field,bins):return '/'.join(str(bt['all'][arm][b][field]['count']) for b in bins)
 definitions=[]
 for name,z in band['conventions'].items():definitions.append(f"**{name}: {z['label']}**. Against K0: {paired_text(z['vs_K0'])}. Against own null on both-in-band common blocks: {paired_text(z['vs_own_null_in_band_common'])}. Across all matched null blocks: {paired_text(z['own_null_all_common'])}.")
 headlines=[]
 for arm in ORDER:
  z=cc['661']['all'][arm]['marginal'];e=z['max_class_le5'];m=z['mean_class_size'];h=z['max_class_le5_and_Jge111'];headlines.append('|'+ '|'.join(map(str,[arm,e['count'],e['n'],e['exact95'],m['median'],m['central95'],z['undefined_mean'],h['count']]))+'|')
 tlines=[]
 jlines=[]
 for minimum in ('22','23','24','25','26'):
  z=sens['T_L'][minimum];h=load(D/'EYE_L_RECEIPT.json')['histograms'][minimum]['component_histogram'];tlines.append('|'+ '|'.join(map(str,[minimum,z['R'],z['J'],z['M'],{k:v for k,v in h.items() if int(k)>1}]))+'|')
  jlines.append('|'+ '|'.join(map(str,[minimum,z['J'],sens['marginal'][minimum]['K0']['J']['q975'],sens['marginal'][minimum]['R_6_3']['J']['q975']]))+'|')
 corner_total=sum(cc['661']['all'][a]['corners']['n'] for a in ORDER);corner_small=sum(cc['661']['all'][a]['corners']['max_class_le5']['count'] for a in ORDER)
 ps=rep['frozen_rule_recomputed']['all']['primary'];g=cross['group_corner'];ctx=cross['context_corner'];now=datetime.datetime.now(datetime.timezone.utc);seconds=(now-START).total_seconds()
 text=f'''# Repeat-map independent instrument red team — step746, lane3

**{rep['label']}; {rep['discrepancies']} archived numerical discrepancies. No readable unknown Eye text appeared or was sought.** The independently rebuilt661 rule returns {rep['independent_verdicts']}. This is an instrument check on fully exposed saved cohorts, not fresh cipher evidence, a model exclusion, fitted key, key-bit reduction, SIGNAL or recovery-gate credit.

The task's corner premise conflicts with the archive. PROTOCOL_661, the632/644 notes and the actual661 scoring path define a five-floor corner with **45≤S2≤95**, occupancy1–4≤6/144 and occupancy5–8≥8/144. That corner has neither b≥110.904 nor S2≤66. The older scalar card uses **b≥110.904 and S2≤66**; these are distinct objects. Step729 explicitly documents the same distinction. I froze both conventions before scanning: preserve the archived corner for replication; separately evaluate the task's inferred **scalar corner AND five-floor joint**, then its S2≥45 subset. Scalar-only counts are also saved. The inferred conjunction is labelled as an interpretation, never substituted into661. This definition conflict requires lead review before any scoreboard use.

Start **2026-10-30T20:41:50Z**, measured awake conservatively as UTC elapsed on the owner-described nonsleeping Mac. Hard cap12600s;1500s delivery reserve. Research/report checkpoint {now.isoformat()}, {seconds:.3f}s charged. One serial numerical worker, absolute interpreter `/Users/vycdev/eyeloop/venv/bin/python`, all numerical thread settings1. No new cipher/source/key/null cohort or Eye fit. All new files are task-owned; synthetic audit/replay bulk, copied factory code/public books and caches are ignored under generated/. No shared ledger/map/README/AGENTS edit or other-clone write.

## Controls, freeze and sizing

The independent instrument imports or copies no producer or681 measurement code. Python parses packet/row identities, checks passage maps and constructs positional union-find plus a separate BFS on all1027 nodes. A separately authored native library counts the five floors/cycles/triangles and literally rebuilds maximal bijection windows from each start. The slow Python detector independently rediscovers complete passages. Physical replay uses direct card arrays; only existing-seed regeneration reuses authenticated historical source/key factories.

All VERDICT entries are DONE in the sealed {lk('CONTROL_CHECKLIST.json')} before the first full-scan row. The real finalizers read that on-disk ledger and verify its SHA seal, with no fixture-default pass flag. Pre-scan controls include1024 exhaustive five-node graphs, a hand70/35/35 packet, a triangle/cycle fixture, all five detector minima, a closed-form1027-character physical round trip, an exact1152/.25 lag oracle, every floor boundary, UNKNOWN/triangle-conflict exclusions, all occupancy/band cutoffs, exact paired tails through20 discordances, zero-discordancep1, rank/interval endpoints, every tension/replication/band label, serialization, renderer and validation adapter. Actual faulty graph formulas count singletons, add opening edges and shift rank; actual wrong corner/band formulas drop≤66 or use>45. An inline faulty identity consumer swaps output arm labels in one block and is rejected by the role digest; an incorrectly ordered renderer call is rejected by the frozen order check. Input fixture files are not edited to fabricate those catches. See {lk('CONTROLS.json')} and {lk('ADDITIONAL_CONTROLS.json')}.

The16,384-row fixture has4096 blocks×4 roles. Expectations were written before execution: R63 has64 scalar/floor corners,16 below45, hence48 banded; K0 and own null each8. Raw R63:null discordances56:0; banded R63:K0 discordances40:0; both-in-band own-null discordances8:0. The real serialized finalizer detects the planted effect. {lk('FIXTURE_EXPECTATIONS.json')}.

Two fixture-construction logic repairs were conservatively charged, both before the first full-scan row: random flanks extended the purported35 window to39 (both independent detectors agreed); the initial REPAIRED fixture gave no corner advantage over K0. Explicit inconsistent boundaries and an actual corner advantage corrected those fixtures; all controls reran. One metadata-only no-value precheck used id instead of the public-book schema's book field and was corrected before regeneration. No saved cohort or scientific result was changed. No subsequent wrong-value repair occurred. {lk('REPAIRS.json')}. New presentation-only wrappers are **LATE_DESCRIPTIVE**, with no verdict/selection input: {lk('PRESENTATION_SCOPE.json')}.

Trial order is frozen by SHA256 of canonical[746000000,cohort,trial], with its file hash in {lk('FROZEN_ORDER.json')}. Timing64 complete balanced blocks per archive measured {timing['cohorts']['661']['seconds']:.3f}s/320 packets and {timing['cohorts']['644']['seconds']:.3f}s/448 packets; full forecast {timing['forecast_seconds']:.3f}s. This sized the run and was never a stop gate. All primary rows fit, with no prefix cut. {lk('TIMING.json')}.

## Full recount and audit

Recounted **45,056 rows from661 and16,384 rows from644**, preserving source/key/block joins and EN/FI metadata. These are16,384 and4096 source blocks respectively, with paired arms, not61,440 independent observations. Field-by-field canonical comparisons cover R,J,M,S2,E8, all floor/joint/corner fields and occupancies;661 additionally has component/passage histograms and explicit point/E fields. For644, point is compared with archived repeat_point and E with archived group_corner AND repeat_point. Its rows do not contain a component histogram: the histogram is newly rebuilt and UF/BFS checked, rather than falsely claimed as a comparison against a nonexistent archived field. {lk('DISCREPANCIES.json')}, {lk('644_DERIVED_EVENT_COMPARISON.json')}.

All661 aggregate event counts/intervals, R/J/M/S2/E8 central bands and pooled histograms agree canonically, pooled and by language;644 event counts and bands are checked too. The point is taken only from the committed passage_only receipt during this stage and matches **T=(363,111,252)**. The frozen pooled E contrast is {paired_text(ps)}. Delayed-arm repair eligibility is independently recomputed with661's historical denominator rule, without retuning. {lk('REPLICATION.json')}, {lk('RECOUNT_661.md')}, {lk('RECOUNT_644.md')}.

Independent direct physical encode/decode passes all **43 archived E carriers**, {aud['physical_characters']:,} characters. Slow Python passage rediscovery and both graph algorithms pass **{aud['slow_completed']} packets**, including all43, with declared IDs and arm/language coverage. True regeneration passes **40 distinct existing blocks**,20 per archive and10 EN/10 FI within each, **{sum(c['packets'] for c in seed['cohorts'])} full packet objects** and independently rescored rows. No new seeds/nulls were introduced. {lk('AUDIT_IDS.json')}, {lk('AUDIT_PHYSICAL_SLOW.json')}, {lk('SEED_REPLAY.json')}.

All six reader-side jobs/packets/rows hashes match the two committed manifests; both large packet files were streamed in place without copying. They are rechecked after the primary table rebuild. {lk('INPUT_HASHES.json')}.

## Post hoc band split

The supplied band split, its thresholds45/66/95, the five L values and class-size statistics are post hoc. All661/644 counts were exposed before freezing, so this does not create fresh confirmatory evidence. A bounded search of relevant committed repeat-map/R63/band notes found no prior matching banded/common-band table for these cohorts;741 already published its analogous table on a different cohort. No744/745 notes/results were used. {lk('BAND_NOVELTY_CHECK.json')}.

Archived661 corners split as <45 /45–66 /67–95: **R63 {row('R_6_3','group_corner',('below45','45to66','67to95'))}; K0 {row('K0','group_corner',('below45','45to66','67to95'))}**. The below45 cell is necessarily zero because of the actual archived lower bound. Archived E splits are R63 {row('R_6_3','E',('below45','45to66','67to95'))}, K0 {row('K0','E',('below45','45to66','67to95'))}. The inferred scalar/floor corner splits <45 /45–66 as **R63 {row('R_6_3','context_corner',('below45','45to66'))}; K0 {row('K0','context_corner',('below45','45to66'))}**. All five arms, both languages, exact event intervals, bin-conditional intervals and per-bin paired K0 tests are in {lk('BAND_SPLIT.json')} and {lk('BAND_SPLIT.md')}.

{chr(10).join(definitions)}

The labels use the same frozen one-sided exactp<.01 rule. Six favorable discordances can only givep=1/64; seven can give1/128. Necessary-test cap2^(-n) and fixed-marginal independent-plugin/maximally nested paired tables were saved **before** reading the test tables at actual and both-in-band n, pooled and by language. Tiny IEEE underflow outputs are explicitly marked; the exact exponent is retained. A report-only arbitrary-integer evaluation supplies exact reduced rational tails and45-digit decimal presentations, with identical decisions; numeric float0 is never called exact zero. These are reachability caps, not80% power guarantees or an assumption of independent roles. {lk('NECESSARY_TEST_CAPS.json')}, {lk('EXACT_PRIMARY_TAILS.json')}, {lk('BAND_TESTS.md')}.

On644, original-in/null-out blocks send **{g['directions']['null_below45']} nulls below45** and **{g['directions']['null_above95']} above95**. The original/null both-in-band cell has n={g['in,in']['n']}, with archived corner discordances {g['in,in']['wins']}:{g['in,in']['losses']}. A null below45 cannot reach the archived corner because45 is a real predicate. For the separately inferred≤66 corner, low S2 alone helps but b and floors still matter: below-band nulls have b-pass {ctx['null_below_band']['b_pass']['count']}/{ctx['null_below_band']['b_pass']['n']}, five-floor passes {ctx['null_below_band']['joint']['count']}, and their conjunction produces {ctx['null_below_band']['context_corner']['count']} context corners. These are descriptive cross-tabs, not causal effects. {lk('NULL_BAND_CROSS_644.json')}, {lk('NULL_BAND_CROSS_644.md')}.

**K0 own-null is unavailable:**644 jobs explicitly set null=false for K0 and contain no K0_NULL rows. Creating one would be a forbidden new draw. This genuine missing-data subcomparison is not replaced by another arm's null. The R63 label is evaluable using its actual4096 own nulls. The supplemental archived-row-only IRREG_R6_3, WF11 and pair-action tables all completed, in {extra['seconds']:.3f}s; none was skipped. Each role has512 common original/null blocks. Their original-in/null-below counts are311,254,293 CAGE and326 HINGE, with no corresponding above95 exit. Both-in-band original:null discordances are1:0 on26 IRREG blocks,0:1 on14 WF11 blocks,0:4 on41 CAGE blocks and1:6 on38 HINGE blocks. These are report-only inherited fields/reductions, not an independent recount or passing control credit for the parent studies. {lk('EXTRA_ARCHIVED_BAND_CROSS.json')}. Every primary band contrast has2000 whole-paired-block resamples, pooled/by language, carrying the paired roles together. {lk('BAND_BOOTSTRAP.json')}.

## Report-only detector sensitivity

After controls and recounts, the standard JSON loader opened the raw Eye file **once**, dropped c0 and ran the independent deterministic detector; no raw hash/body dump, language scoring or fitted key. T24 first matched exactly. There is no unexamined Eye prediction or holdout claim. All later use is the receipt. {lk('EYE_ACCESS_DECLARATION.json')}, {lk('EYE_L_RECEIPT.json')}.

|L|T.R|T.J|T.M|Nontrivial component histogram|
|---:|---:|---:|---:|---|
{chr(10).join(tlines)}

**{sens['label']}**, broken L={sens['broken_L']}. All **{sens['blocks_completed']}** complete common K0/R63/R80 blocks fit the frozen order, with language counts{sens['languages']}. The rule requires Eye J above R63q97.5 and inside K0 central95 at every L marginally. Full R/J/M medians/central95, placements and the same summaries within each packet's fixed L24 archived corner are reported; no L-specific corner reselection. {lk('SENSITIVITY.json')}, {lk('SENSITIVITY_TABLES.md')}. This is report-only and changes no scoreboard automatically.

|L|Eye J|K0 J q97.5|R63 J q97.5|
|---:|---:|---:|---:|
{chr(10).join(jlines)}

Every L retains Eye J above the R63 upper band. Failures24/25/26 come from Eye J exceeding K0's upper band in this frozen512-block subset; at24 the gap is only2 classes. The finite-subset endpoint matters: this is not a disagreement with the full16,384-row recount or a claim that R63 begins fitting at another L.

## Report-only per-packet class-size census

Eye has2:41,3:17,4:35,5:18, **mean363/111=3.27027027**, maximum5. This is one observation, not an estimated rate. The table gives each661 arm's marginal maximum≤5 event, exact95 interval, median per-packet mean class size and central95 band. Empty maps have undefined R/J and are counted separately; maximum≤5 itself includes empty maps. The joint J≥111 event prevents mistaking empty graphs for an Eye-like class census.

|Arm|Maximum≤5 count|n|Exact95 interval|Median per-packet mean size|Central95|Empty maps|Maximum≤5 AND J≥111 count|
|---|---:|---:|---|---:|---|---:|---:|
{chr(10).join(headlines)}

**{corner_small} of {corner_total} archived661 corner rows have maximum class≤5**, including0 of all43 E carriers. These are paired arm rows, not{corner_total} independent source blocks. Per-arm zero-event upper95 bounds are0.7704% K0,0.1212% R63,1.5641% R80,0.3585% R62 and0.5483% R43; zero is a bound, not a population-zero rate. This posthoc conditional class-size gap receives no automatic weight or family exclusion.

For every arm/language and for corners/E separately, {lk('CLASS_SIZE_CENSUS.json')} gives median counts at sizes2..9 and10+, median classes>5, mean-size median/central95 and exact distribution-free median confidence intervals, and both maximum≤5 event intervals. The644 own nulls and other saved references are included. Zero observations are upper confidence bounds, not population-zero rates. {lk('CLASS_SIZE_TABLES.md')}. These conditional source/key/detector distributions do not establish a causal source property; the keep-the-source nulls share the planted source and much protected structure. Their draws are feasibility-conditioned and have no certified mixing claim.

## Validation, scope and unbuilt ideas

All primary tables/finalizers were rebuilt from serialized owned rows in a fresh empty directory with canonical JSON and Markdown agreement. This includes2000-draw block-resample contrasts, class census, sensitivity placements and both band conventions. All frozen measurement/control files remain byte-identical. The first compiler invocation did not explicitly pin its compiler-managed transient TMPDIR, so that initial transient-file containment is not certified; subsequent entry points and reproduction pin owned temporary/cache paths. This administrative scope limitation changes no measurement. {lk('SCOPE_LIMITS.json')}; {lk('EMPTY_REBUILD.json')}; reproduction {lk('REPRODUCE.md')}; ignored bulk hashes/sizes {lk('GENERATED_MANIFEST.json')}.

The lead alone applies any frozen scoreboard update after review. The replication result does not reverse661. A K0_EDGE_LOST or CROSSING_ONLY label must be read with its exact definition; the supplied≤66 premise is not the gate that generated661/644/632's archived corner edge. No recovery gate was run or changed; the98%-plus-proven-equivalence rule remains intact. No private fixture/historical answer, game/save/login, contact/external research post, installation, unrelated process, system/power setting or power/event log was used.

Unbuilt ideas, ranked by cheapness times plausibility:

1. Audit the committed corner-definition lineage and identify exactly which gate each existing Context scoreboard row refers to; use only committed code/protocols and repair no historical receipt.
2. On existing synthetic packets, census true plaintext equality-component sizes before encryption and compare to detector-derived sizes, conditioning on J rather than declaring a causal explanation.
3. Extend the frozen L22..26 comparison to all4096 already available common blocks and quantify endpoint variability using the saved Eye L receipt; no new Eye read, cohort or key search.

NEXT: Audit the committed corner-definition lineage and resolve which gate the Context scoreboard intends.
'''
 (ROOT/'notes/REPEAT_MAP_INSTRUMENT_REDTEAM_20261030.md').write_text(text)
 pending=f'''# Step746 — lane3 handoff

The independent instrument recounted all61,440 saved rows with {rep['discrepancies']} discrepancies and replication label {rep['label']}; no readable unknown text appeared. The task conflates the archived45–95 floor/occupancy corner with the older b/≤66 scalar corner, so both band labels, the detector sensitivity and the class census are explicitly separated for lead review.

|Tier|ID|Idea / scope|Result|Evidence / limits|
|---|---|---|---|---|
|1|746.1|Independent661/644 repeat-map instrument; existing saved cohorts only|{rep['label']}; {rep['discrepancies']} discrepancies; all43E physical, {aud['slow_completed']} slow audits,40 seed blocks|notes/REPEAT_MAP_INSTRUMENT_REDTEAM_20261030.md; exposed-data instrument check, no new evidence|
|1|746.2|Posthoc S2-band split, both explicit corner conventions|Archived: {band['conventions']['group_corner']['label']}; inferred scalar/floors: {band['conventions']['banded_context_corner']['label']}|Definition conflict requires lead review; no automatic weights applied; K0 own-null absent644|
|1|746.3|Independent detector minima22..26 on published bodies and512 existing common blocks|{sens['label']}; broken L={sens['broken_L']}|One authorized raw read, no fit; report-only, no automatic scoreboard change|
|1|746.4|Per-packet class-size census, five arms plus644nulls|Eye mean3.27027/max5 compared with full marginal/corner/E distributions|Exact event and median intervals; empty maps explicit; no causal claim or key-bit reduction|

NEXT: Audit the committed corner-definition lineage and resolve which gate the Context scoreboard intends.
'''
 (ROOT/'notes/pending/step746_IDEAS_ROWS.md').write_text(pending);clock('delivery_report_checkpoint',True)
if __name__=='__main__':main()
