"""Delivery renderer. Reads sealed summaries only; never opens Eye input."""
from study import *
import csv,io
from counters import NAMES

NEXT='Freeze and test a joint, opportunity-aware discriminator on fresh synthetic packets, separating literal-context availability from continuation consistency.'
def f(x):return f'{x:.6g}'
def main():
 clock('Report assembly before delivery');p=load('PILOT.json');ref=load('REFERENCE_TABLES.json');ra=load('REFERENCE_AUC.json');e=load('EYE_RESULT.json');z=e['full'];which=p['qualifying']
 simple={'AC6':'Mean return association at lags1–6','SHORT_RUN':'Share of runs2–12 among runs1–12','GAP_CV2':'Squared coefficient of variation of inter-return gaps','HAZARD_3_MINUS_1':'Resumption hazard after3 versus1 zeros','EW_CONTRAST':'Cross E/W minus same-side return rate','AC4_EXCESS':'Lag4 association excess over lags2,3,5,6','PATTERN3':'Return association with prior-three equality pattern','CONTEXT3':'Consistency after repeated literal three-symbol context'}
 def best(tab):return max(((v['AUC'],k) for k,v in tab.items() if any(a in ['K0','LF4'] for a in k.split(' / '))),key=lambda q:q[0])
 lines=['# Out-of-card discriminators — October 29, 2026','', '**No readable text appeared or was sought. The frozen marginal rule returns `'+z['verdict']+'`. It selects no family: different statistics support incompatible marginal comparisons. K0 alone contains all five Eye values in its empirical central95 intervals; LF4 is outside none of its empirical central99 intervals.**','',
 '## Scope and chronology','',
 'Owner/orchestrator step312, lane2. Start **2026-10-29T21:01:24Z**; cap14,400 charged seconds. UTC elapsed is conservatively charged as awake on the never-sleep Mac. Theory sealed before any simulation; pilot and reference streams closed before analysis; finalizer and reference tables sealed at21:10:49UTC; the sole Eye read/evaluation finished at21:10:52UTC, **568.207 charged seconds**. Delivery remains inside the same cap. Each stage has a before/checkpoint record in [CLOCK.jsonl](../results/out_of_card_discriminators_20261029/CLOCK.jsonl).',
 '',
 'One serial compute worker; numerical pools1 and Node single-threaded/pool1. The nice+10 request was denied by the sandbox (`Operation not permitted`); work used inherited priority, without a settings change. No subagents, detached helpers or other-process intervention. All writes are in this clone, in the new owned task files and ignored generated subtree. Shared ledgers, README, AGENTS, research-map and other pending files are untouched.',
 '',
 'Published271/295 factories and their nine authenticated public books were read in lane1, without writes. All main arms retain271’s A+BE3 source, lengths, c1 framing and opening tree. K0 and LF4 share the exact TC8 action/deck/read arrays. TB3 uses TC16; FA16/SR12 are the published finite-history encoders. The sixth arm, **TB3-S90**, uses the identical TB3 key and BE3 edit law, changing the previously published optional motif-copy membership from.6 to.9 through a scoped source adapter. This is an existing source setting, selected before simulation, with no Eye-dependent replacement or conditioning. Source and key hashes are retained per packet.',
 '',
 'No result paths of steps304/305/306/307/309 were read or written. No private fixture, historical Eye answer, game/save/login, download/install, external contact/research post, power/event log or persistent settings access occurred. Git transports the authorized repository commits only. All-nine lengths, opening tree, fingerprint summaries and published long-return findings were already exposed. These are held-out statistics, **not held-out ciphertext**. No key/source fitting, cipher SIGNAL, Tier2 promotion or recovery-gate credit is claimed.',
 '',
 '## Stage1: frozen theory and eight candidates','',
 'For each pair, d is the first differing ciphertext position. Its return string covers d+1 through the last overlapping position, rather than only the card’s first32. Each nine-message packet is one sample. Relabeling-invariant equality quantities alone are used. Full definitions, every arm’s directional hypothesis, zero-denominator conventions and pre-draw seal are in [CANDIDATES.json](../results/out_of_card_discriminators_20261029/CANDIDATES.json), [theory.md](../results/out_of_card_discriminators_20261029/theory.md) and [THEORY_SEAL.json](../results/out_of_card_discriminators_20261029/THEORY_SEAL.json).',
 '',
 'Persistent deck mismatch can survive common continuation indefinitely. LF4 forgets its reader history after three common **decoded** letters, while FA16/SR12 can forget the emission-map history after16/12 letters. This suggests burstier returns for the latter arms. It supplies no necessary ciphertext three-zero refractory period, lag4 peak or deterministic ciphertext three-context rule. The reader proxies were explicitly weak hypotheses, and all three failed pilot power. Predictions are conditional on source/key priors, not universal family inequalities.',
 '',
 '|Candidate|Definition summary|Best eligible pilot AUC (pair)|Qualified?|','|---|---|---|---|']
 for s in ALL:
  b,k=best(p['AUC'][s]);lines.append(f'|{s}|{simple[s]}|{b:.6f} ({k})|'+('yes' if s in which else 'no: power')+'|')
 lines += ['',
 '## Stage2: fresh matched pilot','',
 'Namespace312000000;16 matched groups,8EN/8FI, six arms each: **96 packets**. AUC is the orientation-free Mann–Whitney probability over all256 cross-packet comparisons, with half credit for ties. It is descriptive, not a p-value or a paired-effect significance test. A candidate needs AUC≥.80 for a pair involving K0 or LF4. The predeclared correlation gate uses **absolute pooled Spearman across all96 packets** with E8/S2/b; none exceeds.7. No candidates were added after the pilot.',
 '',
 '|Candidate|rho(E8)|rho(S2)|rho(b)|','|---|---:|---:|---:|']
 for s in ALL:
  c=p['correlations'][s]['pooled'];lines.append(f'|{s}|{c["E8"]:.4f}|{c["S2"]:.4f}|{c["b"]:.4f}|')
 lines += ['',
 'Pooled decorrelation does not imply independence from the card within every arm. Two descriptive within-arm correlations exceed.7: GAP_CV2 versus S2 in K0=.853569; CONTEXT3 versus b in FA16=.825577. They do not change the frozen pooled gate and limit any claim of complete card independence. Full15-pair tables for every candidate are in [PILOT.json](../results/out_of_card_discriminators_20261029/PILOT.json) and [AUC_TABLE.csv](../results/out_of_card_discriminators_20261029/AUC_TABLE.csv).',
 '',
 'A reporting-only KeyError occurred after all96 packets and their independent roundtrips were sealed: card fields had been omitted from rows when physical checking was enabled. Before viewing correlations/AUC/selection, that exporter was corrected and analysis resumed on the same immutable packets. No scientific setting changed; the original code hash/archive and effective pins are recorded in REPORTING_CORRECTION.json and EFFECTIVE_PILOT_CODE_SEAL.json.',
 '',
 '## Stage3: independent reference distributions','',
 'Namespace312100000;64 fresh matched groups,32EN/32FI, **384 packets**. Every packet independently scatter/location-decodes and re-encrypts, covering394,368 characters. The pilot adds98,592 characters. Two independent JS/Python counters have **zero integer sufficient-count disagreements** across all original480 packets. Maximum floating evaluation difference is5.55e-17, from arithmetic summation; no integer count differs. Every reference omission also has independent dual counters: **3,456 dropped packets**, zero count disagreements.',
 '',
 '|Qualifying statistic|Best eligible reference AUC (pair)|','|---|---|']
 for s in which:
  b,k=best(ra[s]);lines.append(f'|{s}|{b:.6f} ({k})|')
 lines += ['',
 'The E/W pilot separation does **not** replicate at.80 (reference best.660278). This was not used to reselect the menu. Fresh K0-versus-LF4 AC6 AUC=.809082 is descriptive; the selected best pilot pair for that statistic was LF4-versus-SR12.',
 '',
 '## Stage4: sealed comparison and rehearsal','',
 'The complete finalizer was exercised on a synthetic packet through the same JSON input reader, all six arm comparisons,15 pairwise ratios, nine omitted-message analyses, output reload and all three verdict branches. The exact reference arrays, central95/99 intervals, rank-bin cutpoints, protocol and code were sealed in [FINAL_SEAL.json](../results/out_of_card_discriminators_20261029/FINAL_SEAL.json) before target access. The nominal central95 endpoints are order statistics2/63 of64; central99 endpoints are min/max. Intervals are inclusive.',
 '',
 'Eye percentile is100·(less+.5·equal+.5)/65. Seven pooled octile cutpoints define eight rank bins; each arm-bin mass is(count+1)/72. The arm score is the geometric mean of the five masses, and reported pairwise ratios divide these scores. These are **descriptive composite likelihood ratios**, not a joint sampling likelihood, posterior or calibrated evidence strength; statistics are dependent and ties can make bins uneven.',
 '',
 'The literal frozen verdict rule forms a marginal witness whenever the Eye is inside one arm’s central95 and outside another arm’s central99 on the same statistic. It lists **every** arm with any witness, even if other statistics contradict it. If there is no witness and LF4 is outside99 it reports DISFAVOURS LF4; otherwise NOT DISCRIMINATING. Thus marginal witnesses need not identify a joint winner. No post-Eye rule change was made. [FINAL_PROTOCOL.json](../results/out_of_card_discriminators_20261029/FINAL_PROTOCOL.json) retains the exact specification.',
 '',
 '**Finite tail limitation:**64 reference packets do not establish a99% predictive region. Outside min/max has two-sided rank resolution2/65≈3.08%, not1%; the smoothed percentile range is.769–99.231. The nominal99 witness is exploratory, has no.01 interpretation, and is not corrected for the five-statistic menu. The empirical central95 region likewise is not a guaranteed95% predictive region.',
 '',
 '## Stage5: sole Eye result','',
 'An exclusive access lock preceded one raw input read. Only c0 was removed from each of the nine bodies. No model, key, source, threshold or statistic was fitted or modified. Full and same-message-omission results were computed once by the sealed finalizer; subsequent validation/reporting only reloads saved statistics.',
 '',
 '|Statistic|Eye value|','|---|---:|']
 for s in which:lines.append(f'|{s}|{z["values"][s]:.9g}|')
 lines += ['', '|Arm|AC6 percentile|Short-run percentile|Gap-CV² percentile|E/W percentile|Context3 percentile|','|---|---:|---:|---:|---:|---:|']
 for a in ARMS:lines.append('|'+a+'|'+'|'.join(f'{z["per_arm"][a][s]["percentile"]:.2f}' for s in which)+'|')
 lines += ['',
 '**Crucial context caveat:** the Eye has **zero qualifying repeated literal three-symbol contexts**. CONTEXT3=.5 is exactly its frozen zero-opportunity default, not an observed50% following-label consistency. All FA16/SR12 references are above this value; the persistent-arm empirical medians are also.5, often reflecting absent opportunities. This endpoint combines context availability and continuation consistency and cannot distinguish those mechanisms separately. The result supports a scoped synthetic contrast, not a conditional-probability estimate for the Eye.',
 '',
 'The actual witnesses are: CONTEXT3 favours each persistent arm over FA16/SR12; AC6 favours K0/FA16/SR12 over TB3-S90. These opposing witnesses produce the all-six verdict. LF4 and TB3 exceed their central95 AC6 intervals but remain inside99. TB3-S90 exceeds its entire AC6 reference range. K0 alone is inside all five95 intervals. **There is no unique favoured family and no frozen LF4 disfavor verdict.**',
 '',
 '|Pair|Rank composite likelihood ratio (first / second)|','|---|---:|']
 for k,v in z['pairwise_rank_composite_likelihood_ratios'].items():lines.append(f'|{k}|{v:.6f}|')
 lines += ['',
 'These ratios are small and disagree with treating K0’s interval compatibility as a decisive ranking; K0/LF4=1.149, K0/FA16=.900 and K0/SR12=.866. No selected interpretation overrides the sealed rule.',
 '',
 '## Leave-one-message-out sensitivity','',
 'Each omission is compared with reference packets omitting that **same** message, retaining original E/W identities and opening masks. These nine analyses are dependent and descriptive.',
 '',
 '|Omitted body|Frozen marginal verdict|Arms inside all95 intervals|LF4 outside99|','|---|---|---|---|']
 for n,q in e['leave_one_message_out'].items():
  verdict='FAVOURS persistent four' if len(q['favoured'])==4 else 'FAVOURS all six' if len(q['favoured'])==6 else q['verdict']
  lines.append(f'|{n}|{verdict}|{", ".join(q["all_statistics_inside95"]) or "none"}|{", ".join(q["LF4_outside99"]) or "none"}|')
 lines += ['',
 '“Persistent four” means K0/LF4/TB3/TB3-S90. Removing E1 or W1 removes the finite-memory AC6 witnesses. Removing E2 or E4 leaves no arm inside all95 intervals; LF4 then lies outside99 on AC6 or E/W respectively. This sensitivity prevents a robust joint family conclusion.',
 '',
 '## Verification, deviations and delivery','',
 'A clean non-destructive replay regenerated all480 synthetic packet bytes exactly, independently roundtripped them again and reproduced the complete synthetic stand-in finalizer output; no Eye input was used. A separate SciPy audit verifies195 AUC entries and168 Spearman entries; saved scalar comparison arithmetic has300 rank/interval/mass checks. All final-seal pins remain unchanged. All helper processes have finished.',
 '',
 'The books-only preflight missed one lazy code dependency, marathon7_encoders_20261029.cjs. Its exact hash was recorded in both closed runtime IO streams **before their analyses**, with identical bytes, and was indirectly sealed through their IO digests before the Eye run. RUNTIME_CLOSURE_SUPPLEMENT.json documents the closure correction; no input substitution occurred. The mandatory narrow ledger/map duplicate-term search was performed at closeout, rather than before simulation; it found no exact matching entry. Prior scientific overlap came from the task’s supplied scope and the271/295 notes/factories. This timing deviation is retained explicitly.',
 '',
 'Compact [receipts and reproduction instructions](../results/out_of_card_discriminators_20261029/REPRODUCE.md) retain all settings, tables, checks and generated manifests. Tier1 handoff is notes/pending/step312_IDEAS_ROWS.md. Lane1 owns integration; no map build was run. No statistical finding is a readable decryption or a model-family exclusion.',
 '', 'NEXT: '+NEXT,'']
 (ROOT/'notes/OUT_OF_CARD_DISCRIMINATORS_20261029.md').write_text('\n'.join(lines))
 # All pairwise AUCs remain available in a compact rectangular table.
 with (O/'AUC_TABLE.csv').open('w',newline='') as fcsv:
  w=csv.writer(fcsv);w.writerow(['stage','statistic','arm_a','arm_b','AUC','directional_AUC'])
  for stage,source in [('pilot',p['AUC']),('reference',ra)]:
   for s,tab in source.items():
    for k,v in tab.items():w.writerow([stage,s,*k.split(' / '),v['AUC'],v['directional']])
 summary='We tested eight new ciphertext measurements on fresh synthetic messages and carried five through a sealed comparison with the nine Eye bodies. The measurements gave conflicting support across all six models, produced no readable text, and did not select a family.'
 pending='\n'.join(['# Step 312 Tier 1 handoff','',summary,'','|ID|Tier|Hypothesis / expected observation / test|Result|Numerical scope|','|---|---|---|---|---|','|312-OOC|1|Previously untuned return timing and literal context statistics separate persistent TC8/LF4/TC16 from finite-history FA16/SR12 and a frozen source-heavy TC16 arm; freeze8 candidates, pilot power/card-correlation filter, fresh64-group reference, one sealed Eye evaluation.|UNCLEAR: frozen marginal rule FAVOURS all six; no family selected, no readable text, no LF4 outside99 in full packet, no SIGNAL/gate credit.|Pilot96/ref384 packets;5/8 qualify (best AUC .949/.805/.871/.871/1.000);480 independent physical roundtrips/492,960 characters;0 dual count disagreements;3,456 same-message-omission checks. K0 alone inside all five empirical95 intervals; nominal99 ranges are min/max, not calibrated99% regions. Context statistic has0 Eye opportunities and returns frozen.5; E/W power weakens to.660 in reference.|','','Report: [OUT_OF_CARD_DISCRIMINATORS_20261029.md](../OUT_OF_CARD_DISCRIMINATORS_20261029.md). Compact receipts: [REPRODUCE.md](../../results/out_of_card_discriminators_20261029/REPRODUCE.md).','', 'NEXT: '+NEXT,''])
 (ROOT/'notes/pending/step312_IDEAS_ROWS.md').write_text(pending)
 replay=json.loads((G/'replay_delivery/REPLAY.json').read_text());save('CLEAN_REPLAY.json',replay)
 save('ACCESS_SCOPE.json',dict(owned=['results/out_of_card_discriminators_20261029/','notes/OUT_OF_CARD_DISCRIMINATORS_20261029.md','notes/pending/step312_IDEAS_ROWS.md'],scientific_inputs=load('INPUTS.json'),lazy_runtime_dependency=load('RUNTIME_CLOSURE_SUPPLEMENT.json'),prior_notes=['notes/MARATHON19_COVARIANT_FORGETTING_20261029.md','notes/MARATHON18_LATE_RESYNC_20261029.md'],eye_input='data/derived/messages.json, Stage5 once only',excluded_step_result_paths=[304,305,306,307,309],private_fixture_reads=0,scratch_recursive_searches=0,shared_file_edits=0,ledger_map_term_check='Closeout-only exact-path rg; no matches; timing deviation disclosed in report',priority='nice+10 denied by sandbox; serial inherited priority',no_model_fit=True))
 clock('Report assembly checkpoint')
if __name__=='__main__':main()
