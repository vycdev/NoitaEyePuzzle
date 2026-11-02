"""Build compact reports and lane1 ledgers from verified step932 receipts."""
from short_rule_map932_common import *
import gzip
NEXT='Validate a boundary-aware repeated-passage filter on fresh B2/H3 plants, allowing accidental maximal-window extensions.'
def boundaries():
 counts=collections.defaultdict(lambda:collections.Counter());witnesses=[]
 with gzip.open(G/'main_packets.jsonl.gz','rt')as f:
  for line in f:
   r=json.loads(line)
   if r['arm']!='SINGLE30':continue
   p=r['probe'];pt=r['plaintext'];key=r['rule'],str(r['A']);matched=[]
   for h in r['hits']+r['self_hits']:
    if(h['i'],h['j'],h['d'])!=(p['i'],p['j'],p['offset'])or h['n']<25:continue
    if min(h['t'],p['start']+30)-max(h['s'],p['start'])<25:continue
    left=pt[h['i']][h['s']:h['t']];right=pt[h['j']][h['u']:h['v']];same=left==right;matched.append(same)
    counts[key]['matched_maximal_hits']+=1;counts[key]['equal_full_plaintext_hits']+=same;counts[key]['unequal_full_plaintext_hits']+=not same
    if 25<=h['n']<=34:counts[key]['length25_34_hits']+=1;counts[key]['length25_34_unequal']+=not same
    if not same and len(witnesses)<12:witnesses.append(dict(rule=r['rule'],A=r['A'],key_index=r['index'],probe=p,hit=h,first_plaintext_difference=next(i for i,(a,b)in enumerate(zip(left,right))if a!=b)))
   counts[key]['probes']+=1;counts[key]['discovered_probes']+=bool(matched);counts[key]['probes_with_an_unequal_maximal_hit']+=any(not x for x in matched)
 result=dict(scope='Post-screen descriptive census of discovered windows overlapping the planted30-letter copy by>=25; every underlying hit and plaintext difference independently recounted in Stage4. Not a new signal or selected decision threshold.',counts={r:{a:dict(counts[r,a])for a in ['27','30']}for r in RULES},witnesses=witnesses)
 write(R/'BOUNDARIES.json',result);return result
