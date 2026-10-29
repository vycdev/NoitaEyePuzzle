"""Compact tables/report/manifest from the sealed outputs; no fresh draws."""
from common import *
import csv,subprocess
def fmt(x):
 if x is None:return 'undefined'
 return str(int(x)) if float(x).is_integer() else f'{x:.3f}'
def di(z):return fmt(z['median'])+' ['+', '.join(fmt(x) for x in z['central95'])+']'
def main():
 clock('Closeout before compact export')
 p=read('PROTOCOL.json');g=read('GRID.json');a=read('INDEPENDENT_AUDIT.json');pilot=read('GRID_PILOT.json');decision=read('DECISION.json')
 columns=['id','e','L','d','status','n','S2_median','S2_lo','S2_hi','E8_median','E8_lo','E8_hi','b_median','C6_median','repeat_positions_median','repeat_classes_median','plaintext_X2_median','bin1_median','bin2_median','bin3_median','bin4_median','passages','extras','max_offsets','closures','noncommuting','triangle_agreements','doubles','feasible','law_within20','law_bins_within20']
 table=[];bin_table=[];plausibility=[];export=[]
 for c in p['cells']:
  z=g['cells'].get(str(c['id']));prefix=f"|{c['id']}|{c['e']}|{c['L']}|{c['d']}|"
  row={k:c[k] for k in ['id','e','L','d','status']}
  if not z:
   table.append(prefix+'IMPOSSIBLE|—|—|—|—|');export.append(row);continue
  row.update(n=16,S2_median=z['S2']['median'],S2_lo=z['S2']['central95'][0],S2_hi=z['S2']['central95'][1],E8_median=z['E8']['median'],E8_lo=z['E8']['central95'][0],E8_hi=z['E8']['central95'][1],b_median=z['b']['median'],C6_median=z['C6']['median'],repeat_positions_median=z['repeat_positions']['median'],repeat_classes_median=z['repeat_classes']['median'],plaintext_X2_median=z['plaintext_X2']['median'],doubles=z['doubles'],feasible=z['feasible'],law_within20=z['law']['S2_within20'],law_bins_within20=sum(z['law']['bin_within20']))
  row.update({k:v['hits'] for k,v in z['structure'].items()});row.update({'bin'+str(k+1)+'_median':b['median'] for k,b in enumerate(z['bins'])});export.append(row)
  table.append(prefix+di(z['S2'])+'|'+di(z['E8'])+'|'+fmt(z['b']['median'])+'|'+fmt(z['C6']['median'])+'|'+('PASS' if z['feasible'] else 'fail')+'|')
  bin_table.append('|'+str(c['id'])+'|'+' / '.join(di(b) for b in z['bins'])+'|'+' / '.join(str(v['hits']) for v in z['structure'].values())+'|0|')
  plausibility.append('|'+str(c['id'])+'|'+di(z['repeat_positions'])+'|'+di(z['repeat_classes'])+'|'+di(z['plaintext_X2'])+'|')
 with (OUT/'GRID.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=columns);w.writeheader();w.writerows(export)
 held=read('HELDOUT.json');lawtable=[]
 for name,z in held['cells'].items():lawtable.append(f"|{name}|{fmt(z['observed_S2']['median'])}|{fmt(z['predicted_S2']['median'])}|"+' / '.join(fmt(b['median']) for b in z['observed_bins'])+'|4/4 exact|')
 pc=pilot['positive_control'];envelope=g['envelope'];best=envelope['packet_max'];source='results/source_agreement_inversion_20261029/'
 report=f'''# Source-agreement inversion — October 29, 2026

**INFEASIBLE: no tested valid cell meets the frozen feasibility rule. No readable Eye text appeared or was sought.** This is a synthetic supplied-key/source experiment, not decryption or an Eye fit. The source grid retained concentration and the six structure floors but did not supply both the requested total returns and late onset. Its prescribed drift positive control also failed, so there is no Stage3 power selection or fresh efficacy pilot.

The literal reader-weighted law matches **9/9 saved held-out cells and 28/28 fresh grid cells**, including **36/36 and112/112 bin medians**. These are exact conditional replay identities: each letter has one keyed reader site. They are not a successful source-only forecasting model and cannot extrapolate a reachable maximum from an unknown future discrepancy.

## Scope, timing and seals

Owner/orchestrator step252, lane1, namespace252000000, one serial worker and numerical/Node pools1. Start **2026-10-29T18:39:18Z**; hard cap12,600 measured-awake seconds. UTC elapsed is conservatively charged as awake on the owner-described never-sleep Mac. [CLOCK](../{source}CLOCK.jsonl) records the before/after checkpoints. The completed scientific replay/audit checkpoint was555.258 seconds; closeout remains within the same cap.

No Eye data file, Eye hash, unknown-key fit, private fixture, game/save/login, installation/download, external research post/contact, unrelated-process action, power/event log or system setting was used. No direct research read or edit of the listed running-step outputs occurred. Authorized Git integration transports other lanes' commits without inspecting their research output contents. All task bulk/cache storage is under this task's ignored generated directory. AGENTS.md and the98%-plus-proven-equivalence recovery gate remain unchanged; no gate credit, new cipher SIGNAL, family exclusion or Tier2 promotion is claimed.

The law was sealed before held-out aggregation, SHA256 `{sha((OUT/'LAW_FREEZE.json').read_bytes())}`. Corrected grid protocol SHA256 `{sha((OUT/'PROTOCOL.json').read_bytes())}` preceded every analyzed fresh draw. [INPUT_CLOSURE](../{source}INPUT_CLOSURE.json) pins the nine public EN/FI books and exact implementation dependencies; every corrected runtime read was inside it. [PROTOCOL](../{source}PROTOCOL.json) freezes source, budgets, seeds, selection, control, feasibility, power and stop rules.

The first112-group runtime batch stopped before scoring: two lazy code imports were absent from the input closure. Its224 emitted packets remain quarantined and excluded. The dependency inventory was corrected before a disjoint replacement pilot in namespace252020000; main252100000 remained untouched. No scientific outcome from the initial batch was inspected or used. Original preparation/code/protocol hashes and the correction are preserved in [PREPARATION_CORRECTION](../{source}PREPARATION_CORRECTION.json). A syntax-check cache created in the task directory was moved to ignored generated storage before the corrected seal.

## Reader-weighted law v2

For pre-emission decks mapping sites to labels, Delta=D_i^-1 D_j. The requested formula is

`P = sum_s pi_i(s) * pi_j(Delta^-1(s))`.

Inspection of the96 S0 study keys establishes that pi_a is a point mass at read[pi[a]], with identity letter permutation when absent. Hence P is exactly0 or1 according to Delta(read_j)=read_i. No coefficients are fitted. The forecast interface uses plaintext and keys only, builds states forward, and never takes stored ciphertext/S2/E8 or equality flags. The same reset and injective readers make the plaintext and ciphertext first-divergence clocks equal. Nevertheless the known plaintext/key states contain the answer, so excluding outcome fields does **not** create independent predictive information. There is no honest nondegenerate bank distribution to infer for these fixed-site letters.

All288 saved held-out packet forecasts were sealed before evaluation. Each of the following cell medians and all per-packet counts/bins/E8 match exactly; held-out cells were already exposed historical diagnostics, not fresh evidence. Thirty-five weighted non-singleton fixtures independently verify the general probability formula.

|Saved cell|Observed S2 median|Law median|Observed four bin medians|Bin match|
|---|---:|---:|---|---|
{chr(10).join(lawtable)}

## Source family and pilot

All nine bodies retain121's natural common template, published opening-sharing tree, historical copied-motif destinations/tokens and BE(3) last-write-wins layer. Only the inherited background edit process changes. The original independent12% uniform-different-letter substitutions are replaced by independent-per-body Markov masks after each body's longest shared opening. A uniform same-book contiguous replacement tape supplies edited letters; a selected letter may equal the template. The extra motif/BE3 layers can overwrite the mask. Thus e refers to latent mask occupancy, not the final fraction of unequal letters. This freezes a specific interpretation of “keep the packet builder,” rather than removing its planted motif layer.

For mutable coordinate k of m, target occupancy is e_k=e*(1+d*k/(m-1)); negative drift halves occupancy by the end. Initialize Bernoulli(e), use exit probability1/L, and enter probability `(e_k-e_previous*(1-1/L))/(1-e_previous)`. This maintains the requested changing marginal exactly and geometric uncensored edit-run mean L. Independent recurrence checks cover24,024 valid transitions, maximum marginal error1.12e-16. Finite/censored runs, overlays and opening conditioning alter realized summaries; all mask diagnostics are in GRID.json.

**Two requested cells are mathematically impossible:** e=.7,L=1 for either drift. Run length1 forbids adjacent edits and cannot sustain70% occupancy; the first two requested marginals already sum above1. Their transition probabilities would exceed1. They are listed explicitly without clipping or invented packets. The other28 cells received4 pilot plus16 fresh main packets each, half EN/FI. The source/key trial groups are shared across cells, so cells and paired baselines are dependent; each cell has16 group observations, not an independently replicated family of448 draws. First8 and other8 are each balanced.

The paired TB3-S0 control uses the same natural template, key, copied motifs and accepted BE3 plan, but retains the original12% substitution source law. Thus this is a post-divergence edit-law contrast, including replacement-letter distribution, rather than a contrast in mask bits alone. BE3 plans are jointly conditioned on preserving the exact opening tree in both arms; no score selects a plan or key.

The frozen positive control compares L12 negative-drift versus zero-drift pilot median late shares, averaged across the five e values. Its five changes were0/0/0/0/0: average **{pc['average_change']:.6f}**, versus sample SD **{pc['cell_to_cell_sd']:.9f}** over the28 pilot cell medians. **CAPABILITY FAIL** for that required response. The unchanged main grid was predeclared descriptive even on this failure. An independent manipulation check confirms changed masks and final plaintext in217/224 main drift pairs (median96.5 mask positions /67 plaintext positions differ); the source intervention was implemented, but its required pilot return response was absent.

## Main grid and frozen feasibility

Required: S2 central95 contains66; E8 central95 contains.227; median E8<=.30; median b>=110.904; zero doubles. No C6 cutoff or extra floor condition was added to this feasibility rule. Central95 uses inverse empirical ranks ceil(.025n),ceil(.975n); at n16 these are the observed min/max, **not confidence intervals**. Medians use the average of the two middle values. S2 bins are lags1–4/5–8/9–16/17–32 after strictly positive first divergence; E8 is the first-eight share. All1152 opportunities are present per packet. Published Eye references are4/11/17/34, total66, E8.227, b110.904 and C632.509.

|ID|e|L|d|S2 median [central95]|E8 median [central95]|b median|C6 median|Feasible|
|---|---:|---:|---:|---|---|---:|---:|---|
{chr(10).join(table)}

**Feasible cells:0/28 valid, with2 impossible definitions.** S2 medians span18–51 and E8 medians.281746–.437879. All28 retain b median>=110.904, all28 pass the six structure frequency floors, and all1120 analyzed pilot/main packets have zero doubles. Cell29 is the only one with E8 median<=.30, but its S2 range[9,42] excludes66. The failure is not repaired by selecting the minimum E8 after seeing this grid. No cell enters selection/confirmation, no power estimate is selected, and no32/48-pair efficacy pilot runs. The frozen power routine is supplied but unexecuted; unrun power/pilot results are unavailable, not zero successes.

The next table gives per-bin medians [central95], then six hit counts in order passages/extras/max offsets/closures/noncommuting/triangle agreements. Each floor needs at least2/16. Bin medians need not sum to the median total.

|ID|Four lag-bin summaries|Six floor counts /16|Doubles|
|---|---|---|---:|
{chr(10).join(bin_table)}

## Plausibility and finite reachable envelope

Repeat maps are passage-only positional equality graphs from the unchanged ciphertext detector, with transitive closure; shared opening edges are not added. They are **conditional inferred equalities**, not recovered plaintext. Compare the supplied Eye363 positions /111 classes. Plaintext Pearson X² uses all876 post-opening letters against a uniform27/30-letter alphabet, including spaces; no Eye plaintext reference or text search is involved. These are diagnostics only and do not change feasibility.

|ID|Repeat-map positions median [central95]|Classes median [central95]|Plaintext X² median [central95]|
|---|---|---|---|
{chr(10).join(plausibility)}

**At cell-median E8<=.227, the sampled envelope is empty:** no tested cell qualifies, so there is no supported cell-level maximum to report (it is not zero). At the individual-packet level,92/448 candidates have E8<=.227. Their observed late-bin maximum is **25**, below the supplied34, at cell19 (e=.5,L1,d=-.5), trial252100012: bins8/0/3/25, S2=36, E8=8/36=.222222, b495.773973, C6330.210046. This selected packet has too few total returns and is not a feasible source law. This is a **finite empirical envelope**, not an upper bound over all TB3 keys or shared-text laws. The singleton reader identity cannot justify interpolation, extrapolation or a universal maximum.

The failure narrows this specific body-relative Markov drift/motif/BE3 family under these source/key draws. It does not prove that late return mass needs a cipher-side mechanism; other shared-text timing/dependence laws remain open, and the requested drift response failed its pilot capability check.

## Verification and reproducibility

Analyzed corrected pilot112 candidate/control groups plus main448 groups emit **1120 packets /1,150,240 characters**. Every packet passes producer encode/decode and independent scatter decode plus physical forward re-encryption, exact lengths/range/tree and zero doubles. The corrected pilot and main each have16 independent scalar recounts; an additional16 main packets pass independent six-floor and positional-graph enumeration, C6 and four-bin checks. Four complete seeds replay both arms exactly (8 packet objects). A clean complete regeneration reproduces all1120 packet bytes and every score object exactly, completing at906.519 charged-awake seconds; its [receipt](../{source}REGENERATION.json) is copied out of ignored storage for review. No helper remains running. Receipts: [pilot](../{source}GRID_PILOT_V2_VERIFICATION.json), [main](../{source}GRID_VERIFICATION.json), [independent audit](../{source}INDEPENDENT_AUDIT.json), [seed replay](../{source}REPLAY.json).

[GRID.csv](../{source}GRID.csv) is the compact30-cell table; [GRID.json](../{source}GRID.json) includes every metric interval, predicted/observed bins and split summaries. The conditional law matches448/448 candidate packets, S2 medians28/28 and four-bin medians112/112, exactly by construction; this is not evidence of predictive power. [REPRODUCE](../{source}REPRODUCE.md) and the generated manifest preserve seeds, inputs and bulk hashes. The lane1 ledger fold preserves finished handoffs and their stops while excluding187,197,231,235,237,241,245,246,247,248; see LEDGER_FOLD.json. No new AGENTS completed section is added.

NEXT: Test a fork-relative delayed-reagreement source law with a verified late-return positive control on fresh TB3 synthetic packets.
'''
 (ROOT/'notes/SOURCE_AGREEMENT_INVERSION_20261029.md').write_text(report)
 files=[]
 for f in sorted(GEN.rglob('*')):
  if f.is_file():files.append(pin(f))
 save('GENERATED_MANIFEST.json',dict(status='SEALED',files=files,quarantine='initial grid_pilot is not analyzed; preserve its files',regenerate='See REPRODUCE.md; public pinned inputs and exact job lists; one serial worker.'))
 clock('Closeout compact export checkpoint')
if __name__=='__main__':main()
