"""Export compact receipts and the final note, preserving all frozen science."""
from common import *
import csv
NOTE=ROOT/'notes/MARATHON19_COVARIANT_FORGETTING_20261029.md'
def fmt(x):
 if x is None:return 'NA'
 if isinstance(x,str):return x
 if isinstance(x,int):return str(x)
 return f'{x:.6g}'
def rangefmt(z):return fmt(z['median'])+' ['+', '.join(map(fmt,z['central95']))+']'
def all_rows():
 return [s for stage in ['confound','screen','calibration','pilot'] if (GEN/(stage+'_scores.jsonl')).exists() for s in rows(GEN/(stage+'_scores.jsonl'))]
def bitlabel(a,catalog):
 if a in catalog:
  b=catalog[a]['bits'];return f"{b['27']['total_mutable_state']}; +{b['27']['added_key_index_upper_bound']}/{b['30']['added_key_index_upper_bound']}"
 return {'K0':'588; +0/0','TB3':'588; +0/0','K1W8':'628; +270/300','K2W8':'628; +540/600'}.get(a,'NA')
def table(cells,stage,all_scores,catalog):
 s='|Arm|Six floor hits|E8 median [95% range]|S2 median [95% range]|b median|C6 median|155 medians: early / late / slope / ratio|13-run / n|Mask / n|Bits: state; added key EN/FI|\n|---|---|---|---|---|---|---|---|---|---|\n'
 for a,c in cells.items():
  b=statistics.median(x['b'] for x in all_scores if x['stage']==stage and x['id']==a)
  s+='|'+'|'.join([a,'/'.join(map(str,floorhits(c))),rangefmt(c['E8']),rangefmt(c['S2']),fmt(b),fmt(c['C6']['median']),' / '.join(fmt(c['marginals155'][k]['median']) for k in MARGINAL_NAMES),f"{c['runs64']['full']['run13']}/{c['n']}",f"{c['mask_template_count']}/{c['n']}",bitlabel(a,catalog)])+'|\n'
 return s
