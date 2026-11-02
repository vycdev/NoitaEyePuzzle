"""Publish compact receipts and the lane-owned report/pending rows."""
from common868 import *
from report868 import render
import statistics
clock('delivery_before')
A=read(D/'MAIN_A.json');B=read(D/'MAIN_B.json');PA=read(D/'PILOT_A.json');PB=read(D/'PILOT_B.json');ref=read(D/'REFERENCE_I_ARC.json');supp=read(D/'SUPPLEMENT.json')['groups'];validation=read(D/'VALIDATION.json')
assert validation['status']=='PASS'and PA['pilot_pass']and PB['pilot_pass']
assert not A['descriptive_match']and not B['descriptive_match']
for p in read(D/'PRE_MAIN_PINS.json')['code']:
 if p['path'].endswith('/study868.py'):assert sha(ROOT/p['path'])==read(D/'PRE_MAIN_REPAIR_PINS.json')['after_sha256']
 else:assert sha(ROOT/p['path'])==p['sha256'],p['path']
# Independently recompute every printed mean and median from raw rows, avoiding
# the report reduction's NumPy implementation.
printed=0
for screen,z in [('A',A),('B',B)]:
 rows=[json.loads(s)for s in(G/('main_'+screen)/'rows.jsonl').open()]
 for arm,g in z['groups'].items():
  rr=[r for r in rows if r['arm']==arm]
  for i in range(11):assert statistics.mean(r['gap_counts'][i]for r in rr)==g['mean_gaps'][i];printed+=1
  for f,v in g['mean'].items():assert abs(statistics.mean(r[f]for r in rr)-v)<1e-12;printed+=1
  for f,v in g['median'].items():assert statistics.median(r[f]for r in rr)==v;printed+=1
