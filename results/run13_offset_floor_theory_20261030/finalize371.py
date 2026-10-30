"""Closeout of the frozen pilot stop; no new source draws or fitted inputs."""
import json,hashlib,math,statistics,datetime,time,subprocess
from pathlib import Path
from collections import Counter
from itertools import combinations
from anatomy371 import P,INPUTS,clock
ROOT=P.parent.parent
def get(n):return json.loads((P/n).read_text())
def put(n,x):(P/n).write_text(json.dumps(x,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 clock('before_final_audit');protocol=get('PROTOCOL.json');pins=[]
 for pin in protocol['code_pins']:
  q=ROOT/pin['path'];assert q.stat().st_size==pin['bytes'] and sha(q)==pin['sha256'];pins.append(pin['path'])
 seal=get('FORECAST_SEAL.json');assert sha(P/'FORECAST.json')==seal['forecast_sha256'] and sha(P/'PROTOCOL.json')==seal['protocol_sha256'] and sha(P/'NULL_PRESERVATION_BOUND.json')==seal['null_preservation_bound_sha256']
 for pin in get('PILOT_CLOSED_SEAL.json')['files']:
  q=P/pin['path'];assert q.stat().st_size==pin['bytes'] and sha(q)==pin['sha256']
 for _,q,pin in INPUTS:assert sha(q)==pin
 toy=get('TOYS.json');assert toy['mismatches']==0 and toy['transfer_cases']>=200;assert {(r['N'],r['A'],r['reader']) for r in toy['cases']}=={(n,a,r) for n in range(5,9) for a in (2,3) for r in ('K0','LF4')}
 pilot=get('PILOT.json');assert pilot['gate']['verdict']=='PILOT_STOP';assert not (P/'generated/main_packets.jsonl').exists()
 for r in get('REPLAY.json')['receipts']:assert r['byte_exact']
 unique={};geometry=Counter();sources={};keys={}
 for stage in ['forecast','pilot']:
  pt=set();kt=set();groups=set()
  for line in open(P/'generated'/f'{stage}_packets.jsonl'):
   q=json.loads(line)
   if q.get('control'):continue
   pt.add(q['source_hash']);kt.add(q['key_hash']);groups.add(q['trial'])
   for i,j in [(0,1),(0,2),(1,2),(6,7),(6,8),(7,8)]:
    d=next(t for t,(a,b) in enumerate(zip(q['pt'][i],q['pt'][j])) if a!=b);assert all(a==b for a,b in zip(q['pt'][i][d+1:],q['pt'][j][d+1:]));geometry['close_pair_common_tails']+=1;geometry['close_pair_candidate_windows']+=min(len(q['pt'][i]),len(q['pt'][j]))-d-13
  unique[stage]={'groups':len(groups),'source_hashes':len(pt),'reader_key_hashes':len(kt)};sources[stage]=pt;keys[stage]=kt
 assert not(sources['forecast']&sources['pilot']) and not(keys['forecast']&keys['pilot'])
 a=get('STAGE1.json');s=get('STAGE2.json');f=get('FORECAST.json');null=get('NULL_PRESERVATION_BOUND.json');end=Counter();window=Counter()
 for r in a['summaries']:end.update(r['endpoint_event_classes'])
 for r in s['saved_summaries']:
  for k in ['stretches','source_13_windows','covariant_windows','certified_insufficient_fixed_faces','orientation_killed_windows','boundary_windows_requiring_full_transfer','exact_success_windows']:window[k]+=r.get(k,0)
 assert sum(r['source_run13_groups'] for r in a['summaries'])==384 and sum(r['cipher_run13_groups'] for r in a['summaries'])==0
 verdict={'primary':'PILOT_STOP','anatomy':'CIPHER_DESTROYS on the supplied frozen source/key packets; not a universal persistent-deck exclusion','SOURCE_STARVED_for_run13':False,'THEORY_MISMATCH':False,'DERIVED_LAW_WORKS':False,'DERIVED_LAW_FAILS':'not assigned as a main-screen verdict; main not authorized','main':{'status':'NOT RUN','blocking_rule':'both matched-null pilot run13 counts exceed the frozen <=1/8 rule','K0_null':3,'LF4_null':6,'required_max_null':1,'main_namespace_reserved':371000000},'new_cipher_signal':False,'readable_unknown_plaintext':False,'eye_read_hash_fit':False,'recovery_gate_credit':0,'checkpoint':clock('stage4_PILOT_STOP_and_final_audit_complete')};put('VERDICT.json',verdict)
 audit={'frozen_code_pins_checked':pins,'forecast_and_pilot_seals_unchanged':True,'historical_input_pins_unchanged':True,'unique':unique,'forecast_pilot_sources_and_keys_disjoint':True,'source_geometry':dict(geometry),'candidate_windows_per_group_close_clades':432,'stage1_endpoint_classes':dict(end),'stage2_window_counts':dict(window),'main_absent':True,'one_serial_scientific_worker':True,'no_helper_remains':True,'base_git_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'checkpoint':verdict['checkpoint']};put('FINAL_AUDIT.json',audit)
 manifest=[]
 for q in sorted((P/'generated').rglob('*')):
  if q.is_file():manifest.append({'path':str(q.relative_to(P)),'bytes':q.stat().st_size,'sha256':sha(q)})
 put('GENERATED_MANIFEST.json',{'files':manifest,'bytes':sum(x['bytes'] for x in manifest),'reproduction':'REPRODUCE.md; exact historical packet paths, seeds, source book pins and all scientific code hashes retained'})
 def c(reader,lang='pooled'):return pilot['cells'][reader+'_'+lang]
 def fmt(x):return ', '.join(map(str,x))
 anatomy_table=[]
 for arm in ['AS2_K0','AS2_LF4','ROT4_K0','ROT4_LF4','WORD_K0','WORD_LF4','MOVE8_K0','MOVE8_LF4','DIST12_K0','DIST12_LF4','BLOCK8_K0','BLOCK8_LF4']:
  rr=[next(r for r in a['summaries'] if r['step']==step and r['arm']==arm) for step in [337,345]]
  def dist(r):return '; '.join(k+':'+str(v) for k,v in r['offset_count_distribution'].items())
  anatomy_table.append(f"|{arm}|16/16; 16/16|{dist(rr[0])}|{dist(rr[1])}|0/16; 0/16|")
 forecast_table=[]
 for r in ['K0','LF4']:
  d=f['cells'][r+'_pooled'];o=c(r);n=c(r+'_NULL');forecast_table.append(f"|{r}|{d['run13']['hits']}/256 ({100*d['run13']['rate']:.2f}%)|{o['run13']}/8|{d['offset_floor']['hits']}/256 ({100*d['offset_floor']['rate']:.2f}%)|{o['offset_floor']}/8|{n['run13']}/8|{n['offset_floor']}/8|")
 pilot_table=[]
 for r in ['K0','LF4','K0_NULL','LF4_NULL']:
  d=c(r);pilot_table.append(f"|{r}|{fmt(d['six_floors'].values())}|{d['all_six']}/8|{d['mask']}/8|{d['median_S2']}|{d['median_E8']:.6f}|FAIL|")
 charged=verdict['checkpoint']['charged_seconds']
 text=f"""# Run13 and offset-floor theory — step 371, October 30, 2026

**PILOT_STOP. No readable unknown plaintext appeared or was sought.** The saved
sources supply a post-divergence 13-character common stretch in **384/384
original packets**, including E1/W1 in every packet, but ciphertext run13 is
**0/384**. Exact conditional theory passes all **256** N5–N8/A2–A3 toy cases
with zero mismatches. One frozen motif-preserving source law produces pilot
run13 in **4/8 K0 and 6/8 LF4**, and the offset floor in **8/8 for both**.
Its matched nulls give **3/8 and 6/8 run13**, exceeding the frozen <=1/8 rule.
The 32-group main is **NOT RUN under that binding rule**, not time-capped or
externally data-blocked. Both pilot card-v3 cohorts also fail.

**Scope and clock.** Owner/orchestrator Tier1, lane4, one serial scientific
worker. Start **2026-10-29T23:32:01Z** (October30 locally); hard limit12,600
charged awake seconds. On the owner-described nonsleeping Mac, UTC elapsed is
charged conservatively. Stage1 first checkpoint143.694s; completed endpoint
and motif refinements remain within its40-minute cap. Stage2 exact/saved-path
checkpoint773.508s is within60minutes. Final science/replay audit checkpoint
**{charged:.3f}s**, with closeout inside the same3.5-hour cap. CLOCK.jsonl has
before-stage and checkpoint receipts. No Eye array read/hash/fit or unknown-key
recovery was performed; only published card constants were references.

**Stage1: two different failures.** The exact canonical172/282 floor is the
maximum **number of distinct signed offsets on one fixed-orientation unordered
body pair**, threshold4. It is not the largest numerical displacement. All
saved canonical passages are authenticated in the original packet streams:
337 lane3,7,467,060 bytes;345 lane6,7,175,759 bytes. Both SHA256 pins match.
All384 originals /394,368 characters pass independent physical replay.

|Arm|Source run13,337;345|337 offset count:groups|345 offset count:groups|Cipher offset-floor hits,337;345|
|---|---|---|---|---|
{chr(10).join(anatomy_table)}

Every arm also supplies E1/W1 source run13 in16/16 for each cohort. Thus
SOURCE_STARVED does not describe the13-run failure. Before encryption, no
edited packet has four distinct offsets of literal copied stretches of length
>=24 on a pair. Reconstruction authenticates192 source-law baseline hashes.
Across those dependent plans, the replacement edit loses **467** previously
intact quotation events; only **25/372** previously intact forced body1
quotation occurrences remain exact. Body2's intact quotes remain. These are
repeated arm-dependent event counts, not independent samples. This identifies
damage to the intended2x2 copy geometry; it is not a theorem that arbitrary
source isomorphs require literal copies.

For every group the maximum-achieving pair(s), signed offset sets, largest
absolute displacement, source stretch counts and endpoint classes are in
[ANATOMY_ROWS.json](../results/run13_offset_floor_theory_20261030/ANATOMY_ROWS.json).
The complete passage endpoints and exact next-face/map-conflict witnesses are
ignored and pinned in the manifest. Across maximum-achieving pairs,242
passages end at body boundaries;2,893 end on unequal next inputs;283 on a
transported-reader conflict despite equal next inputs and synchronized reader
histories;60 on equal inputs with different LF4 histories. No endpoint's
conflict disappears when only that next emission's guard is removed. These
are exact local fixed-map counterfactuals, not inferred source edits or a
claim that guards never affect passage formation.

**Stage2: exact formula and what cycle type misses.** With E=D Delta, history
selected sites qL,qR, spare e, and previous faces in D coordinates vL,vR,
`l=(e if qL=vL else qL)` and
`j=(Delta(e) if Delta(qR)=vR else Delta(qR))`. Equality is exactly l=j;
`Delta'=U_a^-1 Delta U_b`, `vL'=U_a^-1(l)`, `vR'=U_a^-1(j)`.
The source/key/history lifted transfer adds a run register and a success flag;
it computes the union of all13-windows, retaining the shared quenched key.
No iid-pair, iid-output, mixing or uniform LF4 burn-in assumption is used.

In a covariant state, sigma=E D^-1 is a fixed realized-output bijection.
For a fixed left output word a13-run means some13-window's face set lies in
Fix(sigma). **Only under an additional independent uniform-conjugacy prior**,
a window using m distinct faces has exact probability `(f)_m/(83)_m`, f fixed
faces. Inclusion-exclusion over unions of those sets is exact; first/second
Bonferroni terms give certified bounds. Cycle type alone is insufficient for
TC8: two N83 transpositions of the same type can respectively avoid and hit
the read path, giving conditional probabilities1 and0. Compatible-history/
previous-face invariance is sufficient; word-dependent settling remains
explicit. This unifies and extends the task-named198/256/319/327/356 results,
without claiming a new cipher principle.

The independent physical killed-prefix recursion and relative transfer agree
in256 cases,77 with positive mass, covering **205,121,920** full-word
probability mass /732,670 surviving prefix nodes per representation. Complete
permutation enumeration checks **2,956,800** conjugacy cases /47,308,800
covariance ticks, with zero falling-factorial or union-event mismatches.
The saved N83 formula agrees on **13,824 pairs /1,478,784 tick predicates**.
Among23,288 source13-windows,13,253 are already covariant:9,239 have more
realized faces than available fixed faces, certifying failure, and4,014 fail
by their actual orientation. The remaining10,035 boundary/history windows
require the full transfer; all fail. Verdict **CIPHER_DESTROYS**, scoped to
these supplied source/key packets, not the whole persistent-deck family.

At N83 with at most32 moved sites, f>=51. Under the explicitly conditional
uniform-class reference,13 distinct reads give
`193601695/215022658437 = .00090037811088`. For36 single-window opportunities,
the union bound requires source supply rho>=3.08512, impossible; at least112
expected supplied opportunities are necessary at this q. This does not turn
overlapping windows into independent trials. Smaller realized face sets can
raise q sharply: m8 gives .01614379, m4 .13599112, m2 .37466941.
K0 and LF4 must use their own actual paths and boundary registers, not one
universal support-only probability.

**Stage3: one law, fixed before new draws.** PROTECTED_QUOTE_COMPLETION removes
optional background substitutions and BE3 edits from a common natural source
template, retaining only the exact mandatory opening-tree forks. Copy the
unchanged natural30-character quotation at donor offset210 twice at26,56 in
eight bodies, and29,64 in the longest remaining body4. The distances30/35
are inherited canonical copy distances; the phase difference3 matches LF4's
history length. Two copies per side minimally give the four offsets
3,38,-27,8. Every quotation token is protected. This replaces271's random
placement plan; it does not claim to preserve every old271 event.

The two close clades retain six one-fork common suffixes of lengths73–97,
giving **432 candidate13-windows per group**. A TC8 one-letter fork creates
Delta=T_a^-1 T_b with support<=32, unchanged by the common suffix. This is
the theory's reason for minimizing independent edits while retaining the
offset motif. Whole natural quotes and the reader's actual guarded paths are
used; no key, donor, source or output is selected for success.

The single law, exact key factories, fixed parameters, namespaces, thresholds
and success rule were sealed before the numerical forecast. The forecast
uses256 fresh groups,128EN/128FI, with both readers on each same source/key.
It is **Monte Carlo integration of exact conditional formulas**, with binomial
reference intervals; it is not a certified closed-form unconditional TC8
probability. No parameter sweep or outcome-driven source adjustment occurred.
The forecast and its null-preservation proof were sealed before the fresh
4EN/4FI pilot.

|Reader|Forecast run13|Pilot run13|Forecast offset floor|Pilot offset floor|Pilot null run13|Pilot null offset floor|
|---|---|---|---|---|---|---|
{chr(10).join(forecast_table)}

For a source mixture that supplies this **whole motif/sparse-fork package**
with probability rho, rho*q>=.1 suffices even ignoring all other successes.
The numerical q implies rho .15422 K0 / .14971 LF4; using the simultaneous
pooled lower reference bounds gives .17780 / .17164. This is not a universal
rate for arbitrary shared13-stretches. The point forecasts have95% reference
intervals [.58654,.70685] / [.60663,.72536]. Fixed0/16 baseline Fisher testing
at one-sided.05 needs>=7/32;80% power needs p>=.26988013 under an iid rate.
Stratified conservative forecast power is .999921 K0 / .999964 LF4 for run13,
and effectively1 for offsets. These are fixed-baseline model references;
books and reused motifs limit population claims, and readers are paired.

**Stage4 pilot and binding stop.** All forecast-consistency and power checks
pass, and both readers produce run13 and offset hits. Only the matched-null
checks fail the advancement gate:3/8 K0 and6/8 LF4 versus <=1/8. Main namespace371000000+
remains unused. Full pilot counts are descriptive:

|Arm|Six floor hits /8|All six /8|Mask /8|Median S2|Median E8|Card v3|
|---|---|---|---|---|---|---|
{chr(10).join(pilot_table)}

Floor order is passages/extras/distinct offsets/closures/noncommuting/triangle
agreements; thresholds18/13/4/69/119/25. Card-v3 uses canonical172 six scalar
containments, S2/E8 containment, each floor in ceil(.1*n), and zero doubles.
Both original pilots miss the S2 interval at66; all32 original/null masks
are zero and all have zero doubles. Language partitions, all six scalars,
ten supplemental card intervals and predictive tails are in PILOT.json.
The abundant shared source drives S2 far above the reference as well as
raising long runs; this is not DERIVED_LAW_WORKS.

Before pilot draws, the null invariant already certified preservation of a
forecast13-run in **162/256 K0 and163/256 LF4** packets. Every protected block
on both bodies receives the same face permutation P; a fully protected
literal-equality run therefore survives every accepted proposal and residual
shuffle. This is a deterministic packet-conditional proof, independent of
null mixing. It explains why this block null cannot supply useful separation
for many returns of this law. No failed null is silently replaced.

**Verification and limits.** Before the pilot, four supplied-key physical
instruments (both languages/readers) pass the entire serialized positive
13-run/four-offset/canonical-counter route; a corrupt physical packet and a
nonperiodic exact-prefix-tree negative are rejected. The negative control
initially changed only clocks>=25 and retained earlier genuine returns; it
was corrected before the forecast, with the initial protocol retained.
A factory rehearsal initially paired the wrong source alphabet and was
corrected to an alphabet-matched tape. These control failures are not theory
mismatches. They changed no source law, key prior or scientific threshold.

All512 forecast originals /525,824 characters and16 pilot originals /16,432
characters pass independent physical replay. All16 scientific nulls preserve
histograms, openings, protected blocks and no doubles; their2048-proposal
feasibility chains have no uniformity/mixing claim. All32 pilot records have
independent detectors and canonical172 counter comparisons. The256 forecast
groups and8 pilot groups have distinct source hashes and disjoint keys/sources.
Fresh seed reconstruction is byte-exact for **544 records**:33,110,114 forecast
bytes and1,789,267 pilot bytes. All scientific code, input and seal pins match.

Only this task's result/report/pending paths were written. Shared ledger/map,
README and AGENTS were untouched. No forbidden running-step content, private
fixture, historical Eye answer, game/save/login, download/install, external
research post/contact, unrelated-process intervention, settings or power/event
logs were used. Initial filename-only discovery was limited to notes/scripts;
scientific inputs were exact named files. Initial compilation inherited the
temporary-directory setting; compiler-internal temporary paths were not
audited. Subsequent commands and the reproduction recipe explicitly use
owned generated storage. Own nice+10 was denied; inherited priority was kept.
No helper remains. The98%-plus-certified-equivalence recovery gate is unchanged
and untested; no cipher SIGNAL, Tier2 promotion or recovery credit is claimed.

[Theory](../results/run13_offset_floor_theory_20261030/THEORY.md),
[protocol](../results/run13_offset_floor_theory_20261030/PROTOCOL.json),
[forecast seal](../results/run13_offset_floor_theory_20261030/FORECAST_SEAL.json),
[pilot](../results/run13_offset_floor_theory_20261030/PILOT.json),
[audit](../results/run13_offset_floor_theory_20261030/FINAL_AUDIT.json),
[reproduction](../results/run13_offset_floor_theory_20261030/REPRODUCE.md),
[bulk manifest](../results/run13_offset_floor_theory_20261030/GENERATED_MANIFEST.json).

NEXT: Construct and validate a per-body block null that preserves passage kernels,
the six structure floors and body histograms while allowing protected literal
13-runs to change. Requires new direction; not started here.
"""
 (ROOT/'notes/RUN13_OFFSET_FLOOR_THEORY_20261030.md').write_text(text)
 pending="""# Step371 Tier1 handoff — October30,2026

All saved source arms already contain a long shared stretch, but persistent deck differences destroy every candidate 13-window; the offset replacement edits also erase the planned repeated-copy geometry. One theory-derived quote-preserving law restores pilot runs and offsets, but overproduces S2 and its block null must preserve most protected equality runs, so the frozen pilot stops without a main or readable unknown plaintext.

|Tier1 / idea|Expected observation and test|Result and exact scope|
|---|---|---|
|371 anatomy: source supply versus deck survival|Authenticate337/345 saved packets; source stretches, per-group maximum distinct signed-offset counts and exact passage-ending events; no new cipher fit.|CIPHER_DESTROYS on saved prior:384/384 source13 including E1/W1,0/384 ciphertext13; max offsets1–2 versus4;192 baseline hash reconstructions,467 lost quotation events across dependent plans. No family exclusion.|
|371 exact conditional run functional|Full relative/history/previous-face transfer; fixed-set union functional under stated uniform-conjugacy prior; independent toys and saved N83 paths.|PASS:256 N5–N8/A2–A3 cases,205,121,920 word mass,2,956,800 conjugacy permutations,0 mismatches;13,824 N83 pairs/1,478,784 predicates agree.23,288 source windows all fail:9,239 fixed-face-count certificates,4,014 orientation failures,10,035 full boundary-transfer failures. Cycle type alone does not identify TC8 probability.|
|371 PROTECTED_QUOTE_COMPLETION, single derived source law|Minimal mandatory forks, no independent edits, two intact natural30-token quotes, one shifted carrier; unchanged TC8 K0/LF4; forecast256 then fresh4EN/4FI pilot with own block nulls.|PILOT_STOP: forecast run13 .64844/.66797, offset .98438/.93359; pilot run4/8,6/8 and offsets8/8 each; null run3/8,6/8 exceeds frozen<=1/8. Six floors8/8/8/8/8/6 K0 and8/8/8/8/8/4 LF4; masks0; S2 medians460.5/312.5; both card-v3 FAIL.32-group main NOT RUN. Forecast is numerical integration, not closed-form population proof.|
|371 protected-return null invariant|Derive whether common block relabelling can change a fully protected literal equality run; seal before pilot.|Deterministic preservation proof: forecast162/256 K0 and163/256 LF4 must retain run13 under every feasible null draw. This null cannot separate many returns of this law; no replacement null or source tuning was attempted.|

No Eye read/hash/fit, readable unknown plaintext, new cipher SIGNAL, Tier2 or recovery-gate credit. Shared files unchanged; one serial worker; all544 forecast/pilot packet records reconstruct byte-for-byte; exact report: [RUN13_OFFSET_FLOOR_THEORY_20261030.md](../RUN13_OFFSET_FLOOR_THEORY_20261030.md).

NEXT: Construct and validate a per-body block null that preserves passage kernels, the six structure floors and body histograms while allowing protected literal13-runs to change. Requires new direction; not started here.
"""
 (ROOT/'notes/pending/step371_IDEAS_ROWS.md').write_text(pending)
 print(json.dumps({'verdict':verdict['primary'],'charged_seconds':charged,'manifest_files':len(manifest),'manifest_bytes':sum(x['bytes'] for x in manifest),'code_pins':len(pins),'source_geometry':dict(geometry)}))
if __name__=='__main__':main()
