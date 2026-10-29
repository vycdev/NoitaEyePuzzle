"""Record step122's theory conclusions and preserve all folded handoff rows."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[2]
summary='''On October 29, 2026, we combined thirty lane handoffs containing seventy-four research rows and studied what a steady return rate can reveal.
A single changed letter can produce steady returns, so that pattern alone does not reveal how many physical sites changed or how many later letters differ.
Of 157 simulation settings, 133 met the strict comparison in every lag bin and 24 failed it, with every failure retained.
The two-group deck with short source edits remains a conditional lead, while later lane checks still fail to explain the full return shape.
No readable Eye text appeared, and the next test should measure whether return patterns identify the hidden letter actions when other parts of the cipher are given.
'''
block='''## Flat return-rate theory — October 29, 2026

Owner/orchestrator step122/lane1, synthetic Tier1. [Report](FLAT_HAZARD_THEORY_20261029.md), [complete validation review](../results/flat_hazard_theory_20261029/VALIDATION_REVIEW.json), [conditional table](../results/flat_hazard_theory_20261029/CONSTRAINT_TABLE.csv). No Eye array read/hash/fit, readable text, cipher SIGNAL, recovery-gate credit or Tier2 promotion. Every >2SE application is marked WRONG_BY_REQUIRED_2SE_RULE; no universal simulation PASS is claimed.

| Date / tier / ID | Hypothesis and expected observation | Test | Result and numerical receipt | Limits |
| --- | --- | --- | --- | --- |
|2026-10-29 / Tier1 / FHT122-law|Shared-letter conjugation gives an exact fixed-key return first moment.|83-site membership vector and6889-entry H;8keys,870distinct letter pairs each,112tiny histories.|NOTHING / exact finite PASS;6960physical unequal-letter updates and all shared-path checks agree.|IID source or augmented source state required; support count alone is not Markov; no action recovery.|
|2026-10-29 / Tier1 / FHT122-TC|TC support exchange may create an almost flat elevated rate.|Exact fresh-action kF kernel,6profiles x4m,4000physical pairs/cell.|UNCLEAR / mean identity error<=5.69e-14;rho .95449–.96319;17/24cells every-bin2SE,7fail.|Fresh unconditioned S/T/readers,not fixed-letter rejected-key prior; k78 may require several earlier edits.|
|2026-10-29 / Tier1 / FHT122-MC|Analytic return means should match physical simulation in every declared bin.|157cells,4000independent pair/packet units each;5bins;whole-packet SE for related pairs.|UNCLEAR / required-rule FAIL:133/157cells pass,24cells/25of785bins wrong under2SE rule,maxabsz2.87426;5108000pair windows.|No changed thresholds,seeds or reruns; exact proofs separately audited; no blanket formula validation.|
|2026-10-29 / Tier1 / FHT122-region|A declared source/key grid may match all four published window32 bins.|32fixed-key cells,4000nine-body packets each,36coupled pairs,2000/2000split-conformal.|UNCLEAR /8/32compatible;uniform8L3/4,20L1;TC8L3/4,12L3/4,20L1;all8formula checks pass.|One key per family/m,uniform30-token tree source;not historical armA,not a source-independent parameter bracket;4of8retain64-bin comparison.|
|2026-10-29 / Tier1 / FHT122-single|One legal fork may produce flat returns without later differences.|Legal m8/12/16/20 uniform+TC witnesses withk3;additionaluniform20k78;4000pairs each.|NOTHING / pathwise equality equals fixed-reader choice onall36000pairs;flatp1/16,0lateredits;7/9every-bin2SE,2fail.|Artificial two-letter source and unusual keys;logical existence only,not full Eye explanation.|
|2026-10-29 / Tier1 / FHT122-bits|A valid stationary-reader assumption would restrict support choices.|Exact iid total+shape proxy95 rule; parity/distance counts;5040global+144class permutations.|UNCLEAR / globalmixk77–79,m20only,28.605supportbits or22.230after83rotations;unconditionalbounds77.605/82.908/~83/~83bits.|Flatness alone gives no lowerk bound or this reduction; support bits are not key entropy; no actual solver domain pruned.|
|2026-10-29 / Tier1 / FHT122-geometry|Published pair censoring must be accounted for before a rate comparison.|All36published lengths/prefixes,windows16/32/64.|NOTHING /576/1152/2304opportunities,0censor,minavailable73;window32rate.0572917,late64half.0147569.|Published constants only;flat applieswindow32;initial35-entry/group transcription stopped before scores and was corrected prospectively for table.|
|2026-10-29 / Tier1 / FHT122-fold|Shared ledger must retain lane verdicts and stops.|Fold30handoffs/74rows with original hashes,including late119/121/124–140;source reports linked.|NOTHING / documentation only;113proceduralINCOMPLETE,114WEAK,111WINDOW-STABLE,112/115/117stops preserved alongside qualified later followups.|No rerun or retrospective gate credit;AGENTS unchanged.|

NEXT: Measure action-key identifiability with S and readers supplied on fresh TC+BE(3) differential-return plants against same-source wrong-key and lag-only controls.

'''
p=R/'notes/IDEAS.md';s=p.read_text();s=s[s.index('## '):];p.write_text(summary+'\n'+block+s)
p=R/'data/research-map.json';d=json.loads(p.read_text());n=next(x for x in d['nodes'] if x['id']=='fingerprint-catalogue')
obs=' Step122 synthetic flat-rate theory:exact83membership/6889H recursions;6960physical unequal-letter checks pass;freshTCsupportkernelmeanerror5.69e-14. MonteCarlo133/157cells all-bin2SE,24cells25/785bins fail(maxz2.87426),allflaggedWRONGunderrequiredrule,no universalPASS. 32fixed-key/source coupled cells128000packets/4608000pairwindows,8window32compatible,all8formulaPASS. Legal singleforkk3witnessesallm/familiesflat1/16,plusuniform20k78;flatnessdoesnotforcefurtheredits. IIDglobalstationaryonlyk77–79,m20,28.605supportbits(22.230rotationquotient);noactualsupportinference. Total30handoffs74rowsfolded;allstop/qualifiedreadingspreserved.'
n['observed']+=obs
n['limits']+=' Step122 uses published Eye constants only and no Eye arrays. Its conditional prediction sets use one key per family/m and an artificial uniform-token prefix-tree source, not the historical corpus prior. Every strict2SE failure remains failed; no seed replacement. Flat occupancy is not automatically a first-return hazard. Stationary support-bit reduction requires an independently justified reader/mixing law; explicitk3legal witnesses prevent a universal lower bound.'
n['next']='Measure action-key identifiability with S and readers supplied on fresh TC+BE(3) differential-return plants against same-source wrong-key and lag-only controls; do not fit Eye keys or prune actual support domains from the conditional stationary proxy.'
for label,path in [('Flat-rate theory and single-fork verdict','notes/FLAT_HAZARD_THEORY_20261029.md'),('Every Monte Carlo cell including failed2SE applications','results/flat_hazard_theory_20261029/VALIDATION_REVIEW.json'),('Conditional coupled32-cell table','results/flat_hazard_theory_20261029/CONSTRAINT_TABLE.csv'),('Exact finite physical/permutation audit','results/flat_hazard_theory_20261029/INDEPENDENT_FINITE_AUDIT.json')]:n['evidence'].append({'path':path,'label':label})
d['history'].insert(0,{'date':'2026-10-29','summary':obs.strip()});p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
(R/'README.md').write_text('''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** The [flat return-rate study](notes/FLAT_HAZARD_THEORY_20261029.md) derives exact conditional deck-difference recursions and shows that a single fork can produce flat returns. Support size cannot be inferred from flatness alone. Of157 synthetic settings,133 pass every lag bin within two standard errors;24 fail the required rule and remain failed. Eight of32 declared coupled source/key cells match the published window32 bins conditionally; no Eye input was read or fitted.

Lane1 folded30 handoffs containing74 research rows into the [idea ledger](notes/IDEAS.md), preserving incomplete audits, failed pilots and qualified leads. The [research map](research-map.html) links the evidence and remaining limits. The owner's [98% plus certified-equivalence recovery gate](AGENTS.md) is unchanged; no recovery gate was passed.

Next proposed task: measure action-key identifiability with the common shuffle and readers supplied on fresh TC+BE(3) plants, against same-source wrong-key and lag-only controls.

Historical research, corrections and reproduction receipts remain in the [ledger](notes/IDEAS.md), [research map](research-map.html) and [frozen report](REPORT.md). Generated bulk is ignored and accompanied by manifests and reproduction commands. No external research post was made.

Build the map with `python scripts/build_research_map.py` and check it with `node tests/test_research_map.cjs`.
''')
print('Recorded 8 step122 Tier1 rows; preserved 74 folded rows and five-sentence daily summary.')