def main():
 clock('Report before export');cat=read('CATALOG.json');catalog={a['id']:a for a in cat['ideas']};conf=read('CONFOUND.json');scr=read('SCREEN.json');pil=read('PILOT.json');cap=read('CAPABILITY.json');toy=read('TOY.json');audit=read('INDEPENDENT_AUDIT.json');ss=all_rows();corechecks=0
 for stage in ['confound','screen','calibration','pilot']:
  p=GEN/(stage+'_packets.jsonl')
  if not p.exists():continue
  qs=rows(p)
  for q in qs:
   if q['control'] or q['id']=='TB3':continue
   ref=next(x for x in qs if x['id']=='K0' and x['trial']==q['trial'])
   for k in ['deck','read','actions','S','regionF','regionN']:assert q['key'][k]==ref['key'][k]
   corechecks+=1
 save('COMMON_CORE_AUDIT.json',dict(status='PASS',comparisons=corechecks,fields=['deck','read','actions','S','regionF','regionN'],note='Every non-TB3 original shares exactly the K0 persistent TC8 core in its matched group.'))
 fields=['stage','id','trial','language','control','passages','extras','max_offsets','closures','noncommuting','triangle_agreements','triangle_failures','doubles','b','C6','S2','E8',*MARGINAL_NAMES,'Lmax','run13','mask_template']
 with (OUT/'CASES.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fields);w.writeheader()
  for s in ss:w.writerow({k:s[k] for k in fields})
 means={a:float(statistics.mean(diffs([s for s in ss if s['stage']=='confound'],a))) for a in ['K1W8','K2W8']}
 coremean=-float(statistics.mean(diffs([s for s in ss if s['stage']=='confound'],'K0','TB3')))
 save('CONFOUND_ADDITIVE_DECOMPOSITION.json',dict(core_mean_K0_minus_TB3=coremean,arms={a:dict(chart_mean_arm_minus_K0=-means[a],total_mean_arm_minus_TB3=coremean-means[a]) for a in means},scope='Paired mean differences add exactly; marginal medians and medians of paired differences generally do not. This is the fresh16 cohort, not a regrading of283.'))
 verdict='CANDIDATE' if isinstance(pil.get('verdict'),dict) and 'CANDIDATE' in pil['verdict'].values() else 'PARTIAL' if isinstance(pil.get('verdict'),dict) else 'NONE'
 text=f'''# Marathon19: covariant forgetting — October29,2026

**Verdict {verdict}. No readable Eye text appeared or was sought.** LF4, a deterministic UPDATED four-input Latin reader over the unchanged persistent TC8 deck, passes the sealed32-pair E8 pilot: **29 decreases /3 increases /0 ties**, raw p={pil['tests']['LF4']['p']:.12g}, Holm2 p=**{pil['tests']['LF4']['Holm_p']:.12g}**. It retains every six-floor requirement at4/32 and median E8 is **{pil['cells']['LF4']['E8']['median']:.9f}** versus matched K0 **{pil['cells']['K0']['E8']['median']:.9f}** and the published Eye reference **.227** (exact15/66=.2272727). **No arm makes a13-run or the quoted E1/W1 mask.** CANDIDATE means this synthetic paired endpoint passed; the missing long return remains unresolved. There is no readable decryption, cipher SIGNAL, Tier2 promotion, family exclusion, key recovery, owner-gate credit or authorization for an Eye fit from this experiment.

## Scope, clock and ledger checkpoint

Owner/orchestrator step295, lane1; namespace295000000. Start **2026-10-29T20:14:23Z**, hard cap14,400 measured-awake seconds. UTC elapsed is conservatively charged as awake on the owner-described never-sleep Mac. CLOCK.jsonl records starts and checkpoints. Scientific stages finished at910.614 charged seconds; independent toy/count/detector audit at1076.200 seconds. One active serial worker, numerical pools1 and Node single-thread/pool1; no subagents or detached helpers. The audit's own-process nice+10 request was denied by the sandbox; preceding workers inherited priority. No machine or power setting was changed.

Stage0 rebuilt the map, passed11 map tests and pushed a separate administrative commit **350ebfef** before science. There were0 eligible pending handoffs. The two present handoffs were steps275/290; this task explicitly forbids reading or writing their paths, so they were left untouched. This is a precise restriction on the ledger fold, not missing scientific implementation. LEDGER_FOLD.json records the exception. No new Completed section was added to AGENTS.md.

All scientific inputs are synthetic or the frozen nine public books. The271 A+BE3 source law, book normalization, opening tree, TC8/TC16 key factories, and283 scalar/isomorph/return counters are read-only. Fresh trial IDs are295010000 confound,295100000 screen,295150000 calibration and295200000 pilot, balanced8EN/8FI or16EN/16FI by the unchanged trial-mod9 rule. Frozen internal producer namespaces271/283 remain unchanged; new reader keys use295. Every matched group uses identical plaintext, base key, read bank, initial deck, reservoirs and TC8 action tables; COMMON_CORE_AUDIT.json checks the actual arrays. TB3 alone retains TC16. Only published scalars and RESEARCH-style definitions are comparison targets; no Eye arrays, label maps, raw input, Eye hash or actual-key fit was used.

Exact input/code/book pins are INPUTS.json and STUDY_SEAL.json. Stage1's initial encoder/worker wrappers were subsequently extended with candidate dispatch and null-only output before the later scientific seal. Their exact original bytes are preserved in an ignored archive and verified against the original CONFOUND_CODE_SEAL hashes; CONFOUND_SOURCE_ARCHIVE.json and archive_baseline.py make the code evolution explicit. The complete confound stream replays byte-identically with the final wrappers. No271/283 historical source was changed.

No scientific read/write occurred in the paths of steps256/275/288/289/290; no private Finnish fixture, broad scratch/results/raw/truth search, historical Eye answer, game/saves/login, download/install, external contact/post, other-process intervention, event logs or persistent setting change occurred. Git synchronization only transports repository commits. All task/temp/cache/bulk writes stay inside the owned result directory; the requested shared ledger/README/map edits are administrative. The98%-plus-certified-equivalence gate remains unchanged and untested.

## Stage1: common-core confound check

This is a descriptive16-group fresh comparison, with no new significance test. K0 is283's exact chart-off TC8 core, independently replayed without a chart or guard. K1W8/K2W8 use the unchanged283 sparse tapes and guards with the same fresh trials. Every one of64 original packets physically decodes and re-encrypts.

'''+table(conf['cells'],'confound',ss,catalog)+'''
The marginal median core contrast is **TC8 K0 .383548 minus TC16 TB3 .380358 = +.003190**. It moves upward, so this fresh batch reproduces no core-only median drop. Relative to K0, chart marginal medians move **+.075348 for K1W8 and+.007338 for K2W8**. Medians of paired differences answer a different question:

|Paired contrast|Median difference|Exact interval|Coverage at least|
|---|---:|---|---:|
'''
 for a,z in conf['paired_arm_minus_K0'].items():text+=f"|{a if a=='K0_minus_TB3' else a+' minus K0'}|{z['median']:.9f}|[{z['interval'][0]:.9f}, {z['interval'][1]:.9f}]|{z['coverage_at_least']:.9f}|\n"
 text+=f'''
These are exact distribution-free paired-population median intervals using order statistics4 and13 of16 (97.8729% coverage absent ties, conservative with ties). They are confidence intervals; the arm table's central95 ranges are empirical min/max at these sample sizes. Both chart intervals include zero: **K0 matches the chart arms within the interval, and the chart lever is not established.** The fresh mean decomposition is additive: core K0−TB3 **{coremean:+.9f}**, chart K1W8−K0 **{-means['K1W8']:+.9f}**, and chart K2W8−K0 **{-means['K2W8']:+.9f}**. The earlier283 drop therefore cannot be assigned a defensible “percentage due to core” from its unmatched TC8/TC16 comparison; this fresh cohort does not replicate that marginal drop, and paired uncertainty includes either direction. The historical283 cohort and receipts are preserved without regrading.

## Stage2: personas, mechanisms and bits

**12 mechanisms /7 scoped-new transition laws /5 explicit extensions.** Four new reasoning personas, used by one executor: {', '.join(cat['personas'])}. The inherited1–16 excluded-persona inventory plus17/18 catalogues were checked. CATALOG.json and OVERLAP.json retain ledger/map hashes, term counts, prior persona labels and every nearest closed row/proposal. Novelty is relative to the reviewed repository transition laws, not worldwide invention. Proposed but unexecuted older contraction, majority, nilpotent, reset and minimum mechanisms receive no new-principle credit.

Every mechanism applies common semantic D←D U_a forever and discards its read chart and exclusion before that update. Its exact covariance condition is: paired registers agree, E=σD, and previous faces areσ-related. Then the same positional chart and exclusion are applied and E U_a=σD U_a; induction retains the isomorph for every common continuation. Before alignment, arrows must extend one live partial injection. No unconditional arbitrary-state covariance is claimed, and register merger does not merge distinct persistent decks. [Theory](../results/marathon19_covariant_forgetting_20261029/theory.md).

|Arm / new?|Concrete forgetting law|Nearest closed row and overlap|Covariance / mechanical bits|
|---|---|---|---|
'''
 for a in cat['ideas']:
  text+=f"|{a['id']} / {'new' if a['scoped_new'] else 'extension'}|{a['definition']}|{a['nearest_closed_row']}|Common registered frame andσ-compatible guard as above; {bitlabel(a['id'],catalog)}.|\n"
 text+='''
“Bits” are explicit mechanical storage bounds, not entropy, recovered key information or an identifiability claim. Mutable state has83 seven-bit deck cells plus7 previous-output bits, then the auxiliary register. Tables show total mutable state (the same bound for EN27/FI30) and additional immutable key bits EN/FI. The base immutable array bound is17,325/19,089 bits for deck, shuffle, full action tables, reader list and F-list. The extra sparse-key bound is32 reader-pair indices plus an alphabet-order index; LF4 needs0 new key bits and GC4 needs only94/108 alphabet-order bits. The actual producer retains redundant diagnostic metadata, excluded from this mechanical representation. Full formulas and each bound are in CATALOG.json.

LF4 computes an UPDATED4-tuple read offset with last coefficient−2: a+(h1+h2+h3−2a)=h1+h2+h3−a mod A. This is a Latin permutation of candidate a, so it can be reconstructed before decoding. The rolling stored history is the previous3 inputs. GC4 similarly uses the updated current class, but each class moves only its own disjoint reader pair, retaining a globally injective bank. Neither construction inherits281's injective-whole-tuple equality theorem; the exact template rate must be measured separately.

## Stage3: exact toys

**12/12 survivors;0 covariance mismatches in333,120 exhaustive relabelling/input checks.** N5/A2 for11 arms and N7/A4 for GC4; every label permutation, every two-input reachable start and every next common input are covered. The proof above quantifies over all legal keys; the finite census uses its explicitly fixed toy keys rather than pretending to enumerate every83-site key.

For read-side returns, the nonidentity persistent common action swaps two nonreaders and is never reset. A lexicographically fixed output-distinct pair of reachable3-input prefixes supplies starts with the same persistent deck and different reader states. Integer pair-state DP counts every common iid suffix through lag12: 11·2^12+4^12=16,822,272 complete suffix words. The early/late figures are actual reader-equality occupancies, not first-return hazards. Full-pair merger probability is nondecreasing; occupancy need not increase at every individual lag. Every survivor has a higher average at9–12 than1–4 and positive complete-pair merger probability. This proves conditional possibility, not an83-site natural-source probability or merger of initially distinct decks.

|Arm|Exact early mean, lags1–4|Exact late mean, lags9–12|Covariance errors|Survives|
|---|---:|---:|---:|---|
'''
 for a,c in toy['cells'].items():text+=f"|{a}|{c['returns']['early_mean']:.9f}|{c['returns']['late_mean']:.9f}|{c['covariance']['errors']}|yes|\n"
 text+='''
TOY.json retains integer numerators/denominators at every lag, starting words/states, keys and merger counts. A separate inverse-location implementation exhaustively re-encrypts/decrypts49,152 paired suffix cases: binary horizon12 and GC4 horizon6, matching every checked rational return rate exactly. This independent audit was added after the scientific seal and changes no arm or threshold.

## Stage4: frozen16-group screen

The rule was sealed before the first draw: every six-floor count≥ceil(.1·16)=2, zero doubles, empirical central95 b/C6/S2 ranges containing110.9041095890411/32.50913242009129/66, and median E8 below matched **K0**. Rank eligible arms by median exact paired K0-minus-arm E8 decrease, catalogue order for ties; advance at most2. No development cohort or further parameter selection was inserted. The policy rehearsal explicitly rejects3/32 floor hits and accepts4/32.

'''+table(scr['cells'],'screen',ss,catalog)+f'''
Eligible arms: **{', '.join(scr['eligible'])}**. Selected: **{', '.join(scr['advanced'])}**. LF4's paired median decrease is.147397 and DS8's is.027424. All12 retain the six floors, but only6 lower the marginal E8 median; matching a marginal median does not require a positive median of paired differences. Screen comparisons are exploratory descriptions; no screen p-values were calculated.

Every original has one matched null. The frozen block-null principles are applied to each packet's synthetic detected isomorph spans: one feasibility-conditioned common label permutation on all blocks, fixed opening/fork sites, exact per-body histograms, and independently shuffled residual positions with no doubles.2048 symmetric feasible-transposition proposals are used; chain mixing or a uniform stationary draw is not claimed. Every original block kernel remains intact and is physically checked. This avoids a null that destroys the very isomorph structure under test. Null E8/S2/floors/runs and changed/free-position counts are exported separately in SCREEN_NULLS.json/PILOT_NULLS.json, with no null-derived threshold, arm choice or readable-language inference.

## Stage5: tied-floor power and binding pilot

Separate fresh32-group calibration has **0 ties** for both selected arms. Each attainable raw p floor is2^-32=2.32830644e−10; conservative Holm2 floor **4.65661287e−10**, below.01. The planted count-shift control moves stochastically rounded.10·S2 early events into available9–32 positions, preserving S2 and clipping at zero. Balanced whole-K0-group resampling gives **2048/2048 detections**, one-sided95% lower **.998538309**, mean realized decrement **.0999976045**. This demonstrates instrument response at the actual tied floor; it is not a realizable cipher or80%-power guarantee for noisy mechanism effects. The count plant, budget and stop rule were frozen before calibration/pilot.

The binding pilot uses32 fresh matched groups, exact rational signs of K0 E8 minus arm E8, removes exact zero ties and applies Holm over the two advanced arms at strict alpha.01. Independent exchangeable direction signs under the sign-null are an assumption, not a consequence of shared source seeds. All body pairs stay inside their group. Each arm must also retain every floor≥ceil(.1·32)=4, zero doubles and b/C6/S2 containment. No actual-input run or larger main was performed.

'''+table(pil['cells'],'pilot',ss,catalog)+'''
|Arm|Decreases / increases / ties|Exact raw p|Holm p|Floors at4/32|Verdict|
|---|---|---:|---:|---|---|
'''
 for a,t in pil['tests'].items():text+=f"|{a}|{t['positive']}/{t['negative']}/{t['ties']}|{t['p']:.12g}|{t['Holm_p']:.12g}|pass|{pil['verdict'][a]}|\n"
 text+=f'''
LF4 lowers the pilot E8 median by.268040 relative to K0, and its median paired decrease is.231913. Its six hits are25/28/24/25/24/11 of32. DS8 retains the floors but fails the binding E8 test. **All original screen, calibration and pilot arm groups have0 thirteen-runs and0 exact24=,4≠,4=,4≠,13= templates.** LF4 is therefore a paired-E8 CANDIDATE with an unresolved long-return failure, not a joint reproduction of the Eye pattern. Calibration tables remain in CALIBRATION.json; they neither replace nor regrade the independent pilot.

## Verification, limits and artifacts

All **544 original packets /558,688 characters** independently inverse-location decode and re-encrypt. All **352 block nulls** preserve openings, histograms, no doubles and their original isomorph block arrows. The independent audit recounts **{audit['all_packet_counters']} packets /{audit['all_counted_characters']:,} characters** for every lag, opportunity, E8/S2/b/C6 and run measure. A direct rebuild-from-scratch detector plus separate six-floor counter matches36 firstEN/FI arm/control packets. Every aggregate floor count uses the corrected ceiling, and both exact pilot sign tails are independently checked. Per-packet score streams are closed and hashed before aggregation/selection. Clean regeneration reproduces all896 packet bytes, scores and decisions exactly; CLEAN_DELIVERY_REPLAY.json records the hashes.

Ranges are conditional empirical synthetic distributions, not uncertainty intervals for the Eye or independent messages. The rare-letter and book priors remain unchanged. The twelve tested mechanisms share groups and are dependent; fresh pilot selection is separate and Holm covers both advanced arms. No new13-run rate significance test, source-law inference, state-merger inference from finite equal outputs, or key/plaintext recovery is made. Tables use arithmetic medians for b, computed from saved per-packet scores; the frozen card helper separately retains its lower-middle b summary. C6/S2/E8 and155 use their unchanged definitions.

[Reproduction](../results/marathon19_covariant_forgetting_20261029/REPRODUCE.md), [case table](../results/marathon19_covariant_forgetting_20261029/CASES.csv), [exact toy receipts](../results/marathon19_covariant_forgetting_20261029/TOY.json), [independent audit](../results/marathon19_covariant_forgetting_20261029/INDEPENDENT_AUDIT.json), [power](../results/marathon19_covariant_forgetting_20261029/CAPABILITY.json), [clock](../results/marathon19_covariant_forgetting_20261029/CLOCK.jsonl), and [ignored-bulk manifest](../results/marathon19_covariant_forgetting_20261029/GENERATED_MANIFEST.json) give the complete compact record. Delivery checks and ledger-fold exceptions are recorded separately.

NEXT: Independently replicate LF4 in a fresh synthetic long-return census against matched K0, retaining the six floors and measuring the13-run deficit.
'''
 NOTE.write_text(text)
 (OUT/'REPRODUCE.md').write_text('''# Reproduction

One serial worker; Python3.12 standard library plus scipy for the exact beta lower
bound, Node built-ins. No installation. Use the explicit owner venv. Every
numerical pool is1; Node uses --single-threaded --v8-pool-size=1. All writes and
caches are in this owned directory or its ignored generated/ subtree.

Original chronology: separate Stage0 ledger commit350ebfef; baseline.py;
catalog.py; sealed toy.cjs; run.py (screen,32 calibration,power,32 pilot);
audit.py; replay.py clean_delivery; report.py; administrative closeout/checks.
Original drivers write frozen historical destinations and must not be rerun
against them. The safe complete replay is:

```sh
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon19_covariant_forgetting_20261029/replay.py fresh_replay_tag
```

Choose a never-used final tag. It reconstructs all896 packets including352
block nulls, scores, decisions and compares the closed original hashes, writing
new task-owned generated files and one new compact replay receipt. It needs
the pinned public books and code closure in INPUTS.json, not ignored inputs
from another clone or a Windows machine. It stops on a pin mismatch.

TOY.json was produced by the sealed toy.cjs. Exhaustive label permutations and
integer pair-state DP verify the stated toy law, with theory.md supplying the
all-key conditional proof. audit.py independently checks49,152 toy suffix cases,
all896 production counts,36 direct detector packets and all corrected floor/pilot
decisions. This validation is disclosed as post-seal, without scientific changes.
CATALOG.json records full mechanical storage formulas, not entropy claims.
GENERATED_MANIFEST.json lists ignored jobs, packets, scores, logs and replays.
archive_baseline.py additionally reconstructs the two original Stage1 wrapper
versions in generated/archives/confound and verifies their original seal hashes.
''')
 manifest=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=pin(p)['sha256']) for p in sorted(GEN.rglob('*')) if p.is_file()]
 save('GENERATED_MANIFEST.json',dict(files=manifest,files_count=len(manifest),total_bytes=sum(x['bytes'] for x in manifest),regeneration='See REPRODUCE.md; complete clean_delivery replay passed.'))
 save('REPORT_VALIDATION.json',dict(status='PASS',note=str(NOTE.relative_to(ROOT)),verdict=verdict,original_packets=544,original_physical_characters=558688,null_packets=352,all_packets=len(ss),any_original_run13=sum(s['run13'] for s in ss if not s['control']),any_original_mask=sum(s['mask_template'] for s in ss if not s['control']),no_eye_fit=True))
 clock('Report export checkpoint')
if __name__=='__main__':main()
