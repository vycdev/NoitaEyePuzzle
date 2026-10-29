from common import *
import run,fold
from report import scientific_text,cases_csv

def main():
 clock('Delivery before report and compact exports');run.checkpins()
 screen=read('SCREEN.json');pilot=read('PILOT.json');cap=read('CAPABILITY.json');cat=read('CATALOG.json')
 ss=rows(GEN/'screen_scores.jsonl');profile={}
 for a in ['TB3',*ARMS]:
  group=[s for s in ss if s['id']==a];counts=[sum(s['lag_counts'][k] for s in group) for k in range(64)];op=[sum(s['opportunities'][k] for s in group) for k in range(64)]
  profile[a]=dict(n=len(group),counts64=counts,opportunities64=op,rates64=[c/o if o else None for c,o in zip(counts,op)],bin_counts=screen['cells'][a]['pooled_counts'],bin_opportunities=screen['cells'][a]['pooled_opportunities'],bin_rates=screen['cells'][a]['pooled_rates'])
 save('LAG_PROFILE.json',dict(status='PASS',scope='Post-seal compact export of frozen counts; no new endpoint',arms=profile));(OUT/'CASES.csv').write_text(cases_csv(ss))
 # Create note before adding its research-map evidence path.
 note=ROOT/'notes/MARATHON18_LATE_RESYNC_20261029.md';note.touch(exist_ok=True)
 totals=fold.publish();used=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
 head='''# Marathon18: delayed re-synchronisation — October29,2026

**Verdict NONE. No readable Eye text appeared or was sought.** All four frozen mechanisms lowered median E8, but all four failed all six structure floors. No arm advanced, so the32-pair binding pilot did not run. This is a finite synthetic mechanism screen, with no Eye fit, recovery-gate credit, new cipher SIGNAL, Tier2 promotion or family exclusion.

Owner/orchestrator step271, lane1, namespace271000000. UTC start **2026-10-29T19:21:32Z**; cap12,600 measured-awake seconds. Elapsed UTC is conservatively charged as awake on the owner-described never-sleep Mac. CLOCK.jsonl records stage starts and checkpoints. One serial worker and numerical pools1; no subagents or detached helpers. Scientific stages and clean regeneration finished at **796.074 seconds**; the additional independent detector audit finished at902.346 seconds. Closeout remains inside the same cap.

## Ideas, overlap and pre-draw freeze

**24 ideas,18 scoped new**, from six reasoning personas: Lua serialization programmer, close-up packet culler, contraction dynamical-systems researcher, finite-state morphologist, network resynchronisation engineer, and puzzle-hunt extraction setter. These are six perspectives used by one executor. CATALOG.json gives every idea's exact nearest repository prior, proposed delayed mechanism, falsifier and cheapness×plausibility rank. Novelty is scoped to the concrete transition law, not worldwide cipher invention. RP16 is explicitly a finite-memory extension, not a new expiry principle; unlike EX16/CR/PQ it drops the common-clock bank and reconstructs only the ordered last16 full TB3 actions from D0. Unselected ideas have0 executions and0 negative coverage.

The required260/252/248/214/238/198/239/263 notes and the authorized ledger/map informed the design. IDEA_SEAL.json sealed the catalogue and exact generators before any new fixture or study packet. STUDY_SEAL.json then pinned code, inputs, power, source support and rehearsals before the first fresh screen group. SCREEN_CLOSED_SEAL.json closes packet and score files before arm/reference aggregation. Historical published scalars and saved development outcomes were exposed; no technical blinding is claimed.

The four frozen arms are:

- **RA12, temporary read atlas:** persistent TC8 deck with the paired shuffle/read bank and cross probability.015673386. A keyed dense independent permutation inside each inherited41/42 reservoir is selected by the last12 decoded letters. Read through this temporary chart, discard it, then apply the semantic TC8 action to the clean persistent deck.
- **RP16, rolling deck:** before each emission reconstruct D0 composed with the full inherited TB3 actions for the last16 real decoded letters, oldest first. Push/pop the FIFO; there is no persistent common-clock deck.
- **FA16, nondeck affine register:** retain a16-letter FIFO and two F83 affine coefficients. Each letter has keyed alpha∈1..82 and beta∈0..82. The oldest-first noncommutative pull product transforms inherited reader coordinates, with the inherited deck supplying the label scramble. No full evolving deck is stored.
- **SR12, nondeck syndrome register:** the12 decoded symbols, initially alphabet-size sentinels, give sum(2^i*h[i]) mod83. That residue selects one of83 keyed independent within-reservoir charts; emit through the fixed scrambled deck. Only the FIFO persists.

All use the same frozen ephemeral previous-label exclusion: if the previous output is in the current injective read bank, swap its chart entry with the lowest numerical nonreader site. The decoder reconstructs that chart from decoded history and the last output. This guarantees no adjacent doubles and preserves injectivity at every plaintext branch. The FIFO auxiliary state forgets older inputs after12/16 shared letters. **Complete-state coalescence is not proved:** RA12 retains its persistent deck, and previous-output guard state can prolong a transient in the finite-memory arms. Covariance after buffer alignment additionally requires compatible guard states. This is a limitation of the proposed mechanisms, not a universal healing theorem.

## Source, controls and capability

Every arm and its TB3-S0 matched control share the identical realized arm-A+BE(3) plaintext and inherited base key in each group. The nine pinned public books, normalization, opening tree and source conditioning are unchanged; fresh BE3 randomness uses namespace271. There is no source-law rescue, copy-dose change, score-dependent rejection or per-arm replacement. Sixteen groups,8 English/8 Finnish, yield64 candidate packets plus16 reused matched TB3 packets. Arm comparisons share those16 groups and are dependent.

SOURCE_SUPPORT.json verifies32 original saved plans by replaying the exact base source, key, accepted/rejected BE3 plans and ciphertext. Every realized source proposal has positive probability, and the accepted plan survives the actual hard alphabet/length/tree conditions. Last-write-wins BE3 can overwrite earlier motifs; no nonexistent mandatory-motif likelihood is imposed. This addresses the212 zero-source-support failure. It does not assert population frequency for the encoder structure floors.

Preparation used234's authenticated lane8 TB3 packet stream read-only. All160 fixed saved-source fixture packets independently scatter-decode and re-encrypt,164,320 characters. Independent E8/S2/lag/bin/b/C6/155 checks cover20 fixtures. Before the scientific seal, the production screen flags, sign tails, Holm ties/strict boundaries, actual finalizer PASS/missing/corrupt/duplicate branches, controller POWER STOP/NONE/PILOT READY/CANDIDATE branches and one/two-arm report exporters were rehearsed. REHEARSAL.json and EXPORT_REHEARSAL.json retain these receipts.

The binding test is the exact one-sided paired sign test for TB3-minus-arm E8, using exact rational signs and removing ties; Holm corrects only advanced arms, at most2, with strict alpha.01. Independent-group exchangeable direction signs are a null assumption, not a consequence of matching two encoder priors. Capability uses a conservative first Holm factor2. A known late-shift count plant moves stochastically rounded.10*S2 early returns into available9–32 opportunities, preserving S2 and clipping at zero. It is a measurement fixture, not a physically realized cipher or an estimate of the new arms' variance.

**Capability:2048/2048 detected at n32; power1.000000, one-sided95% lower.998538.** Mean actual E8 decrement is.0995294 after finite-count rounding/clipping. Every replicate has32 nonzero signs. Each actual fixed32 saved arm/reference comparison also has0 ties: raw attainable floor2^-32=2.32830644e-10; worst Holm2 floor **4.65661287e-10**, below.01. The TB3 self-control has32 ties and floor1. PHYSICAL_POSITIVE_CONTROL.json separately confirms response to an altered, no-double ciphertext array; that physical fixture does not claim an exact.10 effect. None of these controls proves80% power for arbitrary noisy encoder changes.

'''
 science=scientific_text(screen,pilot,cap).replace('SCREEN.json retains all64 lags and the pooled bin denominators through the per-packet CASES.csv/ignored scores, plus EN/FI summaries.','The ignored per-packet scores retain all64 lags; LAG_PROFILE.json compactly exports their per-arm counts, opportunities and rates. SCREEN.json retains pooled bin denominators and EN/FI summaries.')
 tail=f'''
## Verification, limitations and delivery

All **80 fresh packets /82,160 characters** pass independent physical scatter decode and re-encryption. A fixed20-packet subset independently reproduces E8, S2, every lag count/opportunity, bins, exact b/C6 and runs. Every packet and score regenerated byte for byte in a clean destination, and the complete summary matched exactly. SCREEN_VALIDATION.json and SCREEN_REGENERATION.json retain receipts.

The all-zero structure counts are linked failures: all new arms have no canonical passage, so derived offset/closure/map floors cannot pass. They are not six independent refutations. After the closed study, audit.py added a direct rebuild-from-scratch detector on20 fixed packets; it matches the canonical maps and independent structure recount, including nonzero TB3 positives. It also independently verifies all80 summary count vectors and reported flags. This is a disclosed post-seal validation addition. Frozen scientific code, model, source, thresholds, arm selection and outcomes never changed. The report corrects only the frozen renderer's sentence about where64-lag data are stored; LAG_PROFILE.json is an additional compact export of existing counts.

Late equality runs do not rescue the required nonliteral isomorph structure: RP16/FA16/SR12 produce any-pair13-runs in3/2/4 of16 packets, while every arm still fails all six floors. The detector requires maximal bijective spans of at least24 symbols, at least3 repeated constraints, and at most25% literal equality. This distinction is why simple forgetting can create long literal returns without the required passage maps. No selected run p-value or Eye probability is inferred. No arm's binding pilot was drawn, so pilot p-values and CANDIDATE verdicts are unavailable rather than zero.

Lane1 folded **{totals[0]} handoffs /{totals[1]} new research rows** at the recorded origin snapshot, including263 and all other then-present handoffs. Original caveats and unfinished stages remain verbatim, relative links are repaired, and integrated pending files are removed. LEDGER_FOLD.json preserves source hashes, commits, counts and full integrated text; its no-op replay verifies idempotence. README, IDEAS and the existing research-map node carry the fold and this marathon. No new Completed section was added to AGENTS.md.

The explicit Stage5 all-handoffs instruction is treated as administrative permission to fold pending text from excluded step IDs. No linked scientific result, table, implementation or bulk file from256/187/261/262/264/265/270 was opened, hashed or used in this experiment. Git synchronization transports other-lane commits without scientific inspection. All experimental inputs are synthetic or public corpora; only already-published Eye scalars are targets. No Eye file/read/hash/key fit, private Finnish fixture, historical Eye answer, broad scratch/results/raw/truth search, game/save/login, installation/download, external research post/contact, other-process intervention, settings/power change or event-log access occurred. All writes and caches remain in this repository. The98%-plus-certified-equivalence owner gate is unchanged and unpassed.

[Reproduction](../results/marathon18_late_resync_20261029/REPRODUCE.md), [case table](../results/marathon18_late_resync_20261029/CASES.csv), [full lag profile](../results/marathon18_late_resync_20261029/LAG_PROFILE.json), [independent audit](../results/marathon18_late_resync_20261029/INDEPENDENT_AUDIT.json), [clock](../results/marathon18_late_resync_20261029/CLOCK.jsonl), and [bulk manifest](../results/marathon18_late_resync_20261029/GENERATED_MANIFEST.json) provide compact receipts. Report assembly checkpoint:{used:.3f} charged seconds. Build/map tests and staged artifact-budget checks are in CHECKS.json.

NEXT: Test the unrun WC sparse rolling temporary read chart, with two reader-bearing transpositions per queue letter and a12-letter buffer, against matched TB3 synthetic groups; freeze settings and preserve short-passage floors before a binding pilot.
'''
 note.write_text(head+science+tail)
 if (OUT/'SCIENCE.md').exists():(OUT/'SCIENCE.md').unlink()
 save('POSTSEAL_DISCLOSURE.json',dict(status='PASS',scientific_pin_changes=[],additions=['audit.py independent direct detector supplement','LAG_PROFILE.json compact count export','reproduce.py non-destructive delivery helper','fold.py administrative ledger ingestion','deliver.py report assembly'],editorial='Corrected report storage-location sentence; no measurement or decision changes.',implementation_preseal='PATH lacked python alias; explicit authorized venv interpreter used. No failed study packet or scientific setting correction.'))
 save('OPERATIONAL.json',dict(status='PASS',nice=os.getpriority(os.PRIO_PROCESS,0),workers=1,numerical_pools=1,helper_processes_remaining=0,python=sys.executable))
 files=[]
 for p in sorted(GEN.rglob('*')):
  if p.is_file():files.append(pin(p))
 save('GENERATED_MANIFEST.json',dict(status='PASS',files=files,regeneration='REPRODUCE.md',bytes=sum(x['bytes'] for x in files)))
 clock('Delivery report and ledger checkpoint')
 print(json.dumps(dict(fold_handoffs=totals[0],fold_rows=totals[1],generated_files=len(files),generated_bytes=sum(x['bytes'] for x in files))))
if __name__=='__main__':main()