def run():
 clock('stage5_report_before');t=time.monotonic();assert read(R/'RECOUNT.json')['label']=='PASS';screen=read(R/'SCREEN.json');pilot=read(R/'EQ_PILOT.json');forecast=read(R/'FORECAST.json');recount=read(R/'RECOUNT.json');boundary=boundaries();fold=read(R/'LEDGER_FOLD.json');folded=[x['file']for v in fold.values()for x in v['rows']]
 eq={}
 for rule in ['B2','H3']:
  rr=[r for r in pilot['rows']if r['rule']==rule];pp=[r for r in rr if r['kind']=='PLANT'];nn=[r for r in rr if r['kind']=='NULL'];gain=sum(r['final_legal_key_bits_pruned']or 0 for r in pp);hours=forecast['forecasts'][rule]['30']['gate8_two_worker_upper_hours']
  eq[rule]=dict(label='EQ_WEAK'if gain==0 else'EQ_TOO_BIG'if hours>44 else'EQ_WORKS',forecast_label='EQ_TOO_BIG'if hours>44 else'FORECAST_FITS',exact_plants=sum(r['exact']for r in pp),planted_keys_retained=sum(r['true_key_present']for r in pp),null_keys=sum(r['EQ_keys']for r in nn),legal_key_bits_pruned=gain,early_EQ_rejections=sum(r['early_EQ_rejections']for r in rr),gate8_A30_two_worker_hours=hours,gate_design_earned=gain>0 and hours<=44 and all(r['exact']for r in pp)and not sum(r['EQ_keys']for r in nn))
 assert not any(x['gate_design_earned']for x in eq.values())
 write(R/'RESULT.json',dict(stage2_labels=screen['labels'],stage3=eq,stage4='PASS',step='COMPLETE',actual_input_access=False,owner_gate_credit=False,gate_cases_generated=False,requests_written=False,NEXT=NEXT))
 total_probe_hits=sum(v['matched_maximal_hits']for aa in boundary['counts'].values()for v in aa.values());unequal=sum(v['unequal_full_plaintext_hits']for aa in boundary['counts'].values()for v in aa.values());smallhits=sum(v['length25_34_hits']for aa in boundary['counts'].values()for v in aa.values());smallbad=sum(v['length25_34_unequal']for aa in boundary['counts'].values()for v in aa.values())
 table=[];details=[]
 for rule in RULES:
  aa=screen['stats'][rule];good=sum(s['arms']['JOINT_PAD']['target_successes']for s in aa.values());null=sum(s['arms']['FRESH']['target_successes']for s in aa.values());probe=sum(s['arms']['SINGLE30']['probe_successes']for s in aa.values());mapw=sum(s['arms']['JOINT_PAD']['MAPW_packets']for s in aa.values());all18=sum(s['arms']['JOINT_PAD']['all18_discovered']for s in aa.values());freshhits=sum(s['arms']['FRESH']['qualifying']for s in aa.values())
  table.append(f'|{rule}|{screen["labels"][rule]}|{good}/1152 ({100*good/1152:.2f}%)|{null}/1152|{probe}/1280 ({100*probe/1280:.2f}%)|{all18}/64|{mapw}/64|')
  for A,s in aa.items():
   ar=s['arms'];pad=ar['JOINT_PAD'];single=ar['SINGLE30'];details.append(f'|{rule}|{A}|{pad["target_successes"]}/576|{ar["JOINT_RAW"]["target_successes"]}/576|{single["cross"]["successes"]}/576|{single["self"]["successes"]}/64|{s["capacity_characters"]:.2f}/867|{ar["FRESH"]["qualifying"]}|')
 eqtable=[];costtable=[]
 for rule in ['B2','H3']:
  q=eq[rule];eqtable.append(f'|{rule}|{q["label"]}|{q["exact_plants"]}/2|{q["null_keys"]} in2|{q["legal_key_bits_pruned"]:.0f}|{q["early_EQ_rejections"]}|{q["forecast_label"]}|')
  for A,v in forecast['forecasts'][rule].items():costtable.append(f'|{rule}|{A}|16|{v["rate_min"]:,.0f}–{v["rate_max"]:,.0f}|{v["plant_full_words"]:,}|{v["per_case_two_worker_upper_hours"]:.2f}|{v["gate8_two_worker_upper_hours"]:.2f}|')
 note=f'''# Short-rule Eye-map screen and language-free key test — step932

**All six rules are MAP_COMPATIBLE for affordable repeat transport. B2 and H3 are EQ_WEAK:4/4 fresh synthetic plaintexts are exact and all4 matched nulls have no key in the two-symbol-supplied pilots, but EQ removes0 additional legal-key bits. No readable Eye text appeared; no Eye ciphertext was read, hashed or fitted.**

Start **{START.isoformat()}**, initial commit `{read(R/'START.json')['commit']}`. The never-sleeping Mac charges all UTC elapsed as awake, cap3.5hours. One numerical worker throughout, cap45machine minutes. CLOCK.jsonl records each stage; MACHINE.jsonl charges serial command durations, both discarded construction prechecks and compilation. CLOSE.json records final accounting after verification. No long-job slot, request, other process or system setting was touched.

## Main screen

MAP_THEORY.md and SCREEN.md were frozen before the pilot. Each rule/A has4 pilot keys and32 separate main full keys; the main has384 keys and8,832 packets. Sources are public Gutenberg35 English and11940 Finnish, disjoint from918/923/926 pilot/gate books. All六 rules retain the complete keyword/affine domain. The method copies fields of book-window prose; full-document readability and population source prevalence are not claimed.

|Rule|Label|Padded map opportunity rate|Matched fresh target rate|Single30 repeat discovery|Keys covering all18 targets|Full MAPW packets|
|---|---|---|---|---|---|---|
{chr(10).join(table)}

The primary denominator is64keys*18 overlapping target opportunities. Single30 uses64keys*20 placements, including two same-body offsets. Opportunities overlap and are not independent trials. A zero rate among64 independent key packets gives a95% upper bound of4.57% for a packet having any such control success, conditional on these source/key priors; treating1152 correlated passages as independent would overstate precision. The pilot detected the imposed effect in every rule/A and took{read(R/'PILOT.json')['seconds']:.3f}s, below five machine minutes.

|Rule|A|Padded target successes|Unpadded target successes|Single30 cross-body|Single30 same-body|Estimated copied characters|Fresh global qualifying hits|
|---|---|---|---|---|---|---|---|
{chr(10).join(details)}

The committed map's252 copy constraints become276 after supplying three preceding context letters, below867 free positions. The frozen planning calculation276/q stays below867 in every cell. This is capacity arithmetic, not an independent18-passage probability. Every rule has actual packets satisfying all six pinned MAPW summary clauses. Exact eighteen maximal endpoints and output arrows were not reproduced or fitted; MAP_COMPATIBLE does not establish the full Eye framing or assign model weights. Full-length distributions, key-level tallies and all six map metrics are in SCREEN.json and the pinned bulk.

## Why every rule transports a repeat

For any two decks D,E and matching three-letter reader/action histories, set the output-face permutation pi=E composed with inverse(D). Right-composing both decks with the same position action preserves E=pi composed with D. The common reader selects the same site. No commutation condition on position actions is needed. Without matching histories, three repeated letters clear both memories, guaranteeing a27-letter isomorph core from a30-letter copy for every full key. Context padding guarantees the entire25–34-letter block. This is the step914 transport proof specialized to six keyed short-rule action generators, not a new general theorem.

Every one of7,680 main Single30 tails and6,912 main padded target partitions passes. Every main packet has0 adjacent doubles, as independently verified; avoidance also follows exactly because each action maps reader sites into nonreader sites. Matching partitions do not force detector endpoints: richness, literal overlap, opening cuts, maximal extensions and overlapping charts still matter.

The descriptive boundary census finds **{unequal}/{total_probe_hits}** discovered maximal hits overlapping an intact30-letter copy whose *whole maximal plaintext spans differ*. Restricting the hit length to25–34 gives **{smallbad}/{smallhits}**. The repeat drives a true core, but accidental extensions/transients can include unequal plaintext. BOUNDARIES.json supplies coordinates and first-mismatch indices without publishing source passages. Fresh unmatched-prose controls also have their global chance-hit counts reported above. Thus even repeat-caused isomorphs do not justify blanket equality of every maximal map position. This is a source-hypothesis limitation, not a rule exclusion or new Eye signal.

## EQ pilots, additional bits and forecasts

EQ.md was frozen before the replacement fresh cohort. All8 input-only baseline/EQ outputs were sealed before grading opened any answers. The A30 pilots supply exactly two keyword symbols, leaving four symbols plus affine labels unknown (about32.36 nominal bits); full-width timing supplies none. Every plant/null preserves18 discovered target overlaps, all36 opening/fork facts, all six MAPW clauses and no doubles before solving. Nulls additionally retain each body histogram, complete protected blocks/maximal charts and their boundary pairs, while changing at least30 unprotected positions. They are invalid-cipher structural nulls, not Finnish readability controls.

|Rule|EQ label|Exact plants|Null keys|Additional full-legal bits pruned|Early EQ rejections|A30 size guard|
|---|---|---|---|---|---|---|
{chr(10).join(eqtable)}

B2 plants have1/1 legal key respectively; H3 has62/15 legal keys, all decrypting to the exact planted text and independently re-encrypting all1,027 characters. These H3 aliases do not imply plaintext error or exact original-key identification. Baseline legality alone returns identical survivor sets and rejects both nulls per rule. Empty/empty null ratios are undefined, not infinite bits. No candidate reaches an EQ contradiction in these pilots. The baseline retains EQ audit bookkeeping so its timing is not a benchmark of the untouched918/926 binaries.

|Rule|A|Full-width shards|Measured words/s range|Maximum observed plant words|Two-worker hours/case|Eight-case gate hours|
|---|---|---|---|---|---|---|
{chr(10).join(costtable)}

All64 timed rank shards complete,8,388,608 words per mode in total. Forecasts use exact observed packet word counts, slowest observed rate/1.5, ideal future two-worker scaling, and four maximum plant plus four maximum null workloads with0.5h overhead. They are extrapolations, not bounds; future warmup labels and rates can differ. B2 A30 **56.76h**, H3 A30 **52.25h** exceed44h for the full eight-case gate. No gate design is earned, no gate cases were generated and no request was written. This does not replace earlier English job forecasts, whose scorer/solver/framing differ.

Random-letter supplied-key diagnostics respecting the same equality graph also pass EQ exactly. EQ is a conditional plaintext-equality filter, not a language test; its pilot cannot replace the failed Finnish readability calibration. The owner's98%-plus-proven-equivalence rule is unchanged. Two plants per rule are engineering evidence, not the required fresh four-plant recovery gate.

## Controls, repairs, recount and ledger

Stage0 pins both alphabets' encoder files and expanded encoders for all six rules. Five stored923 crib plants and one stored926 H3 control replay byte-exactly. Since923 never contained a B2 cohort, a stored918 B2 pilot from lane3 was replayed read-only as the explicit substitution; no other clone was written. The new engine matches64 fresh native/reference/physical expansions and four exhaustive384-key catalogues (1,536 tuples), including rank-range partition checks.

Before the first saved screen packet, an encoder precheck caught that core751's unused general non-rail codec omits the short-rule naming sum. A new owned short-rule adapter fixes that mismatch; the pinned discover function is unchanged. Before any EQ solving, the first null construction retained local blocks but changed maximal discovery. That partial cohort was discarded and preserved; stronger null boundaries, a new complete seed namespace and a replacement freeze precede all graded inputs. BUILD_REPAIR.json and EQ_NULL_BUILD_REPAIR.json preserve both repairs; no scientific output was regraded.

The independent previous-occurrence counter and separately written adjacency/interval reducer agree on **9,936 packets and21,760 cross/self hits**, including every endpoint, richness/literal filter, target/control rate and map summary. All432 sampled keys receive physical replay and3,888 body-level zero-position-offset relabelled-state partition controls. Identical reset copies pass the partition test but are deliberately excluded by the detector's literal/opening clauses; they are not claimed qualifying discoveries. All{recount['stage3_input_geometry_checks']} Stage3 input geometries and{recount['stage3_candidate_and_diagnostic_physical_checks']} survivor/diagnostic physical checks pass. All{recount['historical_source_pins_preserved']} historical source pins remain unchanged.

Stage0 pending handoffs:0. Final sync/fold: **{len(folded)}**, {', '.join(Path(p).stem for p in folded)}. Their original gates, source limits and UNKNOWN/EMPTY scopes are preserved; relative links were relocated when moved to IDEAS. In particular930's successful synthetic C1/K1 gates,931's JOINT_WALL and still-running B2 gate, and933's finite C1/K1 EYE_EMPTY and M1/A3 MAP_POOR remain distinct historical results. This run did not read their raw Eye data or edit their scripts/results. README, IDEAS and the research map record this step; AGENTS.md receives no new Completed section.

No private fixture, raw/cached Eye ciphertext, game/save/login, installation, external post/contact, unrelated-process intervention, settings or power/event-log access. New temp/cache/bulk files are confined to this repository's ignored generated area. No family exclusion, plaintext claim, cipher SIGNAL or Tier2 promotion follows. See PREDICTIONS.md for all six conditional queue implications: neither the frozen B2 A27 job nor h3_key_gate is predicted EMPTY by this screen; their independent gates/frozen settings remain prerequisites.

NEXT: {NEXT}
'''
 note=note.replace('All六 rules','All six rules');(ROOT/'notes/SHORT_RULE_MAP_SCREEN_20261102.md').write_text(note)
 # Exactly five complete sentences for a non-specialist.
 daily=f'''We tested six short rules on copied passages from public English and Finnish books.
All six could make the long repeated patterns, so this screen does not predict empty B2 or H3 Eye searches.
The four new synthetic B2 and H3 texts were recovered exactly, while none of the four matching shuffled controls yielded a key.
Requiring equal decoded passages removed no extra keys and did not solve the Finnish reading-test problem.
The independent recount agreed, no Eye ciphertext was read in this run, and {len(folded)} lane reports were folded with their original limits.'''
 rows='\n'.join(f'|2026-11-02 / Tier1 /932-{r}|Repeated book passages under full random {r} keys yield affordable nonzero-offset isomorphs; compare32keys/A with matched fresh prose.|{screen["labels"][r]}; padded{sum(v["arms"]["JOINT_PAD"]["target_successes"]for v in screen["stats"][r].values())}/1152, control0/1152; full MAPW{sum(v["arms"]["JOINT_PAD"]["MAPW_packets"]for v in screen["stats"][r].values())}/64.|Conditional synthetic source/frame; exact Eye endpoints untested, no exclusion or Eye fit. [Report](SHORT_RULE_MAP_SCREEN_20261102.md).|'for r in RULES)
 section=f'''<!-- step932 short-rule-map -->
## Daily summary — November 2, 2026 (UTC), step932

{daily}

## Step932 — Six short-rule map screen and language-free EQ

|Date / Tier / ID|Hypothesis and test|Result and numbers|Scope|
|---|---|---|---|
{rows}
|2026-11-02 / Tier1 /932-EQ|Exact passage equalities prune B2/H3 full-key candidates without a language score; freeze2fresh A30 plants+2structural nulls/rule, two keyword symbols supplied.|EQ_WEAK both:2/2exact each,0/2null keys each,0additional legal-key bits and0early EQ clashes. Baseline alone identical. H3 plant aliases62/15 all exact texts. Eight-case full-width A30 extrapolations56.76h/52.25h, EQ_TOO_BIG size guard.|No Finnish readability replacement, gate design, owner-gate credit, gate cases or request; random equal-class plaintext also passes. [EQ](../results/short_rule_map_screen_20261102/EQ.md).|
|2026-11-02 / Tier1 /932-boundaries|Repeat-caused maximal isomorphs may include unequal plaintext through accidental extensions; recount the frozen Single30 outputs.|Descriptive census:4052/7074 matching maximal hits have unequal whole plaintext spans;3916/6937 among lengths25–34.|Post-screen diagnostic, no selected threshold or Eye claim. Blanket EQ is conditional on true boundaries, not automatically safe even when a repeat generated the core. [Census](../results/short_rule_map_screen_20261102/BOUNDARIES.json).|
|2026-11-02 / Tier1 /932-check|Independent previous-occurrence isomorph counter, graph reducer, physical encoders and exhaustive key catalogues.|PASS:9936packets/21760hits;1536finite key tuples;432physical key replays;3888zero-position-offset partition controls; all survivor sets exact.|Construction prechecks repaired before graded experiments; all historical sources preserved. Three final handoffs folded with original limits. [Recount](../results/short_rule_map_screen_20261102/RECOUNT.json).|
|932-U1 / unstarted|{NEXT}|UNSTARTED; single next agent-only task.|Requires new owner/orchestrator direction; do not start here.|

<!-- /step932 short-rule-map -->
'''
 ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();marker='<!-- step932 short-rule-map -->';end='<!-- /step932 short-rule-map -->'
 if marker in old:old=old[:old.index(marker)]+old[old.index(end)+len(end):]
 ledger.write_text(section+'\n'+old.lstrip())
 (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** Step932 finds all six short rules **MAP_COMPATIBLE** for repeat transport. B2 and H3's language-free test is **EQ_WEAK**.

B2 produced1010/1152 qualifying padded-map opportunities and H31024/1152, with0/1152 matched-control successes each. All six rules produced full MAPW summary witnesses, so this screen predicts no empty B2/H3 Eye run. With two keyword symbols supplied, four fresh A30 synthetic plants recovered exactly and four structural nulls yielded no key, but full legality alone gave identical results: EQ pruned0additional bits. Conservative eight-case A30 gate forecasts are56.76h/52.25h on two workers; neither earns an EQ gate design or repairs Finnish readability.

The independent recount matched9936packets and21760hits. [Step932 report](notes/SHORT_RULE_MAP_SCREEN_20261102.md), [ledger](notes/IDEAS.md), [research map](research-map.html). No Eye ciphertext was read or fitted by step932.

Final ledger handoffs preserve930's C1/K1 synthetic gate passes,931's JOINT_WALL and then-running5/9 B2 gate, and933's finite C1/K1 EYE_EMPTY and M1/A3 MAP_POOR. The separate English H3 package and B2 job retain their own frozen gates; no new request or actual-input authorization comes from this screen. Finnish readability remains unresolved.

NEXT: {NEXT}
''')
 p=ROOT/'data/research-map.json';m=json.loads(subprocess.check_output(['git','show','HEAD:data/research-map.json'],text=True));m['updated']='2026-11-02';node=dict(id='short-rule-map-screen',parent='stateful',title='Six short rules transport repeats; language-free EQ adds no key pruning',kind='test',status='compatible',rule='For shared short-rule actions/readers, matching three-letter histories make equal plaintext a fixed output relabelling for arbitrary deck states; maximal detected boundaries need separate source validation.',observed='Step932: B2/H3/T1/H2/B3/L1 all MAP_COMPATIBLE,32 full random keys per alphabet. B2 1010/1152 and H3 1024/1152 padded opportunities; matched target controls0/1152 each. B2/H3 each2/2 exact A30 plants,0/2 null keys; EQ adds0 legal-key bits. Independent recount9936packets/21760hits.',limits='Synthetic edited book windows and conditional equality interpretation, not the exact18 maximal Eye endpoints. EQ_WEAK and A30 eight-case forecast56.76h/52.25h exceeds44h; no Finnish readability test, four-plant gate, Eye access, gate design or request. Readability cannot follow from equality classes.',next=NEXT,entryCondition='Long shifted isomorphs or equal-plaintext constraints are proposed to screen short keyed deck rules or prune full-key recovery.',description='A controlled repeat-transport and conditional language-free equality test for the six gated short rules, preserving prior finite-menu empty results and independent owner gates.',evidence=[dict(path='notes/SHORT_RULE_MAP_SCREEN_20261102.md',label='Step932 full report and scope'),dict(path='results/short_rule_map_screen_20261102/SCREEN.json',label='Frozen simulation counts'),dict(path='results/short_rule_map_screen_20261102/RESULT.json',label='EQ_WEAK and size guards'),dict(path='results/short_rule_map_screen_20261102/RECOUNT.json',label='Independent full recount')],related=[dict(id='short-rule-opening-crib',label='Earlier finite literal opening menus'),dict(id='small-key-recovery-gate-controls',label='Separate full recovery gates remain required')])
 m['nodes']=[n for n in m['nodes']if n['id']!=node['id']]+[node];summary='Step932: all six short rules transport affordable repeats; B2/H3 EQ adds0 legal-key bits, full A30 gate forecasts exceed44h, independent recount passes.'
 if not any(h.get('summary')==summary for h in m['history']):m['history'].insert(0,dict(date='2026-11-02',summary=summary))
 handoffs=[dict(id='c1k1-gated-eye-framing',parent='stateful',title='C1 and K1 frozen A27 frames exhaust with no Eye key',kind='test',status='excluded',rule='Freeze and pass the owner recovery gate before one ciphertext-only exhaustive run of each exact literal key domain and reset82 frame.',observed='Folded930: both synthetic gates4/4 at1018/1027 with nine certified body-first equivalences and0readable nulls. Folded933: C1 89,308,332 and K1 133,962,498 literal keys/call; parent plus4certified null calls each exhaust0legal/0readable/0caps; independent recount agrees.',limits='Historical lane handoff only; step932 did not read or refit Eye input. Exact frozen A27 C1 affine and K1 nine-trit framing only; no broader carry or loom family exclusion. One earned actual-input run per frame was consumed.',next='Preserve the finite framing exclusions and screen a distinct scoped mechanism before any recovery pilot.',entryCondition='The exact930 C1/K1 affine/reset82 full-key packages are proposed again.',revisitWhen='A genuinely different framing or key law outside these exhausted literal domains is independently specified and synthetically controlled.',description='Separates successful synthetic equivalence gates from the later finite empty Eye searches; both limits come from folded lane reports.',evidence=[dict(path='notes/C1K1_KEYGATE_20261102.md',label='Step930 owner-gate outcome and equivalence limits'),dict(path='notes/C1K1_EYE_RUN_20261102.md',label='Step933 exact finite Eye framing outcomes')]),dict(id='joint-passages-v2-ladder',parent='stateful',title='Context-framed joint ladder remains a solver wall',kind='method',status='inconclusive',rule='Measure supplied-information growth on fresh plants with all18passage relations and36opening facts before extrapolating whole-key search.',observed='Folded931: five packets pass18/18+36/36 framing; only1of4plant calls solves, JOINT_WALL. Six fixed.75 family probes make actions the fastest completion target. B2 small_key_gate was5/9 and running at that report; no request submitted.',limits='No whole-key or gate-runtime forecast, source exclusion or owner-gate credit. The historical B2 status is not a current job inspection by step932.',next='Measure an action-only supplied-information curve with labels/readers supplied on fresh context-framed prose.',entryCondition='A joint action/reader/label solver needs a justified scaling forecast.',revisitWhen='A controlled action-prior curve or stronger exact propagator gives measurable growth beyond the current wall.',description='Retains the931 joint-solver and active-gate checkpoint limits without converting capped calls into refutations.',evidence=[dict(path='notes/JOINT_PASSAGES_V2_20261102.md',label='Step931 supplied-information ladder and gate checkpoint')]),dict(id='m1-a3-repeat-rich-screen',parent='stateful',title='M1 and A3 fail the finite shifted repeat-rich screen',kind='test',status='inconclusive',rule='Apply the prewritten shifted-copy source/key screen after independent known-key and reduced-domain controls; poor richness stops before pilot.',observed='Folded933: M1 7/288 any matches,0/288 rich; A3 2/288 any,0/288 rich. Each has6full-size known-key controls and3reduced16-key set comparisons;0doubles in16,288positions; independent pair decisions agree. Both MAP_POOR, no pilot.',limits='Finite source/key-prior warning only, no universal impossibility, full-key gate or Eye call for M1/A3. IoC and entropy are descriptive, without weights or cipher-signal credit.',next='Implement C3 synthetic encoder/inverse controls and apply the same shifted repeat-rich screen before a pilot.',entryCondition='M1 or A3 is proposed for a no-crib recovery pilot because of its small key space.',revisitWhen='A new controlled source/key prior or changed mechanism produces repeat-rich shifted matches without posthoc threshold selection.',description='Preserves the933 synthetic screen separately from its C1/K1 actual-input outcomes.',evidence=[dict(path='notes/C1K1_EYE_RUN_20261102.md',label='Step933 synthetic M1/A3 screen and limits')])]
 for n in handoffs:m['nodes']=[old for old in m['nodes']if old['id']!=n['id']]+[n]
 p.write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n');charge('stage5_reports_and_boundary_census',time.monotonic()-t);clock('stage5_report_complete',folds=len(folded),boundary_maximal_hits=total_probe_hits,unequal_maximal_hits=unequal)
if __name__=='__main__':run()
