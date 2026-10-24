"""Compact this run's new tables and update the current documentation."""
from pathlib import Path
from datetime import datetime,timezone
import csv,hashlib,json,shutil,time
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/non_prose_search_20261024';GEN=OUT/'generated'
NEXT='Calibrate separate record-grammar thresholds on surviving wrong-key decryptions, including constant-output and structure-preserving controls.'
def load(p):return json.loads((OUT/p).read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,o):
 with (OUT/p).open('x',encoding='utf8',newline='\n') as f:json.dump(o,f,ensure_ascii=True,indent=2);f.write('\n')
def fmt(x):return f'{x:,}'
def main():
 cal=load('CALIBRATION.json');p=load('PROCEDURE_SUMMARY.json');d=load('DICTIONARY_SUMMARY.json');v=load('VERIFICATION.json');rd=load('READING.json');protocol=load('PROTOCOL.json')
 assert p['status']==d['status']=='COMPLETE' and v['source_lock_unchanged'] and rd['all_above_threshold_read']
 rows=load('PROCEDURE_BANK_RESULTS.json');src=OUT/'PROCEDURE_BANK_RESULTS.json';dst=GEN/src.name
 shutil.copyfile(src,dst);assert sha(src)==sha(dst)
 with (OUT/'PROCEDURE_BANK_RESULTS.csv').open('x',encoding='utf8',newline='') as f:
  fields=sorted(set().union(*(r.keys() for r in rows)));w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader()
  for row in rows:
   row=dict(row);row['forced_length_histogram']=json.dumps(row['forced_length_histogram'],separators=(',',':'));w.writerow(row)
 save('ARTIFACT_COMPACTION.json',dict(source=src.name,preserved='generated/'+src.name,sha256=sha(src),bytes=src.stat().st_size,csv='PROCEDURE_BANK_RESULTS.csv',csv_sha256=sha(OUT/'PROCEDURE_BANK_RESULTS.csv'),rows=len(rows)));src.unlink()
 pc=sum(x['configurations'] for x in p['by_alphabet'].values());dc=sum(x['configurations'] for x in d['by_alphabet'].values());trials=9*(pc+dc)
 pred=sum(x.get('predicate_passing_configurations',0) for x in p['by_alphabet'].values())
 wrong=[x for a in cal['heldout_false_positive'].values() for k,x in a.items() if k.startswith('wrong_')]
 wf=sum(x['false_positives'] for x in wrong);wn=sum(x['n'] for x in wrong);we=sum(x['eligible_three'] for x in wrong)
 null=[x for a in cal['heldout_false_positive'].values() for k,x in a.items() if not k.startswith('wrong_')]
 nf=sum(x['false_positives'] for x in null);nn=sum(x['n'] for x in null)
 power=[x for a in cal['heldout_plaintext_power'].values() for x in a.values()];ph=sum(x['detected'] for x in power);pn=sum(x['n'] for x in power)
 enc=[x for a in cal['heldout_encoder_power'].values() for x in a.values()];eh=sum(x['detected'] for x in enc);en=sum(x['n'] for x in enc)
 mp=max(x['max_forced'] for x in p['by_alphabet'].values());md=max(x['max_forced'] for x in d['by_alphabet'].values())
 assert sum(x.get('complete_messages',0) for x in list(p['by_alphabet'].values())+list(d['by_alphabet'].values()))==0
 total=dict(utc=datetime.now(timezone.utc).isoformat(),procedure_configurations=pc,procedure_numerical_decodes=p['unique_numerical_configs'],keyword_configurations=dc,logical_configurations=pc+dc,message_trials=trials,procedure_predicate_passes=pred,wrong_key=dict(n=wn,hits=wf,eligible_three=we,rate=wf/wn,conditional_rate=wf/we),full_length_null=dict(n=nn,hits=nf),plaintext_power=dict(n=pn,detected=ph,power=ph/pn),sampled_encoder_power=dict(n=en,detected=eh,power=eh/en),max_forced_procedure=mp,max_forced_keyword=md,complete_messages=0,above_threshold_candidates=0,next=NEXT,original_key_gate_credit=0)
 save('TOTALS.json',total)
 table=['| Alphabet | Exact order; SPACE shown as ␠ | Procedure configurations | Keyword configurations | Longest forced prefix: procedure / keyword |','| --- | --- | ---: | ---: | ---: |']
 ptable=['| Alphabet | Threshold | Wrong-key alarms / 288 | Periodic | Codewords | Counter | Records |','| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
 for an,A in protocol['alphabets'].items():
  table.append(f"| {an} | {A.replace(' ','␠')} | {fmt(p['by_alphabet'][an]['configurations'])} | {fmt(d['by_alphabet'][an]['configurations'])} | {p['by_alphabet'][an]['max_forced']} / {d['by_alphabet'][an]['max_forced']} |")
  hits=sum(x['false_positives'] for k,x in cal['heldout_false_positive'][an].items() if k.startswith('wrong_'));pw=cal['heldout_plaintext_power'][an];vals=[f"{100*pw[k]['power']:.1f}%" for k in ('periodic','codewords','counter','records')]
  ptable.append(f"| {an} | {cal['training'][an]['threshold']:.6f} | {hits} / 288 | "+' | '.join(vals)+' |')
 report=f"""# Non-prose plaintext search — October 24, 2026

**No structured non-prose plaintext appeared.** All **{fmt(pc)} procedure configurations** and **{fmt(dc)} keyword configurations** finished, totaling **{fmt(trials)} message trials**. There were zero complete messages, zero forced prefixes reaching the 48-symbol scoring minimum, zero above-threshold candidates and zero target decode caps. The longest forced prefixes are {mp}/{md} symbols for procedures/keywords. This closes the stated literal menu only, not non-prose plaintext as a source class.

**Scorer limitation:** the strict threshold has **{wf}/{fmt(wn)} wrong-key packet alarms ({100*wf/wn:.3f}%)**, but only **{we}** wrong-key packets produce three scoreable prefixes. Conditional on those survivors, alarms are **{wf}/{we}**. Thresholds have **zero planted power for both digit-record alphabets**. Low unconditional false-positive rates therefore do not establish useful conditional calibration. These limits were retained without weakening thresholds after seeing the Eyes.

## Authorization and clocks

Owner/orchestrator-authorized Tier 1, start **16:44:40 UTC**, hard deadline **20:14:40 UTC**, baseline **ad98b6e1689a803e7aafbc826b99c7b316062d8e**. One worker used the initially clean checkout, without subagents or concurrent implementation. Two independent target computations ran as child processes with separate outputs. Each stage, bank, variant and decode has its own timeout; absolute UTC guards, an outer watchdog and temporary idle-sleep inhibition supplement these caps. Persistent power settings are unchanged. TIMING receipts record actual wall and CPU time; the full allowance is not claimed as elapsed computation.

[SCOPE](../results/non_prose_search_20261024/SCOPE.json), [protocol](../results/non_prose_search_20261024/PROTOCOL.json), [pre-target source amendment](../results/non_prose_search_20261024/SOURCE_AMENDMENT.json), [calibration](../results/non_prose_search_20261024/CALIBRATION.json), [scorer lock](../results/non_prose_search_20261024/SCORER_LOCK.json), [totals](../results/non_prose_search_20261024/TOTALS.json), [audit](../results/non_prose_search_20261024/VERIFICATION.json).

The lock is dated **17:06:25 UTC**, before first procedure input access at **17:06:46 UTC** and keyword access at **17:08:52 UTC**. Sole target: **data/derived/messages.json**, SHA-256 **b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08**. All nine messages and structural observations were already exposed; there is no blind or fresh ninth-message claim.

No private fixture or historical answer contents were read, hashed or searched. No unknown-key fit, stopped recovery restart, original-key recovery/gate credit/change, game process, Steam login, login-dependent download, contact or external post occurred. Public dependency access was attempted, but no package download completed. Git push is requested repository closeout.

## Scorers and calibration

The [scorer](../scripts/non_prose_scorers_20261024.py) fixes thirteen generic features: zlib/lzma compression savings on one ordinal byte per symbol; unigram entropy deficit; bigram/trigram conditional-entropy deficits; repeated three/six-symbol substring fractions; longest non-overlapping repeat up to 32; maximum lag 1..32 equality excess over observed unigram coincidence; and digit-group, coordinate-pair, key=value and opcode/operand or verb/object grammar coverage.

Compression ratios are compared with **exact-length distributions**, including compressor overhead. Every length **48..136** and alphabet has 96 baseline draws: one quarter uniform independent symbols, one quarter randomly skewed frequencies and one half histogram-shuffled counters/codewords. Total: **76,896** baseline messages. Each feature uses its exact-length mean/standard deviation with a fixed 0.01 scale floor. Message score is maximum standardized feature; packet score is the third-highest message score. Three related messages are required, without claiming statistical independence.

Per alphabet, training has 256 full-length null packets and 96 wrong-parameter magician, 96 wrong-parameter classic and 96 wrong-key keyword packets, each of nine messages. Held-out tests use disjoint seeds and the same counts. Wrong-key decryptions use public planted non-prose sources under the same encoder/alphabet, then a different literal deck/procedure or keyword. Invalid slots stay invalid. Only the **forced common plaintext prefix** is scored; arbitrary ambiguous representatives and the unobserved final before-read symbol are excluded. Caps stay unknown.

Threshold is max(5, largest training packet score plus 0.00000001), fixed before test evaluation and Eye access. SOURCE_AMENDMENT pins fresh train/test/power seeds after the preserved control-assertion repair. Across final tests: **{wf+nf}/{fmt(wn+nn)}** alarms overall, **{wf}/{fmt(wn)}** wrong-key alarms and **{nf}/{fmt(nn)}** full-length uniform/skew/histogram-shuffled alarms. These modest held-out samples cannot certify familywise accuracy across millions of target settings.

Held-out planted plaintext power is **{ph}/{fmt(pn)} ({100*ph/pn:.1f}%)** for the explicitly balanced artificial mixture, ranging 0..100% by cell:

{chr(10).join(ptable)}

Each source/alphabet cell has 48 held-out packets. D17 coordinates and key=value each score **0/48**. Counters use each alphabet's ordinal digits, not decimal coordinates everywhere. Command sources use available roles; EN27 uses repeated verb/object records. Independent source motifs/vocabularies are sampled. Common 24/20-symbol prefixes are added within the two opening triples; this dependence does not reproduce the full Eye tree or equality mask.

A separate **{fmt(en)} known-encoder packet** sample detects **{eh} ({100*eh/en:.1f}%)** after actual encode/decode, including ambiguity/caps in the denominator. It samples 48 cases per alphabet/group rather than certifying every bank/slot. Keyword plant samples cover the first 48 of 64 variants; source correctness checks cover all 64 and wrong-key sampling draws from all 64. Eligibility and per-group power remain explicit.

### Threshold-setting wrong-key controls

The [public control audit](../results/non_prose_search_20261024/THRESHOLD_CONTROL_AUDIT.json) reproduces a wrong D11 bank returning all zeros in nine messages, a wrong D17 bank returning all spaces, and an EN27 wrong procedure returning repeated codewords in four complete messages. None is the true source. Their repeat-six feature reaches about 95..99 standardized units. A single strict maximum-feature threshold then suppresses other useful grammar evidence. This is a calibration weakness, not recovered Eye text or evidence for a reliable scorer.

## Alphabets, procedures and overlap

{chr(10).join(table)}

U/D/L/R/C locally name up/down/left/right/center; no intended plaintext direction alphabet is authenticated. M/T/U/W/S/R locally mean move/turn/use/wait/set/read for source grammars. Missing roles are omitted in smaller alphabets; semicolon and SPACE are separators. No order, role, glyph value or symbol was altered to improve an output.

The prior [magician](MAGICIAN_PROCEDURES_20261024.md) and [classic](ELMSLEY_AND_CLASSIC_PRINCIPLES_20261024.md) operations are unchanged: 70+128 recipes with only symbol index 0..A−1 and index+1 maps. **3,564 declarations** reduce through 36 unsupported forward returns and 1,083 internal aliases to **2,445 distinct banks**. Retain 18 literal decks, 83 slots, before/after reading and c0 ignored versus numeric-c0 initial cut. Reset the same literal deck per message; read c1 forward, retain all fifteen header events and carry state without a body reset.

**140 historical English banks /836,640 configurations** are skipped by hash-pinned earlier receipts with maximum prefix 15 and zero ambiguity caps, below the new minimum 48. English index-zero SPACE 26 is a new map. HEX16/CMD16 share numerical decoding and receive separate scores: **{fmt(p['unique_numerical_configs'])} numerical configurations** serve **{fmt(pc)} alphabet-specific configurations**. This reuse supplies no independent evidence.

Exact reachable-orbit/full 83 support and no-fixed-read-site predicates pass for **{fmt(pred)}** procedure configurations. Structural failures remain diagnostics. No universal family exclusion or reopening of stopped cut-fitting/sparse-code work follows.

## Keyword scope

The cached English/Finnish frequency lists are alternated, deduplicated and stopped at **3,000 literal keys**; exact order/hashes stay retained. **64 variants** cover cyclic GAK, fixed insertion, keyword XGAK, Chaocipher83, Solitaire83, held out-faro/in-faro/Gilbreath and inverse pull. Only passphrase usage is included. Other usages and older extension families are not swept.

Dense rank=index+1; spread=1+floor(81*index/(A−1)), on the unchanged 83-card carrier. Unicode key spellings are retained. Per alphabet: 384,000 declarations, 40,280 exact aliases skipped, 18,408 constructor-unsupported declarations and **325,312 executed configurations**. Unsupported named-shuffle/Solitaire schedule keys are not repaired. [Variant accounting](../results/non_prose_search_20261024/DICTIONARY_VARIANT_RESULTS.json).

The frames start at c1 or c16 with a cold deck/clock reset. Cyclic/gap rules use preceding observed c0/c15 as predecessor; nongap rules ignore it. Stop at first invalid intended slot; never delete invalid events, restart a failed stream or search arbitrary interior records.

The NumPy/Numba cache was inaccessible and a public wheel attempt failed with blocked sockets. [Failure receipt](../results/non_prose_search_20261024/PRETARGET_RUNTIME_FAILURE.json). A stdlib adapter reuses exact AST-selected historical definitions, with 1,728 source encryption/round-trip/invalid-update comparisons passing across every alphabet/variant. LC4/Mirdek/Gromark and letter-specific class constructors are omitted rather than silently assigned new rules. This is not all 35 historical dictionary mechanisms.

## Reading, verification and preserved failures

Zero above-threshold candidates exist. All **{rd['selected_configurations']} selected configurations /{rd['displayed_messages']} displays**, including **{rd['nonempty_prefixes']} nonempty prefixes**, were additionally read as diagnostics, without a structured multi-message plaintext. The minimum length prevents short accidental runs from becoming hits; it does not rule out weak or interior structure under different framing.

Independent checks pass **{fmt(v['independent_numeric_feature_values'])} numerical feature values**, four exact grammar fixtures, every calibration/threshold count, all bank/variant accounting, **{v['selected_procedure_physical_replays']} selected physical procedure replays** and **{v['selected_keyword_reference_replays']} keyword reference replays**. Preflight checks 17,516 signed physical classic actions, 3,888 tiny decoder cases and 2,445 known-procedure controls. Twenty-five preflight controls cap and receive no complete-recovery credit; target message decodes have zero caps.

The first calibration stopped on an assertion equating a unique capped prefix with the whole source. Only the assertion was corrected; decoder, features and threshold rule were unchanged. Failed source/log/timing bytes are preserved, and fresh final control packets precede any Eye access. SOURCE_AMENDMENT records this correction.

Banks, keys, baselines, control rows, displays and failed source versions stay ignored with hashes and regeneration commands. The full new bank table is preserved under generated and represented by [compact CSV](../results/non_prose_search_20261024/PROCEDURE_BANK_RESULTS.csv). Historical notes/sources/receipts remain unchanged. Map and staged artifact checks are recorded at closeout.

**Verdict:** NOTHING for the finite searches; UNCLEAR for a reliable general non-prose scorer. No Tier 2 promotion or solution.

**Single next proposed agent-only task:** {NEXT} New owner/orchestrator direction is required; no next experiment starts here.
"""
 (ROOT/'notes/NON_PROSE_SEARCH_20261024.md').write_text(report,encoding='utf8',newline='\n')
 daily=f"""On October 24, 2026, we tested numeric, direction, binary and command plaintexts alongside English letters using generic structure scores.
We checked {fmt(pc)} fixed procedure settings and {fmt(dc)} keyword settings across nine declared alphabets.
No complete message or structured non-prose plaintext appeared, and all forced prefixes were too short for the declared score.
Public wrong-key controls produced seven false alarms, while strict thresholds missed all planted digit records, so this does not rule out non-prose messages.
The next proposed task calibrates separate record-grammar thresholds using public wrong-key and degenerate-output controls.
"""
 ideas=f"""
## Non-prose searches and generic scoring - October 24

Owner/orchestrator-authorized Tier 1; start **16:44:40 UTC**, hard deadline **20:14:40 UTC**. [Report](NON_PROSE_SEARCH_20261024.md), [protocol](../results/non_prose_search_20261024/PROTOCOL.json), [pre-target correction](../results/non_prose_search_20261024/SOURCE_AMENDMENT.json), [calibration](../results/non_prose_search_20261024/CALIBRATION.json), [locked thresholds](../results/non_prose_search_20261024/SCORER_LOCK.json), [totals](../results/non_prose_search_20261024/TOTALS.json), [audit](../results/non_prose_search_20261024/VERIFICATION.json). One worker; no delegation, unknown-key fit or original-key gate credit/change.

| Tier 1 hypothesis | Expected observation and test | Verdict |
| --- | --- | --- |
| Generic structure scores detect non-prose plaintext. | Pre-Eye exact-length baselines, wrong-key false-positive and held-out planted-power controls; lock thresholds. | **UNCLEAR:** {wf}/{fmt(wn)} wrong-key alarms, only {we} eligible survivors; {ph}/{fmt(pn)} plant detections; 0..100% by cell, zero digit-record power. |
| Magician/classic procedures use non-letter plaintext. | Index/index+1 maps, nine alphabets, inherited decks/read/reset/framing; structured long forced output in three messages. | **NOTHING:** {fmt(pc)} configurations /{fmt(p['unique_numerical_configs'])} numerical decodes; {fmt(pred)} structural passes; 0 complete, eligible, above-threshold or capped target messages. |
| Frequent literal keyword decks reveal non-prose messages. | 3,000 ordered keys, 64 existing variants, nine alphabets/two frames; exact aliases/constructors retained. | **NOTHING:** {fmt(dc)} executions /{fmt(9*384000)} declarations; 0 complete, eligible or above-threshold messages; nine mechanisms only. |

Numerical line: **{fmt(pc+dc)} alphabet/configurations /{fmt(trials)} message trials; nine alphabets; {mp}/{md} longest forced procedure/keyword prefixes; 0 complete/above-threshold messages; {wf}/{fmt(wn)} wrong-key alarms; {nf}/{fmt(nn)} full-length null alarms; {ph}/{fmt(pn)} planted detections;0 fits/gate credit**.

Procedure counts per alphabet are 1,637,424 except binary 1,511,928 and English 800,784; 836,640 exact historical English settings are skipped by their short-prefix receipt. Each keyword alphabet receives 325,312 settings after 40,280 aliases/18,408 unsupported declarations. All {rd['displayed_messages']} displays are read without structured plaintext. Finite menu only; digit/separator power is zero and conditional survivor alarms are {wf}/{we}. Constant/periodic wrong-key outputs can dominate a shared threshold.

The inaccessible dependency cache/blocked public download and pre-target unique-capped-prefix assertion failure are preserved. The assertion repair leaves decoder/features/threshold rule unchanged; fresh final control packets precede target. Bulk banks, keys, controls, displays and source versions stay ignored with hashes. No private fixture, historical answer, game process, Steam login, completed dependency download, contact or external post occurred. The sparse width-one proposal remains retired.

Single proposed next agent-only task: **{NEXT}** It requires new owner/orchestrator direction; do not start it here.

## Previous daily summary: prose versus command streams

"""
 old=(ROOT/'notes/IDEAS.md').read_text('utf8');(ROOT/'notes/IDEAS.md').write_text(daily+ideas+old,encoding='utf8',newline='\n')
 brief=f"""**Unsolved; the October 24 non-prose search is complete.** The [report](notes/NON_PROSE_SEARCH_20261024.md) records {fmt(pc)} procedure and {fmt(dc)} keyword configurations across nine numeric, direction, binary, command and English alphabets. No complete message or scoreable forced prefix appeared. Pre-target scoring has {wf}/{fmt(wn)} wrong-key alarms but 0..100% planted power, including zero digit-record power; this is a finite negative, not a non-prose exclusion. No unknown key was fitted and the original-key gate is unchanged. Next proposed task: separate record-grammar threshold calibration on surviving public wrong-key controls, after new direction.

## Earlier October 24 prose versus command streams

"""
 old=(ROOT/'README.md').read_text('utf8');prefix='# Noita Eye Messages\n\n';assert old.startswith(prefix);(ROOT/'README.md').write_text(prefix+brief+old[len(prefix):],encoding='utf8',newline='\n')
 header=f"""# Completed: non-prose alphabets and generic scorers, October 24, 2026.

Owner/orchestrator-authorized 3.5-hour Tier 1. Start 16:44:40 UTC; hard
deadline 20:14:40 UTC. Locked public calibration has {wf}/{fmt(wn)} wrong-key
alarms, with only {we} packets yielding three scoreable prefixes. Plant power
ranges 0..100%, including zero for digit-record alphabets; constant/periodic
wrong-key outputs expose a material scorer limit. All {fmt(pc)} procedure
and {fmt(dc)} keyword configurations finish with zero complete messages,
scoreable prefixes, above-threshold candidates or target decode caps.
Longest forced prefixes are {mp}/{md}. Exact historical English repeats and
internal aliases are skipped; selected displays and independent checks pass.
Exact scope, framing, corrections and limits are in
notes/NON_PROSE_SEARCH_20261024.md and compact receipts. No unknown-key fit
or original-key gate credit/change occurred. Historical notes/sources/receipts
remain unchanged; new banks, keys, controls, displays and source versions
stay ignored with hashes. No private fixture, historical answer contents,
game process, Steam login, completed dependency download, contact or
external post occurred. Stop after documentation/map checks, staged artifact
budget, commit and push. Single proposed next agent-only task: separate
record-grammar thresholds on surviving wrong-key decryptions, with constant-
output and structure-preserving controls. It requires new owner/orchestrator
direction; do not start here. Sparse width-one remains retired.
Contact remains ruled out.

"""
 (ROOT/'AGENTS.md').write_text(header+(ROOT/'AGENTS.md').read_text('utf8'),encoding='utf8',newline='\n')
 data=json.loads((ROOT/'data/research-map.json').read_bytes());node=next(x for x in data['nodes'] if x['id']=='unknown-language-key')
 node['observed']+=f" October 24 fixed literal non-prose searches add {fmt(pc+dc)} configurations across nine alphabets, with no complete message or 48-symbol forced prefix."
 node['limits']+=' Generic strict thresholds have zero planted digit-record power; the finite literal menu does not exclude non-prose plaintext or alter the original-key recovery gate.'
 node['next']+=' Calibrate record-grammar thresholds separately on surviving public wrong-key and degenerate-output controls.'
 node['evidence'].append(dict(path='notes/NON_PROSE_SEARCH_20261024.md',label='Non-prose literal searches and scorer limitations'))
 (ROOT/'data/research-map.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
 save('CLOSEOUT_SCOPE.json',dict(utc=datetime.now(timezone.utc).isoformat(),additional_owned_paths=['scripts/non_prose_keyword_20261024.py','scripts/finalize_non_prose_20261024.py','scripts/verify_non_prose_20261024.py','data/research-map.json','research-map.html'],additional_read_allowlist=['scripts/verify_magician_procedures_20261024.py named physical functions','this task exact generated receipts/displays; this task generated tree for manifest'],historical_source_edits=False,next_task_started=False,source_scripts={p:dict(bytes=(ROOT/p).stat().st_size,sha256=sha(ROOT/p)) for p in ['scripts/finalize_non_prose_20261024.py','scripts/verify_non_prose_20261024.py']}))
 print(json.dumps(total),flush=True)
if __name__=='__main__':main()
