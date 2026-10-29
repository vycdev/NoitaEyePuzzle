"""Compact report, ledger and preservation receipts for the repeat-map study."""
import hashlib
import json
import pathlib
from repeat_map_analysis_20261029 import ROOT,OUT,GEN,read,put,clock

NEXT='Measure whole-component and same-message repeat precision on fresh multi-copy synthetic plants before using inferred Eye repeats as plaintext constraints.'
def table(headers,rows):return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+['| '+' | '.join(map(str,q))+' |' for q in rows])
def pct(x):return f'{100*x:.2f}%'
def run():
    clock('closeout_start');p=read(OUT/'PILOT.json');e=read(OUT/'EYE_REPEAT_MAP.json');s=read(OUT/'SELF_ISOMORPHS.json');b=read(OUT/'PLAUSIBILITY.json');v=read(OUT/'VALIDATION.json');fr=read(OUT/'PROTOCOL_SHA.json')
    precision=table(['Group','Direct correct / asserted','Direct precision','Closure precision','Planted-copy recall','At least 3 offsets'],[[q['group'],f"{q['first_order_true']}/{q['first_order_total']}",pct(q['first_order_precision']),pct(q['closure_precision']),pct(q['recall']),f"{q['at_least3_offsets']}/32"] for q in p['groups']])
    same=table(['Group','True same-body equalities / asserted','Precision'],[[g,f"{q['true']}/{q['total']}",pct(q['precision'])] for g,q in v['same_body_precision_post_gate_diagnostic'].items()])
    rr=e['passage_only']['same_body_repeats'];repeat=table(['Body','Lag','First c1 span','Second c1 span','Length'],[[q['name'],q['lag'],f"[{q['start']}:{q['end']})",f"[{q['other_start']}:{q['other_end']})",q['span']] for q in rr])
    selftable=table(['Body','Lag','First c1 span','Second c1 span','Length / strength','Already linked positions'],[[e['names'][h['i']],h['offset'],f"[{h['start']}:{h['end']})",f"[{h['other_start']}:{h['other_end']})",f"{h['length']} / {h['strength']}",h['implied_positions']] for h in s['observed']['all_hits']])
    rates=table(['Book','Language','Normalized positions','W1 lag 30/span25: count; per million','E2 lag 35/span25: count; per million'],[[q['book'],q['language'],q['normalized_positions']]+[f"{r['count']}; {r['per_million_positions']:.6f}" for r in q['repeats']] for q in b['books']])
    diagn=table(['Metric','R-hat','Bulk ESS','Constant'],[[k,f"{q['Rhat']:.6f}",f"{q['bulk_ESS']:.1f}",q['constant']] for k,q in s['diagnostics'].items()])
    counts=[r['count'] for q in b['books'] for r in q['repeats']]
    rare='Both implied repeats occur zero times in every pinned book.' if not any(counts) else 'The exact per-book rates are in the table; do not replace this finite census with a universal prose claim.'
    rawtotal=sum(q['normalized_positions'] for q in b['books']);budget=e['free_budget'];pooled=p['pooled'];sense=s['novelty_sensitivity']
    note=f'''# Repeat map — October 29, 2026

**No readable Eye text appeared. The two synthetic gates pass, and the requested structural map and nine-book census are complete.** The map is a conditional plaintext-equality interpretation, not a decode. It constrains 363 positions in 111 nontrivial classes and implies two 25-character same-body copies. Pilot closure and especially same-body precision are weaker than pooled direct precision, so rare implied repeats cannot by themselves refute prose or a cipher.

Owner/orchestrator Tier 1. UTC start **2026-10-29T01:38:38+00:00**, hard cap 10,800 measured awake seconds including delivery. Each stage has a before/after checkpoint in [CLOCK.jsonl](../results/repeat_map_20261029/CLOCK.jsonl). Clocks charge monotonic elapsed plus initial setup, conservatively checked against UTC on the never-sleep Mac. No power/event logs or settings are accessed.

## Freeze and exposure qualification

[PROTOCOL.json](../results/repeat_map_20261029/PROTOCOL.json), SHA-256 `{fr['sha256']}`, freezes at 2026-10-29T01:41:09.009314+00:00, before any pilot result and before the named map/ciphertext input reads. **The literal before-any-Eye-read requirement was not fully met:** while looking up detector settings during setup, the historical detector note's already-published window table was read before the freeze. This exposure was announced and recorded in the protocol itself. No fresh Eye holdout, pristine pre-exposure freeze or new parameter choice is claimed. The actual map JSON first opens at 01:42:29.873UTC, after gate PASS at 01:42:21.075UTC; ciphertext opens at 01:43:00.856UTC. No key, mechanism parameter or plaintext is fitted.

The original statistical protocol stays unchanged. The initial pilot implementation snapshot hash and the unchanged pilot function prefix are documented in [implementation history](../results/repeat_map_20261029/IMPLEMENTATION_HISTORY.json). Later helpers implement the frozen graph, self scan and census. The deterministic graph/BFS and synthetic supplied-key checks do not earn unknown-key recovery credit.

## Stage1: packing, reliability and separation

All 200/200 multi-copy packing trials fit, before encryption. Use unchanged step 66 R1 p=.6, same pinned books and twelve-percent background edits. Original source/key trials 8,820,000–8,820,031 are paired across cycle-three/full XGAK. New variant trials 8,830,000–8,830,031 are disjoint; sixteen use each mechanism. Packing uses 8,810,000–8,810,199. The two-copy variant retains other R1 memberships and forces two intact nonoverlapping copies in a feasible pair at lag max(30,motif length), 30–40. This changes pair membership probabilities and is explicitly a new source variant. No detector outcome is used for packing.

{precision}

Gate A: **{pooled['first_order_true']}/{pooled['first_order_total']}={pct(p['gateA']['precision'])}**, above 90%. All positional pairs are deduplicated; no within-window same-label plaintext constraints are invented. Pooled transitive precision is **{pooled['closure_true']}/{pooled['closure_total']}={pct(pooled['closure_precision'])}**. Second-order-only precision is **{pooled['second_order_true']}/{pooled['second_order_total']}={pct(pooled['second_order_true']/pooled['second_order_total'])}**. Closure adds exposure to incorrect endpoint edges; this is not a proof that an individual Eye equality is true.

Gate B: all 96 shuffled-order nulls yield **zero passages / zero implied equalities**; their pooled equality count is 0% of the plants'. Nulls preserve exact per-body counts, protected openings and no doubles. The first 16/group train the count threshold; the last 16/group are held out. Threshold≥1 gives **95/96={pct(p['gateB']['accuracy'])}** held-out plant/null classifications, with 47/48 plants and 48/48 nulls correct. Training 94/96. Paired source trials and the variant's mechanism split limit population generalization. This is a reliability/power check, not a new cipher signal. [PILOT.json](../results/repeat_map_20261029/PILOT.json).

The multi-copy variant produces ≥3 offsets in **26/32** plants; neither original R1 group does so in any of 32. Recall is over all matching character positions between planted event copies, including newly connected transitive pairs. No requirement was added after the result.

An independent post-gate audit specifically examines the rarer same-body implication, without changing either gate:

{same}

The two original one-copy groups have no designed within-body motif; their few such inferences are mostly wrong. Even the multi-copy group gives only 73.13% precision. This substantially qualifies any interpretation of the Eye's implied repeats as established plaintext facts. [Independent audit](../results/repeat_map_20261029/VALIDATION.json).

## Stage2: conditional Eye graph

All 18 canonical windows exactly replay. Union-find nodes are body positions; a passage joins aligned positions. Arrow maps are not a fitted key. The passage-only graph has **363 constrained positions, 111 nontrivial classes, 664 singleton positions and 252 merges**. Class sizes: **41 of size 2,17 of size 3,35 of size 4,18 of size 5**. It asserts 365 direct and 482 total distinct positional equalities.

The separately labelled opening layer constrains 151 positions in 42 classes and makes 109 merges. The combined graph has 514 constrained positions in 153 classes, 361 merges and 513 singletons. The opening layer adds no same-body repeat here. It is not evidence from a newly found passage.

Every implied same-body span is listed below. Indices are zero-based c1 with exclusive ends; add one to each endpoint for original c0-inclusive indexing.

{repeat}

**No lag 5 repeat is implied in either W1 or E2; no W1 lag 35 or E2 lag 30 repeat is implied.** The four cross-message offsets do not have the same domains, so their differences cannot be treated as universally applicable periods. Under the equality premise, the two spans and their cross-links require four copies of one 25-character segment, with 5-character and 10-character gaps within W1/E2. Their induced ciphertext isomorphs are transitivity sanity checks, not independent evidence.

The free copied-material budget is **252/867={pct(budget['copied_fraction'])}**: combined graph rank minus opening-only rank. The free-endpoint-only calculation also gives252. At an explicitly assumed 1.5 entropy bits per character, the rough free-plaintext reduction is **378 bits**; no actual plaintext entropy is estimated. This does not count each closure pair as a separate saved character. [Full classes and layers](../results/repeat_map_20261029/EYE_REPEAT_MAP.json).

## Stage3: self-isomorphs and the null

The same detector now scans positive self-lags, with unchanged earlier-prefix cuts, length≥24, strength≥3, literal equality≤25%, and two-sided maximality. Independent brute-force self-window checks pass 128/128 packets, including 64 relabelled-copy plants.

{selftable}

The frozen endpoint counts maximal self windows that are **not fully linked** by the passage graph: **5**, with **0 fully linked maximal windows**. Four contain already implied cores and only extend them by1,9,3,9 aligned positions; **do not count those four cores as new structure**. Only **E1 lag 28/span 26** is wholly unlinked. Maximal overlapping windows are not independent observations.

The unchanged block null preserves A–E under one legal common block relabelling, exact message counts, opening tree and no doubles. It does not preserve all18 detected passages. Re-detect cross passages in every null, construct its graph, and count its not-fully-linked self windows. Four dispersed-start chains each retain 2,048 draws after 65,536 burn and 256 thinning; 8,192 total. [Null design](../results/repeat_map_20261029/NULL_DESIGN.json).

{diagn}

Certification: **{s['certification']}**. Frozen count≥5 exceedances **{s['exceedances']}/8192**, giving **p={s['raw_p']:.8f}**. One global endpoint already includes every searched body, lag and window; its corrected p is the same. Smallest attainable corrected p is **1/8193={s['smallest_attainable_corrected_p']:.8f}**. These are empirical mixing diagnostics, not a finite-time stationarity proof. The changed-position guard fails at bulk ESS 389.54 < 400, even though both self-count endpoints have ESS 8192. All p-values therefore remain descriptive.

For the genuinely new E1 window, a deliberately conservative **descriptive** sensitivity compares its count 1 to the original null's superset count. That gives **p={sense['conservative_descriptive_p']:.8f}** ({sense['null_superset_exceedances']} exceedances). This post-observation safeguard is not another frozen discovery endpoint. The frozen 5-window result must not be presented as five independent new structures or evidence beyond all eighteen preserved passages. [SELF_ISOMORPHS.json](../results/repeat_map_20261029/SELF_ISOMORPHS.json).

## Stage4: natural text

Nine exact pinned public books, total **{rawtotal:,} normalized positions**, use the unchanged Gutenberg stripping/uppercase/alphabet normalization, including spaces. Count every start with an exact repeat of length≥25 at the given lag; overlapping starts remain. Rates below divide by the book's full normalized length; eligible-start counts and rates are also retained. {rare}

{rates}

Each span 25 is shorter than its lag 30/35, so **periodic text is not logically required**. This describes tightly repeated material rather than ordinary independently varying prose, but the finite census cannot diagnose verse or lists. Each pattern is absent in seven books and present in two: this does not meet the task's strong-finding criterion of vanishing rarity across all nine books. The pilot's weaker same-body reliability further limits the inference. It does not exclude natural text generally, identify source words, or falsify either cipher family. The joint four-copy pattern cannot be more common than either marginal repeat. No corpus passages or reconstructed Eye characters are emitted. [PLAUSIBILITY.json](../results/repeat_map_20261029/PLAUSIBILITY.json).

## Validation and delivery

Independent BFS checks all 96 plant graphs, 96 null graphs, the Eye class histogram and every implied same-body span. The pilot's 120 independent tiny BFS cases compare 69,120 node pairs. Corpus counting agrees with brute-force substring counting on {b['controls']['brute_force_counting_comparisons']} small cases. Historical detector, planting, sampler and cipher sources remain hash-pinned and unchanged. Bulk synthetic packets, cached ciphertext, null traces and the original pilot source snapshot stay ignored with hashes/sizes in the generated manifest.

All task/cache/temp writes are repository-local; no downloads or installations, private fixture/scratch search, historical-answer access, game/saves/login, contact/external research post, other-process intervention or persistent settings change. No subagents. Production uses one single-threaded Node compute worker; brief Python analysis overlaps stay within six workers/threads. Every owned helper exits. No recovery gate run/credit/change, readable Eye candidate, cipher SIGNAL or Tier 2 promotion. AGENTS.md gains no Completed section.

Ledger Tier 1 rows, five-sentence daily summary, existing research-map node and short README brief are updated. Pending idea rows are folded/deleted if present. Required map tests and staged artifact budget run before publication through the isolated checkout. See [reproduction](../results/repeat_map_20261029/REPRODUCE.md), [validation](../results/repeat_map_20261029/VALIDATION.json), and CHECKS.json for delivery checks.

NEXT: {NEXT}
'''
    (ROOT/'notes/REPEAT_MAP_20261029.md').write_text(note)
    ideas=ROOT/'notes/IDEAS.md';old=ideas.read_text();body=old[old.index('## '):]
    pending=list((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'))
    folded=[]
    for f in pending:body+='\n\n'+f.read_text();folded.append(str(f.relative_to(ROOT)));f.unlink()
    daily='\n'.join(['On October 29, 2026, we tested whether matching ciphertext patterns identify repeated hidden text.',f'Artificial examples gave {pct(p["gateA"]["precision"])} accuracy for direct matches and separated 95 of 96 held-out plant and shuffled cases.','Under this assumption, the Eye passages link 363 positions into 111 groups and require two short repeats inside individual messages.','The same-message implications were less reliable in artificial examples, so the book census cannot by itself rule out prose.',f'No readable Eye text appeared, and the next task is to test the reliability of whole repeated sections on fresh artificial examples.'])
    rows=[['2026-10-29 / Tier 1 / RM-pilot','Detected passages reliably imply plaintext equality.','96 plants;96 shuffled-order nulls;200 packing plans.',f'UNCLEAR / gates PASS:91.371% direct, {pct(pooled["closure_precision"])} closure;95/96 test classification;26/32 multi-copy offset success.','Same-body variant precision 73.13%; no recovery credit.'],['2026-10-29 / Tier 1 / RM-graph','The18 passages imply repeated text within bodies.','Position union-find; separate opening layer; independent BFS.','UNCLEAR / conditional:363 positions, 111 classes,252 merges;W1 lag 30/span25;E2 lag 35/span25;no lag 5.','Transitive isomorphs supply no independent evidence;29.07% free-copy budget.'],['2026-10-29 / Tier 1 / RM-self','Self-isomorphs add unsupported structure.','Frozen maximal self scan;8192 block nulls;ESS/Rhat recertification.',f'UNCLEAR:5 not-fully-linked windows,4 core extensions,1 wholly new; p={s["raw_p"]:.8f};certification {s["certification"]}.',f'New-core conservative descriptive p={sense["conservative_descriptive_p"]:.8f}; no five-independent-discovery claim.'],['2026-10-29 / Tier 1 / RM-prose','The implied repeats are common in natural text.','Exact lag/span census in9 pinned books.',f'UNCLEAR / conditional: {sum(counts)} total matching starts across18 book/repeat cells;{rawtotal:,} positions.','Finite books, normalization and unreliable equality premise limit any prose inference.']]
    section='## Repeat map — October 29, 2026\n\nOwner/orchestrator Tier 1; no fitted Eye key/text, readable output, recovery credit or Tier2. Published window-table exposure before freeze is recorded. [Report](REPEAT_MAP_20261029.md).\n\n'+table(['Date / tier / ID','Hypothesis','Test','Result','Limits'],rows)+'\n\nNEXT: '+NEXT+'\n\n'
    ideas.write_text(daily+'\n\n'+section+body)
    mp=ROOT/'data/research-map.json';m=read(mp);node=next(n for n in m['nodes'] if n['id']=='fingerprint-catalogue')
    node['title']='Fingerprint catalogue: repeat-map gates pass, same-body reliability remains limited'
    node['observed']+=f' Repeat-map follow-up:200/200 packing;96 plants/96 shuffled nulls;91.371% direct precision,95/96 held-out classifications;multi-copy >=3 offsets26/32. Conditional Eye graph363positions/111classes,252merges;W1lag 30/span25,E2lag 35/span25,no lag 5. Self5maximal windows include4implied-core extensions and1whollynew;frozen p{s["raw_p"]:.8f},null {s["certification"]}. Nine-book census {sum(counts)} matching starts.'
    node['limits']+=' Repeat-map first-order gate does not certify individual Eye edges:multi-copy same-body precision73.13%. Historical published-window table read before freeze; no strict pre-exposure or fresh holdout claim. Self-core extensions are not new independent structures; block null preserves A-E rather than all18 passages. Corpus implications remain conditional.'
    node['next']=NEXT;node['revisitWhen']='Fresh component-level and same-body precision controls justify an equality-graph interpretation; preserve completed finite-grid and freeze-exposure qualifications.'
    node['evidence'] += [dict(path='notes/REPEAT_MAP_20261029.md',label='Conditional repeat map, reliability gates, self-isomorph null and nine-book repeat census'),dict(path='results/repeat_map_20261029/VALIDATION.json',label='Independent positional graph audit and weaker same-body precision')]
    mp.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
    rd=ROOT/'README.md';text=rd.read_text();a=text.index('**Unsolved;');z=text.index('\n\n',a)
    brief=f'**Unsolved; no readable Eye text or key recovered.** The [repeat-map study](notes/REPEAT_MAP_20261029.md) passes its synthetic direct-equality and separation gates, then conditionally links363 Eye positions into111 groups. It implies25-character repeats at W1 lag 30 and E2 lag 35, with a29.07% copied-material budget. Same-body precision is only 73.13% in multi-copy controls, and four of five self windows extend already implied cores; these limits qualify the book census and null result. Next: test whole-component and same-message repeat reliability on fresh synthetic plants.'
    rd.write_text(text[:a]+brief+text[z:])
    put('HOUSEKEEPING.json',dict(pending_rows_folded_and_deleted=folded,daily_summary_sentences=5,AGENTS_changed=False))
    clock('report_ledger_and_map_complete')
if __name__=='__main__':run()
