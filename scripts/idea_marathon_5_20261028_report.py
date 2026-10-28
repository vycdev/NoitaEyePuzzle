"""Summarize exactly the23 frozen endpoints, maintain ledger/map, and inventory owned artifacts."""
from pathlib import Path
import json, hashlib, datetime as dt, sys, re
from idea_marathon_5_20261028 import ROOT,OUT,read,put,pin,clock
LAW=['cycle83_swap1_100','nonabelian_letter_permutations']
def format_prose(text):
    # Readability only; protect paths, code, hashes, timestamps and scientific p-values.
    text=text.replace('at214eb496','at `214eb496`').replace('214 eb496','`214eb496`')
    parts=re.split(r'(`[^`\n]*`|\[[^\]]*\]\([^)]+\)|\d{4}-\d\d-\d\dT[^\s*]+|\b[0-9a-f]{7,64}\b|\b\d+(?:\.\d+)?e[+-]\d+\b)',text)
    for i in range(0,len(parts),2):
        t=re.sub(r'(\d)([A-Za-z])',r'\1 \2',parts[i])
        t=re.sub(r'\b(October|marathon|iteration|Gutenberg|Tier|all|with|and|every|from|at|of|under|exact|about|only|per|on|mean|length|strength|moduli|Bonferroni|to|in|initial|frozen|final|the|applies|using|versus|are|compares|also|have|covers|charges|remain|uses|same|receive|estimated|book-bounded|round|stage|checkpoint|pool|threads|random|along|mod)(?=\d)',r'\1 ',t,flags=re.I)
        parts[i]=t
    out=''.join(parts)
    for a,b in [('newciphercoverage','new cipher coverage'),('verifies True exact closure','verifies exact closure'),('12%independent','12% independent'),('toE2','to E2'),('andR8','and R8'),('toR7','to R7'),('with≥','with ≥'),('83-cycleS','83-cycle S'),('permutationT','permutation T'),('endpointR','endpoint R'),('final28','final 28'),('28,2026','28, 2026'),('15 ideas,9','15 ideas, 9'),('offsets−25,+5,+10,+40','offsets −25, +5, +10, +40'),('source/key','source/key')]:out=out.replace(a,b)
    return out
def lines(p):return [json.loads(s) for s in Path(p).read_text().splitlines()]
def compare(name,group,field,obs,rows,source):
    a=[r[group][field] for r in rows];exc=sum(x>=obs for x in a);p=(1+exc)/(1+len(a))
    return dict(test=name,source=source,group=group,field=field,observed=obs,N=len(a),exceedances=exc,raw_p=p,frozen23_corrected_p=min(1,23*p),corrected_p=min(1,28*p),survives=28*p<.05)
