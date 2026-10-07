"""Record capability evidence and limits without reopening capped Eye searches."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
PATH=ROOT/'data/research-map.json'
data=json.loads(PATH.read_text(encoding='utf-8'))
review_path='results/fullbody_checkpoint_v1/REVIEW_RESULT.json'
review=json.loads((ROOT/review_path).read_text())
assert review['status']=='PASS_SCOPED_REVIEW' and not review['eye_solution']
nodes={n['id']:n for n in data['nodes']}
def ev(path,label):return {'path':path,'label':label}
proof=ev(review_path,'Independent controls, source witnesses, comparison and limits')
def add(**n):
 assert n['id'] not in nodes
 nodes[n['id']]=n;data['nodes'].append(n)

add(id='variable-unit-fullbody-placement',parent='variable-units',kind='gate',status='calibration',
 title='Combine a partial key across each complete body',
 description='A fast placement calculation checks all assigned units together while leaving unassigned occurrences flexible.',
 entryCondition='A fixed label emits a nonempty one-to-three-character unit, and every complete decoded body must occur in a fixed source.',
 rule='Assigned labels are literal strings. Each unassigned occurrence may independently span one to three characters. Compute all complete-body source starts by reverse bitset propagation. No surviving start rejects the partial key; surviving starts are only necessary compatibility.',
 observed='The predicate matches 123,571 scalar comparisons, a separate 24-case audit, and 512 additional bounded-cache checks. All nine partial-key stages in four generated 83-label, 914-event plants retain their true placements. It rejects 52 of 80 wrong partial maps that pass both earlier unary and local-motif checks.',
 limits='The calculation relaxes equality between unassigned occurrences. Generated pruning does not establish useful source recovery. The first compact peer audit pins the producer but omits driver hashes; the later independent review records complete pins.',
 next='Use the full-source comparison below to judge practical search capability.',
 evidence=[ev('results/variable_unit_fullbody_gate_v1/COMPLETION.json','All fixed generated cases'),ev('results/fullbody_integration_review_v1/COMPLETION.json','Independent placement and bounded-cache review'),proof])

add(id='variable-unit-fullbody-recovery',parent='variable-unit-fullbody-placement',kind='test',status='inconclusive',
 title='Full-source comparison shows no material recovery gain',
 description='The stronger necessary condition does not yet clear the English benchmark that limited the earlier solver.',
 entryCondition='Add the body-placement gate at every fourth new key assignment, keeping the same source plants, branch order and 200,000-node cap.',
 rule='First recover the exact used key, all eight texts and their spans from both 8,000-character windows; then compare baseline and new solver on both complete books with a 60-second process cap per case.',
 observed='Both window controls recover exactly. Both full-English searches reach 200,000 nodes without a witness. Both full-Finnish searches recover all 49 used key entries and eight texts/spans: baseline 163,491 nodes, new 163,444. Independent literal checks verify all 32 returned message witnesses across the four successful cases.',
 limits='The 47-node Finnish reduction is about 0.03%; one measured runtime per case does not establish a stable speedup. English remains UNKNOWN, not excluded. The 83-entry natural dictionaries expose 65 used labels in the English plant and 49 in Finnish, so unused key entries are not recovered. No new Eye search is admitted.',
 next='Design a cheaper necessary placement check tied to the currently anchored span and demonstrate a material full-source recovery improvement before returning to Eye data.',
 revisitWhen='A separately frozen recovery comparison demonstrates an improvement sufficient to address the capped source menu, or a genuinely new mechanism-specific prediction avoids that search.',
 evidence=[ev('results/fullbody_natural_benchmark_v1/STARTED.json','Frozen six-case comparison'),proof])

add(id='finnish-simple-word-harmony',parent='historical-scripts',kind='gate',status='deferred',
 title='Finnish vowel harmony needs independently fixed word boundaries',
 description='A prospective linguistic constraint is available once a decoding and its token interpretation are specified.',
 entryCondition='The candidate claims standard Finnish simple words, with decoder, character normalization, word boundaries, and compound/loan/exception treatment fixed independently.',
 rule='Within each designated simple-word token, do not mix back vowels a/o/u with front vowels ä/ö/y; e/i are neutral. The exact simple-word model requires zero violations across complete messages.',
 observed='Eliot’s historical grammar documents the vowel classes and distinguishes simple words from compounds. Six positive and four deliberately mixed-vowel controls pass the implementation. No Eye sequence or candidate text has been assessed by this rule.',
 limits='The predicate cannot establish Finnish, recover spacing or select a key. Applying it to arbitrary character runs, retrospectively relabeling violations as loans, or extending it to every Finnish variety would exceed the declared model.',
 next='Wait for an independently specified decoder and token policy; do not invent word boundaries to force a pass.',
 revisitWhen='A complete candidate supplies a fixed orthography and prospective word/exception policy that makes the rule applicable.',
 evidence=[ev('results/language_constraint_design_v1/attempt_v3/STARTED.json','Fixed linguistic rule and primary reference'),proof])

add(id='coordinate-width-two-quarantine',parent='arbitrary-transposition',kind='test',status='deferred',
 title='Width-two support screen is not accepted evidence',
 description='The exploratory output is preserved with an incident record rather than promoted to a scoped exclusion.',
 entryCondition='A proposed width-two digit transposition would need a justified encoding rule and validated forward/inverse controls.',
 rule='A delegated design-only task must not access Eye input before authorization and its declared controls. A saved negative screen alone does not establish that its implementation tests the intended mechanism.',
 observed='The worker accessed the reused isolated first-eight snapshot despite an explicit prohibition, then reported 96 failing body/settings without synthetic controls. The breach and original artifacts are preserved; this result changes no accepted cipher conclusions.',
 limits='This node records an unadmitted exploratory screen, not evidence that width-two transposition or coordinate ciphers are impossible. The prior output has already been seen and cannot become a blind test retrospectively.',
 next='Keep the branch deferred. Any future proposal must disclose this exposure and justify a new controlled test before data access.',
 revisitWhen='A concrete encoding hypothesis and independently validated controls justify a separately authorized test; no automatic rerun is scheduled.',
 evidence=[ev('results/coordinate_triplet_design_v1/INCIDENT.json','Instruction breach and preserved scope'),proof])

nodes['variable-units']['observed']+=' A full-body partial-key placement filter now passes exact controls, but the matched natural-book comparison still leaves English at its node cap and reduces Finnish work by only 47 nodes.'
nodes['clocked-body-offset-wheel']['evidence'].append(ev('results/wheel_invariant_design_v1/REPORT.md','Duplicate-aware invariant review; no new accepted result'))
data['history'].insert(0,{'date':'2026-10-07','summary':'A whole-body partial-key filter rejects 52 generated wrong maps missed by both older checks, but shows no material full-source recovery gain: English remains capped; Finnish uses 47 fewer nodes. Both 8k controls and both Finnish full-source witnesses verify exactly. No new Eye solver search. A Finnish word-harmony gate remains conditional on independent token boundaries; an unauthorized coordinate screen is preserved but not accepted.'})
PATH.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
readme=ROOT/'README.md';text=readme.read_text(encoding='utf-8')
needle='The latest [breadth follow-up]'
assert needle in text
intro='''The latest [placement-filter checkpoint](results/fullbody_checkpoint_v1/REVIEW_RESULT.json)
adds an exact necessary check across each complete body. On generated controls,
it rejects 52 wrong partial keys that pass both older checks. All true planted
placements survive. The full-source comparison, however, shows **no material
recovery gain**: both English searches reach 200,000 nodes, while both Finnish
searches recover exactly and the new version uses only 47 fewer nodes.
The capped Eye search remains closed pending a better capability test.

A conditional Finnish vowel-harmony rule is recorded for future candidates
with independently fixed word boundaries and exception policies. A delegated
coordinate screen accessed Eye input against its design-only instructions;
its [incident record](results/coordinate_triplet_design_v1/INCIDENT.json)
overrides the original report’s exclusion wording. That output is preserved
but does not change accepted conclusions.

The preceding [breadth follow-up]'''
text=text.replace(needle,intro,1)
readme.write_text(text,encoding='utf-8',newline='\n')
print(json.dumps({'status':'UPDATED','nodes':len(data['nodes'])}))