write(D/'PUBLICATION_CHECK.json',dict(status='PASS',independent_summary_cells=printed,code_pins_match=True,only_pre_main_code_repair='documented Path parentheses',readable_unknown_text=False,weights_change={'Unknown':0,'Context':0,'Letter-dependent':0},cadence_credit=True))
rows=[(1,'S1','NEW','Repulsive/attractive coloring on copy quotient','NOTHING for joint target; gap2=4.59, gap4=21.62, closures=32.56; S2 median13'),(2,'G1','EXTENSION','Word-boundary card quarantine','NOTHING for joint target; gap2=3.10, gap3=20.08, gap4=8.05; 2/256 joint vs4 null'),(3,'S2','NEW','Non-backtracking square walk on83 vertices','UNSTARTED'),(4,'C1','NEW','Bidirectional straight-line copy grammar','UNSTARTED'),(5,'C2','NEW','Anti-match source parser','UNSTARTED'),(6,'G3','NEW','Hash-consed procedural room strings','UNSTARTED'),(7,'P1','NEW','Opening-mask run lengths as a separate key-hint channel','UNSTARTED'),(8,'H2','NEW','Reverse-paired nomenclator strip source law','UNSTARTED'),(9,'P3','EXTENSION','Chart atlas with one clue transition','UNSTARTED'),(10,'P2','EXTENSION','Four-character editorial repair','UNSTARTED'),(11,'H1','EXTENSION','Four-column disrupted homophone route','UNSTARTED'),(12,'C3','EXTENSION','Symmetric reference-distance histogram','UNSTARTED'),(13,'H3','EXTENSION','Cancellation bookends around four-letter groups','UNSTARTED'),(14,'G2','EXTENSION','Rejection consumes shared world RNG','UNSTARTED'),(15,'S3','NEW','Rotor-router with one broken rotor','UNSTARTED')]
summary='No readable Eye text appeared; one executor generated15 ranked proposals with8 scoped new and completed two64-case pilots plus two256-case fresh screens. Both pilots passed and the marathon counts for the review cadence, but neither screen explains gap2, gap4 and closures together above its own null, so Unknown, Context and Letter-dependent weights all move0.'
pending='# Step868 / Marathon50 / lane3 pending Tier1 rows\n\n'+summary+'\n\n|Rank|ID|Novelty|Hypothesis|Result|\n|---:|---|---|---|---|\n'+''.join(f'|{rank}|868-{ident}|{novel}|{hyp}|{result}|\n'for rank,ident,novel,hyp,result in rows)+'\nNearest priors, predictions, scores and narrow-grep scope are recorded in [PROPOSALS](../../results/marathon50_20261102/PROPOSALS.md). Full report: [MARATHON50](../MARATHON50_20261102.md). No SIGNAL, Tier2, family exclusion, actual-input recovery or gate credit. The98%+proven-equivalence gate remains unchanged and unused. Shared ledgers/map/README/AGENTS were not edited.\n\nNEXT: Test a map-free bidirectional copy grammar with the frozen lag-2/4 coloring law.\n'
(ROOT/'notes/pending/step868_IDEAS_ROWS.md').write_text(pending)
q=A['groups']['QUARANTINE'];p=B['groups']['POTTS'];ia=A['groups']['I_ARC'];qa=A['comparisons']['QUARANTINE:QUARANTINE_NULL']['primary_joint'];bp=B['comparisons']['POTTS:POTTS_NULL']['primary_joint']
short='|Reference/arm|n|gaps2..12 (means for synthetic)|\n|---|---:|---|\n|Eye receipt|1|5,9,26,11,12,12,11,18,11,10,7|\n|Historical I_ARC787|4096|'+', '.join(f'{v:.2f}'for v in ref['mean_gaps'])+'|\n'
for name,z in [('Fresh I_ARC',ia),('Quarantine',q),('Potts',p),('Potts own null',B['groups']['POTTS_NULL']),('Uniform quotient',B['groups']['UNIFORM'])]:short+='|'+name+'|'+str(z['n'])+'|'+', '.join(f'{v:.2f}'for v in z['mean_gaps'])+'|\n'
compare='|Reference/arm|raw closures mean / median|R median|S2 median|bins median|Omega median|CMm5|LATE5|\n|---|---|---:|---:|---|---:|---:|---:|\n|Eye|69 /69|363|66|4,11,17,34,17|0.4545|yes|yes|\n'
compare+=f"|Historical I_ARC787|{ref['mean']['closures']:.2f} /{ref['median']['closures']:.0f} (capped69)|{ref['median']['R']:.0f}|{ref['median']['S2']:.0f}|{ref['median_bins']}|{ref['median']['Omega']:.4f}|191/4096|1190/4096|\n"
for name,z in [('Fresh I_ARC',ia),('Quarantine',q),('Potts',p),('Potts own null',B['groups']['POTTS_NULL']),('Uniform quotient',B['groups']['UNIFORM'])]:compare+=f"|{name}|{z['mean']['closures']:.2f} /{z['median']['closures']:.0f}|{z['median']['R']:.1f}|{z['median']['S2']:.1f}|{z['median_bins']}|{z['median']['Omega']:.4f}|{z['events']['CMm5']['k']}/256|{z['events']['LATE5']['k']}/256|\n"
text=f'''# Marathon50: short-gap mechanisms do not explain the joint pattern

No readable Eye or other unknown text appeared. **Both screens finished with
passed pilots, so step868 counts for the review cadence under the November2
owner rule.** There are15 ranked proposals,8 scoped NEW and7 extensions, from
the five requested perspectives of one executor. No agents were used. Neither
screen meets the frozen joint target. **Weights: Unknown0, Context0,
Letter-dependent0.** No SIGNAL, Tier2, family exclusion or recovery credit.

Start **2026-11-02T00:05:55Z**. Stage1 finished at00:11:23.976Z after328.976
charged awake seconds, below45minutes. Stage2 finished at00:17:39.669Z.
The fresh A main took120.942seconds; B took64.645seconds, each below60minutes.
All time is elapsed UTC charged awake under the owner's never-sleeps contract.
Clocks before each stage and checkpoints after each are in
[CLOCK](../results/marathon50_20261102/CLOCK.jsonl). Validation finished at
00:21:41.890Z,946.890seconds after start; delivery remains inside the same3.5h cap.

## Catalogue and selection

The [ranked proposals](../results/marathon50_20261102/PROPOSALS.md) contain each
prediction, nearest prior, scoped novelty rationale and cheapness/plausibility
priority. All13 unrun proposals are **UNSTARTED** in both that catalogue and
[the lane-owned pending rows](pending/step868_IDEAS_ROWS.md). The roles were the
weekend Lua/C++/world-RNG programmer, solvable-puzzle designer, pen-and-paper
cipher historian, compression engineer and no-message skeptic. None is one of
M49's four roles or twelve proposals. A focused search used only IDEAS.md,
research-map.json and the named prior files; full narrow-search hits are in
ignored generated storage with a manifest. Novelty is scoped to the stated
mechanisms and these local records, not a claim of worldwide novelty.

The selected concrete encoder is deliberately an extension: an output-card
quarantine added to I_ARC. The new generator is a finite-range83-color Potts
model on a supplied copy quotient. Both were selected before pilots; no fallback
was needed. [PROTOCOL](../results/marathon50_20261102/PROTOCOL.json) fixes the
rules, cohorts, nulls, seeds, metrics, tolerances and success rule. The bands
2..8 for gap2,18..34 for gap4 and55..83 exact raw closures are descriptive
predeclared tolerances around exposed targets5/26/69, not a fresh Eye test.

## Screen A: quarantine after a non-space character

Fresh public EN/FI order-three SB3L sources are generated from nine pinned books,
with the inherited copied passages, settled lead-ins and first32-clock ties.
A complete post-fork no24 check rejects before any key or measurement. There
were **0 source rejections** in either cohort; main is128EN/128FI. Keys use the
I_ARC law: an independent27/30-site bank on C83, first14 reader-side/13 other-side
support sites, three disjoint swaps on each side, FIFO3 and a rotating reader.
The fresh base uses its own deterministic RNG implementation of that law, not
historical787 key seeds; historical rows are never pooled with these draws.

Before reading, move the preceding output card outside the readable bank and
also move the penultimate output unless the previous decoded character was a
space. Each offending card swaps with the first nonreader slot containing no
banned card. The rule is causal, has no fitted parameter and has a separate
label-position decoder. Every generated body decoded exactly. The cardinality
of the83-card permutation stays fixed; no double is permitted. Output relabeling
covariance was tested as a lawful control, never used as a null.

The64-case pilot lowered gap2 in64/64 pairs (p=5.421e-20), passing the fixed
instrument rule. In the256-case main it lowered gap2 in256/256 pairs
(p=8.636e-78), from19.09 to3.10. It sends the excess into **gap3=20.08** while
**gap4 falls from13.59 to8.05**, against Eye9 and26. Omega rises to.5570,
against.4545. Its joint band hit count is2/256 versus4/256 own null; paired
wins/losses1/3, p=.9375. CMm5 is5/256 versus0 own null (p=.03125), does not meet the
fixed p<.01 comparison rule. This is a useful negative screen of this precise
quarantine rule, not a rejection of all output-dependent encoders.

## Screen B: message-free repulsive/attractive coloring

Each suffix position belongs to the quotient supplied by the committed passage
classes; each body has an independent random symbol chart. Openings are a
separately generated proper coloring of the public prefix tree. On each distinct
quotient edge, adjacent equality is forbidden, lag2 equality has weight1/4 and
lag4 equality has weight2.200 random-scan Metropolis sweeps start from a greedy
proper coloring. The reference has identical geometry/charts/prefixes/sweep count
and weights1 for lag2/4. This is a fully specified finite random algorithm;
there is **no equilibrium or mixing claim**, and it carries no plaintext.
The copied geometry is an input, not a prediction of the generator.

The pilot lowers gap2 in61 versus2 pairs (p=2.187e-16) and raises gap4 in52
versus10 (p=2.857e-8): both predeclared tests pass. In the main, gap2=4.59 and
gap4=21.62, versus uniform12.30/12.04 and own-null9.38/15.47. The effects persist
above the real residual null (p=2.393e-62 and2.339e-48). But raw closures average
**32.56**, not69, and S2 median is**13**, not66. CMm5 and LATE5 are both0/256.
The joint-band count11/256 versus3/256 own null has wins/losses10/2,
p=.019287, fails.01 and is below the predeclared10% frequency. It also misses
gap9 (11.18 versus18). Thus it does not jointly reproduce the listed unexplained
facts even with the copy geometry supplied. Any future point award must first
remove that supplied-geometry obligation as well as pass the joint rule.

## Full numerical comparison

{short}
{compare}

Historical787's raw-closure counter saturates at69, whereas every fresh count
above is exact and below100000. For comparable truncation, fresh mean min(raw,69)
is31.42 for I_ARC,33.11 for quarantine,27.18 for Potts and its own-null35.74;
the exact own-null closure mean68.37 is therefore not interchangeable with a
capped mean. See [SUPPLEMENT](../results/marathon50_20261102/SUPPLEMENT.json)
for all exact/truncated distributions. The prompt's about26 gap2 corner figure
comes from other corner ensembles; I_ARC787's191 CMm5 corners average19.90 at
gap2, and its full4096 average18.80. Both historical scopes are kept explicit.
All four fresh main arms have0 doubles. Quarantine and Potts each visit all83
labels in every main group. The supplementary unmasked frequency chi-square
has no authenticated masked Eye target in the four allowed receipts. It earns
no flatness claim. A post-main mask diagnostic finds0/256 exact E1/W1 masks for
either selected arm, versus1/256 fresh I_ARC. These are descriptive checks only.

The complete four-arm tables for each screen, including both own nulls, are
[MAIN_A](../results/marathon50_20261102/MAIN_A.md) and
[MAIN_B](../results/marathon50_20261102/MAIN_B.md). The corresponding JSON includes
all means, medians, exact event intervals, comparisons, bins and gap spectra.
The Eye comparator is only the four explicitly allowed committed receipts.
CMm5 and LATE5 follow787 exactly, including strict-overlap merged windows,
all gate bands, noncommuting support and triangle checks.

## Controls, recount and preservation

Each own null fixes lengths, exact opening/fork sites and **every detected
isomorph block verbatim**, then shuffles residual positions while preserving
per-body histograms and no-doubles. Neither symbol naming nor copy renaming is
a null. Null assertions run on every packet. Exact block preservation makes
these intentionally conservative conditional nulls; new accidental blocks can
arise and are recounted rather than suppressed.

Before pilots the physical/inverse/label-covariance, observer and actual report
path controls passed:37 recorded checks and4 functional faults rejected. The
B-specific full report-dispatch rehearsal was additionally completed after
pilots and before mains; this ordering and all repairs are disclosed in
[REPAIRS](../results/marathon50_20261102/REPAIRS.json), not treated as a new
scientific effect. A syntax typo was fixed before execution; a mistaken25-field
schema check was corrected to the actual22 fields and controls rerun before
pilots. Both initial main entries hit a Path/string guard error before creating
any main folder or drawing any value; parentheses were corrected with original
pins preserved. No scientific rule, seed, output or success criterion changed.
An owned bootstrap __pycache__ initially outside generated was moved into the
ignored task cache; every write stayed in this repository.

The first maximal-window detector is the committed784 brute-force observer.
The separately written second detector uses previous-occurrence distances and a
sliding boundary. Union-find versus BFS independently recount R/J and component
sizes. Canonical cycle sets versus oriented recursive cycles recount raw and
merged closures. Separate scalar/algebra implementations check all gaps, lag
bins, S2, Omega, noncommuting maps, triangle counts, CMm5, LATE5 and the joint
flag on **every2560 pilot/main parent/null packet:56,320 field comparisons**.
All match. A second saved-packet replay repeats all2560 checks and rebuilds all
four summary/label/Markdown outputs exactly. Independent standard-library
arithmetic also verifies the published summary cells. One author and shared
published definitions limit independence; no independent human or blind review
is claimed. No capped count was silently converted to an exact value.

[INPUTS](../results/marathon50_20261102/INPUTS.json),
[VALIDATION](../results/marathon50_20261102/VALIDATION.json),
[PUBLICATION_CHECK](../results/marathon50_20261102/PUBLICATION_CHECK.json) and
[regeneration instructions](../results/marathon50_20261102/REPRODUCE.md) retain
source pins and checks. Bulk, libraries and caches stay under this task's ignored
generated directory with SHA256/size manifest. No fitted method ran on the Eyes;
there was no raw Eye read/hash, private fixture or historical-answer access,
game/login/install/download/contact/external post, other-process intervention,
power/settings/event-log access, shared-ledger edit or research-map build.
The98%+proven-equivalence owner gate is unchanged and unused. All owned helper
processes finished and were collected. Publication is the requested repository
commit/push only.

NEXT: Test a map-free bidirectional copy grammar with the frozen lag-2/4 coloring law.
'''
# Derive the capped-null figure rather than maintain a rounded literal.
text=text.replace('its own-null35.74',f"its own-null{supp['main/POTTS_NULL']['closures_capped69']['mean']:.2f}")
import re
def polish(prose):
 replacements={'step868':'step 868','Marathon50':'Marathon 50','November2':'November 2','There are15':'There are 15','with8':'with 8','and7':'and 7','Unknown0':'Unknown 0','Context0':'Context 0','Letter-dependent0':'Letter-dependent 0','Stage1':'Stage 1','Stage2':'Stage 2','Stage3':'Stage 3','below45':'below 45','below60':'below 60','same3.5h':'same 3.5-hour','All13':'All 13','finite-range83':'finite-range 83','The64':'The 64','the256':'the 256','in64/64':'in 64/64','in256/256':'in 256/256','from19.09':'from 19.09','to3.10':'to 3.10','from13.59':'from 13.59','to8.05':'to 8.05','Eye9':'Eye 9','and26':'and 26','is2/256':'is 2/256','versus4/256':'versus 4/256','wins/losses1/3':'wins/losses 1/3','is5/256':'is 5/256','versus0':'versus 0','lowers gap2 in61':'lowers gap2 in 61','versus2':'versus 2','in52':'in 52','versus10':'versus 10','uniform12.30':'uniform 12.30','own-null9.38':'own-null 9.38','and2.339':'and 2.339','not69':'not 69','not66':'not 66','both0/256':'both 0/256','count11/256':'count 11/256','versus3/256':'versus 3/256','wins/losses10/2':'wins/losses 10/2','fails.01':'fails .01','predeclared10%':'predeclared 10%','versus18':'versus 18','at69':'at 69','below100000':'below 100000','is31.42':'is 31.42','quarantine,27.18':'quarantine, 27.18','gap2,18':'gap2, 18','gap4 and55':'gap4 and 55','targets5/26/69':'targets 5/26/69','of the83':'of the 83','weights1':'weights 1','weight1/4':'weight 1/4','weight2.200':'weight 2. 200','all83':'all 83','have0':'have 0','finds0/256':'finds 0/256','versus1/256':'versus 1/256','passed:37':'passed: 37','and4 functional':'and 4 functional','mistaken25':'mistaken 25','actual22':'actual 22','every2560':'every 2,560','all2560':'all 2,560','side/13':'side/13','before pilots':'before pilots'}
 for a,b in replacements.items():prose=prose.replace(a,b)
 prose=re.sub(r'(?i)\b(gap)([2349])\b',r'\1 \2',prose)
 prose=prose.replace('I_ARC787','I_ARC 787').replace('Historical787','Historical 787').replace('historical787','historical 787').replace('committed784','committed 784').replace('committed759','committed 759').replace('The98%','The 98%').replace('generator.\n','generator.\n')
 return prose.replace('step 868_IDEAS_ROWS.md','step868_IDEAS_ROWS.md')
text=polish(text)
(ROOT/'notes/MARATHON50_20261102.md').write_text(text)
pending=polish(pending).replace('executor generated15','executor generated 15').replace('completed two64-case','completed two 64-case').replace('plus two256-case','plus two 256-case').replace('move0','move 0')
(ROOT/'notes/pending/step868_IDEAS_ROWS.md').write_text(pending)
# Only this task's generated tree is enumerated, never other result/scratch trees.
manifest=[]
for p in sorted(G.rglob('*')):
 if p.is_file():manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
write(D/'GENERATED_MANIFEST.json',dict(files=manifest,bytes=sum(x['bytes']for x in manifest),regeneration='REPRODUCE.md',seed_protocol_sha256=sha(D/'PROTOCOL.json')))
checkpoint('delivery_report_complete',publication_cells=printed,bulk_bytes=sum(x['bytes']for x in manifest))