def generate():
    c=clock('report before fixed endpoint evaluation');P=read(OUT/'PROTOCOL.json');v=read(OUT/'OBSERVED_STATS.json');catalog=read(OUT/'CATALOG.json');preflights=read(OUT/'ADDITIONAL_MECHANISM_PREFLIGHTS.json');preflight_by={x['id']:x for x in preflights['models']}
    samples={k:lines(OUT/f'generated/NULL_{k}.jsonl') for k in ['i','ii']}
    samples.update({k:lines(OUT/f'generated/PLANT_{k}.jsonl') for k in LAW})
    for k,rs in samples.items():assert len(rs)==P['N']['null_'+k if k in ('i','ii') else k]
    results=[]
    for kind in ['i','ii']:
        for field in ['extra','extra5','max_offsets']:results.append(compare('S1 '+field,'s1',field,v['s1'][field],samples[kind],'null '+kind))
    for source in ['ii']+LAW:
        for field in ['timed_closures','off_time_agreements','cycle_identity_agreements']:results.append(compare('S2 '+field,'g',field,v['g'][field],samples[source],'null ii' if source=='ii' else source))
    for i in range(1,9):results.append(compare('R'+str(i),'r','R'+str(i),v['r']['R'+str(i)],samples['ii'],'null ii'))
    assert len(results)==23
    totals={k:{field:sum(r['g'][field] for r in rs) for field in v['g']} for k,rs in samples.items()}
    result={'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'protocol_sha256':read(OUT/'FREEZE.json')['protocol_sha256'],'M':28,'frozen_primary_M':23,'inferential_endpoints':23,'added_constructive_preflights_charged':5,'alpha':.05,'ideas_considered':15,'initial_scoped_new':10,'audited_scoped_new':preflights['audited_catalog_new_count'],'numeric_rapid_endpoints':8,'synthetic_preflights':5,'exact_aliases':1,'tests':results,'surviving_tests':[r for r in results if r['survives']],'groupoid_totals':totals,'no_readable_eye_text':True,'key_or_plaintext_fits':0,'interpretation':'Upper inclusive finite generative-null tails,Final conservative28-way Bonferroni; frozen23-way values retained. Retrospective lead only. Block null is finite constrained transposition chain, not certified uniform conditional shuffle. Timed closure is a positional identity; source-dependent planted-law rarity does not exclude a cipher family.'}
    put(OUT/'RESULTS.json',result)
    put(OUT/'STAGE3_CHECKPOINT.json',{'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'rapid_screens':13,'numeric_rapid_endpoints':8,'synthetic_preflights':5,'all_tests':28,'inferential_endpoints':23,'surviving_endpoints':len(result['surviving_tests']),'clock':clock('stage3 all frozen rapid screens checkpoint')})
    # Copy the finite elementary-generator table into a readable compact TSV as well as full JSON.
    table=read(OUT/'GROUPOID_TABLE.json');header=['edges','kind','overlap','timed_agree','timed_fail','off_time_agree','off_time_fail','cycle_identity_agree','cycle_identity_fail']
    text='\t'.join(header)+'\n'
    for row in table['relations']:text+='\t'.join(','.join(map(str,row['edges'])) if k=='edges' else str(row.get(k,'NA')) for k in header)+'\n'
    (OUT/'GROUPOID_TABLE.tsv').write_text(text)
    rapid=[r for r in results if r['test'].startswith('R')]
    s1=[r for r in results if r['test'].startswith('S1')]
    def pp(x):return f"{x:.8g}"
    stage1='\n'.join(f"| {r['field']} | {r['source']} | {r['observed']} | {r['exceedances']}/{r['N']} | {pp(r['raw_p'])} | {pp(r['corrected_p'])} | {'lead' if r['survives'] else 'no corrected lead'} |" for r in s1)
    st2='\n'.join(f"| {r['field']} | {r['source']} | {r['observed']} | {r['exceedances']}/{r['N']} | {pp(r['raw_p'])} | {pp(r['corrected_p'])} |" for r in results if r['test'].startswith('S2'))
    rate_rows=[]
    for source in ['ii']+LAW:
        t=totals[source];n=len(samples[source]);rate_rows.append(f"| {source} | {n:,} | {t['timed_closures']:,}/{t['timed_closures']:,} | {t['timed_closures']/n:.5f} | {t['timed_label_agreements']:,}/{t['timed_label_agreements']+t['timed_label_failures']:,} | {t['off_time_agreements']:,}/{t['off_time_agreements']+t['off_time_failures']:,} |")
    mechanism=read(OUT/'MECHANISM_CONTROLS.json');audit=read(OUT/'INDEPENDENT_AUDIT.json');position=read(OUT/'POSITION_GROUPOID_CERTIFICATE.json')['eyes']['counts']
    rt='\n'.join(f"| {r['test']} | {next(x['hypothesis'] for x in catalog['ideas'] if x['id']==r['test'])} | {r['observed']} | {pp(r['raw_p'])} | {pp(r['corrected_p'])} | {'UNCLEAR / corrected statistical lead' if r['survives'] else 'NOTHING at corrected threshold'} |" for r in rapid)
    survivors=[r['test']+' / '+r['source'] for r in results if r['survives']]
    note=f'''# Idea marathon5 — October28,2026

**No readable Eye text appeared, and no Eye key or plaintext was fitted.** Five new reasoning personas generated **15ideas,9new after the scoped overlap audit**; the two mandatory studies, eight statistical rapid screens and five synthetic mechanism preflights ran. U5 is an exact earlier-encoder alias and receives0newciphercoverage. The frozen catalog initially estimated10new; the dated preflight receipt corrects that estimate without rewriting the catalog. The **23frozen comparisons produce {len(survivors)} final28-way corrected endpoint leads**: {', '.join(survivors) if survivors else 'none'}. These are correlated, retrospective screens, not independent discoveries, a family selection or a Tier2 promotion.

The main qualitative result is precise: **noncommuting window maps can be consistent because they are changes between context charts, rather than powers of one common rotation**. If chart `g_a` labels source tokens, the map from chart a to b is `g_b o inverse(g_a)`. Consecutive chart changes compose by cancellation. Commutation is not required for arrows between different window contexts; the corresponding numeric permutations generally fail to commute. Our supplied-chart encoder verifies exact closure in2,048fresh examples/{mechanism['closure_characters']:,} labels, all{mechanism['noncommuting_trials']:,}noncommuting. Copying one synthetic source motif to four target positions yields offsets{mechanism['copied_motif']['offsets']}. This is a concrete existence witness, not an Eye mechanism or inferred plaintext.

## Freeze, clock and source scope

Owner/orchestrator Tier1; conservative start **2026-10-28T18:38:50Z**, cap **10,800measured awake seconds**, including publication. The [protocol](../results/idea_marathon_5_20261028/PROTOCOL.json) was frozen at **{read(OUT/'FREEZE.json')['utc']}**, about241seconds after start, before any new Eye statistic. SHA-256: `{read(OUT/'FREEZE.json')['protocol_sha256']}`. [Clock baseline](../results/idea_marathon_5_20261028/CLOCK_BASE.json), [stage checkpoints](../results/idea_marathon_5_20261028/CLOCK.jsonl), [implementation/accounting notes](../results/idea_marathon_5_20261028/IMPLEMENTATION_NOTES.json). The Mac is owner-declared never-sleeping. Python uses a persistent monotonic baseline; Node conservatively charges the full UTC interval for its internal batch checks. No power/event logs or system settings were inspected. Report checkpoint{c['elapsed_awake_s']:.2f}awake seconds; checks and Git closeout remain charged to the same cap.

Exactly **16,384nulls per family** and **4,096plants per contrasting law** were fixed. Each endpoint uses inclusive upper add-one `p=(1+exceedances)/(N+1)`; the initial23inferential comparisons were frozen with **Bonferroni23, family alpha.05**. Five added constructive mechanism preflights are conservatively charged to the completed run: **final Bonferroni28, strict corrected p<.05**. Frozen23-way values remain in RESULTS.json; every final claim and main table uses28-way correction. The [dated correction receipt](../results/idea_marathon_5_20261028/FINAL_MULTIPLICITY.json) records that this conservative increase followed the first block-null p-value inspection and can only remove discoveries. The extra-count result changes from frozen23-way.0491303to final28-way.0598108and is not a final corrected lead. M is not reduced for correlation or tautological endpoints. All-nine historical exposure, the18detector windows, F3 and the timed triangle were known. This is neither blind nor held-out. No endpoint, source, null count or stopping rule was changed after observation; the final multiplicity charge was conservatively increased as disclosed above. The implementation calculated the frozen observed groupoid/rapid vector early, before the main distributions; this order confers no blindness and is disclosed rather than represented as sealed-before-observation testing.

The [catalog](../results/idea_marathon_5_20261028/CATALOG.json), preserved with its initial10-new estimate, records the subjective cheapness-times-plausibility ranks, exact prior overlap and the five personas: algebraic topologist, automated card-sorter engineer, microcode archivist, rotor-machine conservator and grammar-compression theorist. They are reasoning roles, not delegated agents. S1 extends the selection-matched replay, R2 extends marathon3's protected-repeat diagnosis, and R4 extends F3; no novelty credit is claimed for those. The nine source pins are EN Gutenberg1400/1342/5186 and FI11940/13691/13920/36190/7000/45046. No additional-book prerequisite or download was imposed.

Plants use unchanged `cycle83_swap1_100` key/encoder code and unchanged independent letter-permutation `full_xgak` code. The declared source law copies a natural book-bounded200-character window into nine variants, constructs the exact opening tree with distinct fork letters, then applies12%independent character substitutions after each opening. This is an explicit edited-source prior, **not the unchanged corpus-root source law of round2**. Books cycle evenly up to rounding, paired across laws. All8,192packets/8,413,184encoded characters decrypt exactly under supplied keys, have the required tree and no doubles. These controls validate implementation, not unknown-key recovery or family-discrimination power.

## Stage1: extra passages under both nulls

The iteration58 detector is imported **unchanged** and reproduces all18canonical/36directed passages and5/5exact A-E windows. The sole raw input read is recorded in [replay](../results/idea_marathon_5_20261028/OBSERVED_REPLAY.json); later work uses the task-local saved packet/windows. Its source hash matches the frozen iteration58 source. The observed extra count is13;3extras have strength≥5; W1→E2 has four distinct offsets−25,+5,+10,+40. The +12extra connects E1toE2. The global maximum number of distinct offsets in any message pair is also4.

Null(i) uniformly shuffles each unprotected per-message multiset, with full-body rejection until no doubles. It fixes every opening and its first fork. Null(ii) additionally preserves A-E as blocks under **one consistent global block-label bijection**, while preserving exact numeric counts in each message. It draws that bijection using4,096symmetric feasible transposition proposals from identity, then uniformly shuffles the residual counts and rejects doubles. All samples verify exact multisets, opening tree and absence of doubles; every protected block output is checked against the common bijection. The bijection sampler is a **finite generative null, not a certified uniform conditional sampler**. Eight proposal-count controls on fresh synthetic packets audit sensitivity without changing production settings. At4,096versus65,536proposals, mean changed protected positions are174.69versus182.97in one control and165.66versus171.41in the other; the short chain is not certified stationary. [Sampler controls](../results/idea_marathon_5_20261028/SAMPLER_CONTROLS.json).

The W1→E2 cluster p-value compares4with the **maximum over every message pair in every null**; this conservatively accounts for selecting that pair. Fixed W1→E2 count histograms are also retained, without an extra uncounted p-value. The frozen extra-accounting rule subtracts only exact A-E maximal windows. If a protected A-E block extends under a null, its extended maximal hit counts as an extra; this can inflate the block-null extra count and is not silently redefined after seeing results.

| Endpoint | Comparator | Observed | Exceedances/N | Raw p | Corrected p | Outcome |
| --- | --- | ---: | ---: | ---: | ---: | --- |
{stage1}

The complete count/strength/cluster histograms, means, ranges and quantiles are in [null(i)](../results/idea_marathon_5_20261028/NULL_i_SUMMARY.json) and [null(ii)](../results/idea_marathon_5_20261028/NULL_ii_SUMMARY.json). Exact raw-distribution byte counts and SHA-256 commitments accompany each summary. Every one of the16,384draws per family is retained in ignored generated storage, not a selected subset.

## Stage2: finite passage groupoid and contrasting plants

The finite scope enumerates **every vertex-simple composable message chain and every elementary return cycle**, keeping reverse-equivalence representatives. Arbitrary-length walks are infinite and are not claimed to have been enumerated. Each edge carries its partial bijection and its time translation; a chain requires a nonempty intersection of translated source intervals. Nonzero-net-offset returns are shifted paths and are **not** required to be identities. Trivial inverse backtracks are recorded separately.

For the eyes there are **120simple composable chains**, **69zero-offset elementary relations**, **4shifted returns** and18inverse backtracks. All69timed closures hold,37on overlaps≥24positions, with **1,365/1,365aligned-label agreements**. The historical C∘A=E triangle is included. On shared map-domain labels *outside* the aligned overlap, there are **17agreements and59failures**; these extensions do not form a single globally consistent map law. Complete zero-offset cycle maps have1,382identity agreements and22failures wherever the whole map composition is defined. Those failures lie outside the positional identity and do not contradict the timed closures.

To cover chains revisiting the same message at different offsets, a separately frozen, non-inferential [position-graph certificate](../results/idea_marathon_5_20261028/POSITION_GROUPOID_CERTIFICATE.json) expands all18passages into their actual position links. It has **{position['position_vertices']}vertices,{position['unique_position_edges']}unique edges and{position['fundamental_cycles']}fundamental cycles**, with0arc/cycle failures. Its spanning forest covers{position['reachable_ordered_distinct_endpoint_pairs']}ordered distinct endpoint pairs. Every arc maps the actual source-position label to the actual target-position label, so induction certifies every finite composable walk, including every closed walk. This proof is universal for detected packets and adds no p-value or independent evidence. The original23p-value endpoints remain unchanged; final correction conservatively charges28work items; the69count above is the predeclared simple-message statistic, not a count of all arbitrary-length walks. [Scope/hash before certificate calculation](../results/idea_marathon_5_20261028/POSITION_CERTIFICATE_FREEZE.json).

The [full groupoid table](../results/idea_marathon_5_20261028/GROUPOID_TABLE.json) records every elementary relation, every simple chain, all arrow checks and failures. A [compact TSV](../results/idea_marathon_5_20261028/GROUPOID_TABLE.tsv) is also provided. A closure on aligned positions is forced by the observed ciphertext columns, even under a shuffle: it is an internal consistency identity, not independent evidence for a deck or a common plaintext.

| Comparator | Packets | Timed closures holding/eligible, pooled | Mean closures/packet | Aligned-label agreements | Off-time agreements/opportunities |
| --- | ---: | ---: | ---: | ---: | ---: |
| Eyes | 1 | 69/69 | 69 | 1,365/1,365 | 17/76 |
{chr(10).join(rate_rows)}

| Endpoint | Comparator | Observed | Exceedances/N | Raw p | Corrected p |
| --- | --- | ---: | ---: | ---: | ---: |
{st2}

The counts measure how often these selected patterns arise under the specified sources/keys, not whether map composition is mathematically possible. Empty-opportunity packets stay in the distributions as zeros; no conditioning or removal of low-passage plants was performed. [Cycle-law distribution](../results/idea_marathon_5_20261028/PLANT_cycle83_swap1_100_SUMMARY.json), [independent-permutation distribution](../results/idea_marathon_5_20261028/PLANT_nonabelian_letter_permutations_SUMMARY.json). Rejection here remains conditional on the edited source/key priors and does not exclude either entire cipher family.

## Stage3: ranked rapid screens

Every rapid endpoint uses the same16,384opening/block/count/no-double matched null(ii) packets. The entire modulus, pair, arrow or cycle menu is aggregated before its single frozen p-value; no winning subcase gets an extra significance claim. All mechanism interpretations have the tiny supplied-chart encoder as a noncommuting consistent witness, with an affine non-abelian example and repeated-motif placement as more specific controls. A separate [window-context encoder](../results/idea_marathon_5_20261028/CONTEXT_WINDOW_ENCODER.json) uses four distinct transition maps within one message pair, detects all four planted offsets, and verifies83/83labels in each of four noncommuting chart triangles. These witnesses establish possibility, not fit or author intent.

| ID | Idea | Statistic | Raw p | Corrected p | Outcome |
| --- | --- | ---: | ---: | ---: | --- |
{rt}

R1uses the maximum distinct-offset occupancy of one residue over all pairs/moduli2..16. R2counts unique repeat links in extras with at least one of their four positions outside A-E blocks. R3counts disagreeing arrows between same-pair/same-offset charts. R4counts defined commutator failures after excluding pairs of two exact A-E maps; its opportunity count is retained. R5counts fully observed cycles of lengths1..4in extra partial maps; it is a statistical screen, not a complete affine-embedding test. R6counts repeated offset differences. R7counts repeated exact oriented arrows across extras. R8counts common-domain agreement only for extra-map pairs with≥3agreements and zero disagreements. R7andR8are different: contradictory map pairs still contribute individual agreements toR7.

The five lower-ranked mechanisms also receive2,048fresh supplied-chart fixtures each, **10,240additional synthetic fixtures**. Their [dated scope](../results/idea_marathon_5_20261028/ADDITIONAL_MECHANISM_SCOPE.json) precedes calculation; [preflight results and U5novelty correction](../results/idea_marathon_5_20261028/ADDITIONAL_MECHANISM_PREFLIGHTS.json) preserve every outcome. Each references an existing frozen statistic and the same16,384block nulls; there are **no additional p-value endpoints or independent statistical claims**, the run retains23unique p-value comparisons and conservatively uses28-way final correction.

| ID | Synthetic mechanism preflight | Constructive result | Matched existing endpoint |
| --- | --- | --- | --- |
{chr(10).join('| '+x['id']+' | '+read(OUT/'ADDITIONAL_MECHANISM_SCOPE.json')['models'][x['id']]['law']+' | '+str(x['exact_chart_triangles'])+'/2048exact triangles; '+str(x['noncommuting_fixtures'])+'/2048noncommuting; '+x['outcome']+' | '+x['matched_endpoint']+'; same16384nulls, no new p |' for x in preflights['models'])}

U1demonstrates a word-context chart selector; U2a two-wheel nonabelian odometer; U3a copied-motif grammar; U4a stack of prefix packet reversals. U5uses the existing `full_xgak` action-table interpreter and is explicitly an alias, reducing scoped novelty from10to9. The single-wheel irregular-stepping control remains commuting on all83labels. These are partial mechanism existence witnesses, **not complete candidate ciphers**: chart selection alone does not enforce the full nine-message source/opening/no-double law. The tests show how noncommutation and consistent composition can coexist; they do not establish a new Eye mechanism. No unknown-key fitting, language scoring or recovery gate was attempted.

## Verification, preservation and publication

An independent Python vertex-permutation/edge-product enumerator agrees with production groupoid counts on **{audit['independent_groupoid_packets']}packets**, including all69Eye relations. Independent card-to-slot physical actions replay **{audit['physical_packets']}supplied-key packets/{audit['physical_characters']:,}characters**, covering all9books in both laws. Exact null count/no-double audits pass. [Independent audit](../results/idea_marathon_5_20261028/INDEPENDENT_AUDIT.json). Existing iteration58detector correctness controls remain unchanged; this run does not relabel them as discrimination power.

The output inventory, immutable pins, implementation hashes, clock and checks are committed compactly; bulky per-draw files and sample controls stay ignored with hashes and exact regeneration commands in [REPRODUCE.md](../results/idea_marathon_5_20261028/REPRODUCE.md). No historical source, receipt, AGENTS section or answer artifact was changed. The original checkout's earlier dirty changes match the prior published closeout and are preserved. The task-local sparse publication checkout starts at214eb496; only owned new files and ledger/map/HTML edits are staged. No pending idea rows remained; any found during final housekeeping are folded before deletion.

One executor, no subagents; one simulation process at a time with V8pool1, numerical library threads1 and task-local temporary/cache paths. All own helpers are awaited and stop on completion. No private fixture or historical answer was read/hashed/searched; no broad scratch/results/raw/truth content search, game/saves/login/install/contact/external research post, other-process intervention, power/event log or persistent setting change occurred. No readable Eye output, recovery-gate credit/change, cipher identification or Tier2promotion.

NEXT: Validate whether the extra W1→E2 offset cluster survives an independently sampled block-preserving null with a certified conditional distribution, before selecting a cipher family.
'''
    (ROOT/'notes/IDEA_MARATHON_5_20261028.md').write_text(format_prose(note),encoding='utf8')
    # All results, including negative screens, receive explicit Tier1 rows.
    ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();body=old.split('\n\n',1)[1]
    sentences=[
    'On October 28, 2026, five new research personas produced fifteen ideas, nine of which had no exact predecessor in the reviewed ledger and map.',
    'The unchanged passage finder was compared with thirty-two thousand seven hundred sixty-eight random packets that preserve the required symbol counts, openings and repetition rules.',
    f'The study also checked eight thousand one hundred ninety-two artificial cipher packets from nine pinned books and found {len(survivors)} statistical comparisons that survived correction for the full test menu.',
    'All sixty-nine aligned passage closures hold because matching positions force them, while attempts to extend the maps beyond those positions often fail.',
    'No readable Eye text appeared, and the next step is to validate the extra offset cluster with a sampler whose conditional distribution is certified.'
    ]
    ledger_rows=[]
    for idea in catalog['ideas']:
        ident=idea['id'];test=idea['test']
        if ident=='S1':rr=[r for r in results if r['test'].startswith('S1')];numeric='; '.join(r['field']+'/'+r['source']+':p='+pp(r['raw_p'])+',adj='+pp(r['corrected_p']) for r in rr);outcome='UNCLEAR / retrospective matched-null study'
        elif ident=='S2':numeric='69/69timed closures;1365/1365aligned labels;17/76off-time agreements;120simple chains; detailed primary23-way/final28-way endpoints linked';outcome='UNCLEAR / positional identity and conditional frequency leads'
        elif ident.startswith('R'):
            r=next(x for x in rapid if x['test']==ident);numeric=f"value={r['observed']};p={pp(r['raw_p'])};finalBonferroni28={pp(r['corrected_p'])}";outcome='UNCLEAR / corrected retrospective lead' if r['survives'] else 'NOTHING at corrected threshold'
        else:
            x=preflight_by[ident];test=read(OUT/'ADDITIONAL_MECHANISM_SCOPE.json')['models'][ident]['law']+' 2048supplied fixtures; shared frozen '+x['matched_endpoint'];numeric=f"{x['exact_chart_triangles']}/2048exact triangles;{x['noncommuting_fixtures']}/2048noncommuting;shared frozen endpoint{x['matched_endpoint']},16384matchednulls,no new p";outcome='DUPLICATE / zero new cipher coverage' if ident=='U5' else 'UNCLEAR / synthetic mechanism feasible, no Eye discrimination'
        ledger_rows.append(f"| 2026-10-28 / Tier1 / {ident} | {idea['hypothesis']} | {test} | **{outcome}:** {numeric}. | Matched structure and finite-source limits; no readable text/key fit/gate credit; [report](IDEA_MARATHON_5_20261028.md). |")
    section='## Idea marathon5 — October28,2026\n\n15 ideas; nine are new after U5 was identified as an alias. Five personas; two mandatory studies, eight numerical rapid screens and five synthetic mechanism preflights. The initial catalog estimated ten new ideas. Frozen protocol '+read(OUT/'FREEZE.json')['protocol_sha256']+'; null counts16384each; contrasting plants4096each;23primary p-value endpoints; final conservative28-way Bonferroni charges5added mechanism preflights. Full negative/positive statistical menu retained; no Tier2promotion.\n\n| Date / tier / ID | Hypothesis and expected observation | Test | Result and numerical receipt | Limits / comparison |\n| --- | --- | --- | --- | --- |\n'+'\n'.join(ledger_rows)+'\n\nU1–U5 synthetic preflights reuse existing frozen endpoints/nulls and add no new p-values. U5 is the existing full_xgak action-table alias and has0newciphercoverage; four other mechanisms demonstrate feasibility, not identification. All69aligned groupoid closures are forced positional identities; context chart encoders give2048/2048noncommuting consistent synthetic examples. [Full groupoid table](../results/idea_marathon_5_20261028/GROUPOID_TABLE.json), [all23endpoints](../results/idea_marathon_5_20261028/RESULTS.json), [regeneration](../results/idea_marathon_5_20261028/REPRODUCE.md).\n\nNEXT: Validate the extra W1→E2 cluster under a block-preserving sampler with a certified conditional distribution.\n\n'
    ledger.write_text('\n'.join(sentences)+'\n\n'+format_prose(section)+body)
    mp=ROOT/'data/research-map.json';m=read(mp);m['updated']='2026-10-28';m['scope']+=' The owner explicitly requested the October 28 marathon 5 matched-null/groupoid entry; it records retrospective screens and positional identities, not a Tier2 promotion.'
    m['nodes'].append(dict(id='idea-marathon-five-passage-groupoid',parent='stateful',kind='test',status='inconclusive',title='Marathon5: extra passages, matched nulls and partial groupoid',description='Five personas considered15ideas, nine new after the U5alias correction;32,768null packets and8,192supplied-key plants. Initial23-way correction retained; final28-way correction applied.',entryCondition='Iteration58re-found A-E plus13extras; distinguish new passage abundance from closure forced by time-aligned positions.',rule='Unchanged detector;16,384multiset/opening/no-double nulls per family, block family relabelsA-E consistently;4,096plants per law from9pinned books;23inclusive upper-tail p-value endpoints plus5constructive preflights; final conservativeBonferroni28alpha.05, frozen23-way values retained.',observed=f"13extras,3strength5extras,W1/E2fourdistinct offsets;69/69timed relations,1365/1365aligned labels,17/76off-time agreements. {len(survivors)}of23endpoints survive correction. No readable text or key/plaintext fitting.",limits='Retrospective correlated screens. Timed closure is a positional identity. Block relabeling uses a finite feasible transposition-chain generative null, not a certified uniform conditional distribution. Contrasting-law comparisons depend on edited-source/key priors; no family exclusion, recovery-gate credit or Tier2promotion.',next='Validate the extra W1/E2offset cluster using a block-preserving sampler with a certified conditional distribution.',revisitWhen='An independently validated conditional sampler and a new frozen calibration distinguish the additional repeat structure without relying on selected timed closures.',related=[{'id':'isomorph-selection-matched','label':'Frozen18-passage detector replay'},{'id':'family-discrimination-round-two','label':'Earlier F3selection mismatch'}],evidence=[{'path':'notes/IDEA_MARATHON_5_20261028.md','label':'Full marathon report and all outcomes'},{'path':'results/idea_marathon_5_20261028/PROTOCOL.json','label':'Frozen nulls,counts,statistics and correction'},{'path':'results/idea_marathon_5_20261028/RESULTS.json','label':'All23raw/corrected endpoint comparisons'},{'path':'results/idea_marathon_5_20261028/GROUPOID_TABLE.json','label':'Elementary cycles,chains and exact map checks'}]))
    for field in ['title','description','entryCondition','rule','observed','limits','next','revisitWhen']:m['nodes'][-1][field]=format_prose(m['nodes'][-1][field])
    mp.write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({'tests':len(results),'surviving':survivors,'s1':s1,'rapid':rapid,'clock':c}));clock('report and ledger checkpoint')
def inventory():
    # Exact owned files only; never recurse through publication or historical results.
    names=['INPUT.json','NULL_i.jsonl','NULL_ii.jsonl','NULL_i_CHECKS.json','NULL_ii_CHECKS.json']+[f'PLANT_{law}{suffix}' for law in LAW for suffix in ['.jsonl','_CHECKS.json']]
    manifest=[pin('results/idea_marathon_5_20261028/generated/'+n) for n in names]
    put(OUT/'GENERATED_MANIFEST.json',{'files':manifest,'total_bytes':sum(x['bytes'] for x in manifest),'excluded':'Own sparse publication checkout and transient stdout logs/caches; no traversal or historical-answer hashing. Distribution hashes also appear in per-family summaries.'})
    P=read(OUT/'PROTOCOL.json');owned={'notes/IDEAS.md','data/research-map.json'}
    checks=[]
    for x in P['pins']+P['source']['books']:
        if x['path'] in owned:continue
        now=pin(x['path']);checks.append({'path':x['path'],'same':now['sha256']==x['sha256']})
    assert all(x['same'] for x in checks)
    assert pin('results/idea_marathon_5_20261028/CATALOG.json')['sha256']==P['catalog']['sha256']
    production=pin('scripts/idea_marathon_5_20261028.cjs')['sha256']
    assert all(read(OUT/name)['source_sha256']==production for name in ['NULL_i_SUMMARY.json','NULL_ii_SUMMARY.json']+[f'PLANT_{law}_SUMMARY.json' for law in LAW])
    put(OUT/'PRESERVATION.json',{'status':'PASS','checks':checks,'intentional_owned_edits':sorted(owned),'protocol_same':pin('results/idea_marathon_5_20261028/PROTOCOL.json')['sha256']==read(OUT/'FREEZE.json')['protocol_sha256']})
    scripts=['scripts/idea_marathon_5_20261028.py','scripts/idea_marathon_5_20261028.cjs','scripts/idea_marathon_5_20261028_controls.cjs','scripts/idea_marathon_5_20261028_report.py','scripts/idea_marathon_5_20261028_mechanisms.cjs','scripts/idea_marathon_5_20261028_position.cjs','scripts/idea_marathon_5_20261028_run.py','scripts/verify_idea_marathon_5_20261028.py','scripts/verify_idea_marathon_5_20261028_final.cjs']
    put(OUT/'IMPLEMENTATION.json',{'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'scripts':[pin(p) for p in scripts],'semantics':'Statistics/nulls frozen in protocol before sole raw Eye read; implementation hashes recorded and matched across completed distributions. No historical source modified.'})
if __name__=='__main__':
    if sys.argv[1]=='report':generate()
    elif sys.argv[1]=='inventory':inventory()
    else:raise ValueError('command')
