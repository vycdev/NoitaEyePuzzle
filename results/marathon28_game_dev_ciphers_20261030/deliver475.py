"""Write compact report/handoff from sealed rows; never alters the ledger."""
import csv,datetime as dt,json,math,statistics
from pathlib import Path
import amended as A
S=A.S;D=S.D;ROOT=S.ROOT
def fmt(x,n=4):return 'undefined' if x is None else f'{x:.{n}f}'
def cp(x):return '['+', '.join(fmt(v) for v in x)+']'
def main():
    S.clock('stage5_key_space_before');S.checkseal('AMENDED_MAIN_FREEZE.json')
    z=json.loads((D/'MAIN_V2.json').read_text());cat=json.loads((D/'CATALOG.json').read_text());gate=json.loads((D/'PILOT_GATE.json').read_text());ss=S.readrows(S.G/'main_v2/scores.jsonl')
    novelty=json.loads((D/'NOVELTY_ADDENDUM.json').read_text());nov={x['id']:x for x in novelty['rows']}
    for x in cat['ideas']:x['new_scoped']=nov[x['id']]['new_scoped']
    L=math.lgamma(84)/math.log(2)
    def P(n,k):return (math.lgamma(n+1)-math.lgamma(n-k+1))/math.log(2)
    keyspace={}
    for a in ('SUM83','AFF83','HASH8','TAB83','LCG82'):
        vals={}
        for alpha in (27,30):
            bits={'SUM83':L+math.log2(83)+P(82,alpha),'AFF83':L+math.log2(6806)+alpha*math.log2(82*(83-alpha)),'HASH8':L,'TAB83':L+math.log2(83)+83*P(82,alpha),'LCG82':L+32}[a]
            vals[str(alpha)]=bits
        keyspace[a]=dict(unrestricted_tuple_bits=vals,implemented_sampler_upper_bits=32,deduced_secret_bits=0,solver='For the exact artificial seeded key generator, enumerate <=2^32 seeds and invert a short prefix; 1-2 synthetic bodies suffice for cheap alphabet-validity filtering in principle. No benchmark, uniqueness or recovery gate demonstrated. General freely keyed family is much larger and cannot inherit this seed bound.')
    keyspace['K0']=dict(mechanical='Complete serialized law has an initial83-permutation (413.899301 bits), reader sites, shared shuffle and8 swap pairs per letter. A loose unrestricted permutation-action tuple upper count is (A+1)*log2(83!)+log2(83!/(83-A)!), before gauge quotient; the frozen K0 prior restricts actions substantially.',loose_tuple_bits={str(a):(a+1)*L+P(83,a) for a in (27,30)},deduced_secret_bits=0,solver='No ciphertext-only <=2^40 attack established for the physical K0 family. The finite synthetic trial index is not an inferred developer key. K0 is only PARTIAL by its own reference-rate/S2 definition, with E8 above .30.')
    S.dump(D/'KEY_SPACE.json',keyspace);S.clock('stage5_key_space_checkpoint')
    fields=['id','trial','language','book','flatness','b','bc','S2','E8','passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','joint','Lmax','N4','N8','RF','RF_numerator','RF_denominator','doubles']
    with (D/'MAIN_V2_FEATURES.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows({k:r[k] for k in fields} for r in ss)
    report=[]
    def p(s=''):report.append(s)
    p('# Marathon 28: simple game-programmer ciphers — step475')
    p()
    p('**No CANDIDATE and no readable unknown text.** Eighteen concrete ideas were reviewed; nine are scoped new relative to the named local ledger/map rows after a conservative overlap audit. Five non-deck implementations plus K0 passed controls and the eight-group pilot. In the final fresh32-group cohort, SUM83 and AFF83 are NULL_REACHES; HASH8, TAB83 and LCG82 are NONE. K0 is the reference PARTIAL. No Eye array, hash, key fit, decoding or recovery-gate run occurred.')
    p()
    p('Owner/orchestrator step475, lane3, Tier1. Conservative UTC start **2026-10-30T04:01:26Z**; four-hour cap, full UTC elapsed charged as awake on the owner-described never-sleeping Mac. One serial computational worker, numerical pools1, Node single-thread mode; own process nice10 was observed. Stage checkpoints and remaining budgets are in [CLOCK](../results/marathon28_game_dev_ciphers_20261030/CLOCK.jsonl). No helpers remain running at delivery.')
    p()
    p('The personas were an indie Lua programmer, a demoscene/retro programmer, and a pen-and-paper puzzle designer; these were reasoning perspectives of one executor, not subagents. Each formula below is a short integer/table program. “New” means its concrete formula was absent from the reviewed local ledger and map, not worldwide novelty. [CATALOG](../results/marathon28_game_dev_ciphers_20261030/CATALOG.json) records pseudocode, key-bit formulas, rank, text dependence, nearest prior row, and analytic survival for all18 ideas. Fifteen survive basic channel requirements; whole-text hash and clock-only RNG have no injective decoder, and the literal base5 carry proposal leaves the83-label fixed-length channel. These are validity failures, not claims that every finite isomorph is impossible.')
    p()
    p('The initial sealed catalogue estimated12 new. A stricter final audit treats Fletcher registers, letter tallies and paper wheels as extensions of IM6-M12, IM9-RB and IM6-M13/U2, leaving9/18 new; all three are unbuilt, so no experimental arm changed. [NOVELTY_ADDENDUM](../results/marathon28_game_dev_ciphers_20261030/NOVELTY_ADDENDUM.json) preserves exact nearest-row excerpts, map nodes and the cost×plausibility presentation of the sealed ranks. The top five eligible formulas remain SUM83/AFF83/HASH8/TAB83/LCG82; scores are ordinal judgement, not measured probabilities.')
    p()
    p('|ID / persona|Concrete program|Scoped status / nearest prior|')
    p('|---|---|---|')
    for x in cat['ideas']:
        p(f"|{x['id']} / {x['persona']}|{x['name']}; {'BUILT' if x['build'] else 'DROPPED' if x['drop'] else 'catalogue only'}|{'new' if x['new_scoped'] else 'extension'}; [{x['nearest']}](IDEAS.md)|")
    p()
    p('The survival rule is step198’s exact equality-kernel criterion: paired state paths admit one fixed injective output relabelling iff every pair of positions agrees in equality status. For a generator-wide guarantee, that same symmetry must commute with every input transition. SUM83 has a constant translated state difference; AFF83 composes two affine registers on the right, giving a fixed affine map conjugated by D. Both preserve arbitrary copied words. HASH8, TAB83 and LCG82 lack that general symmetry; synchronized states or special words can still preserve finite blocks. They were not incorrectly dropped on a claim of universal impossibility. All emit numeric labels0..82, each represented by its exact three base5 digits; D is a fixed label lookup, with no dynamically permuted deck in the five implementations. Universal finite-machine representation results mean implementation style alone is not a disjoint mathematical cipher family.')
    p()
    p('|Arm|Encoding/state rule|No-double guarantee|')
    p('|---|---|---|')
    p('|SUM83|x←x+step[a] mod83; emit D[x]; distinct nonzero steps.|Each step is nonzero.|')
    p('|AFF83|Emit D[u*a+v]; (u,v)←(u*alpha[a],v+u*beta[a]) mod83.|beta[a] avoids all A values a−alpha[a]*b.|')
    p('|HASH8|Polynomial31 checksum of last8 input tokens; translated2a bank; spare-site exclusion; shift history.|Injective bank replaces the previous face with one unused face.|')
    p('|TAB83|T[x] is a seed-generated row of A distinct other states; emit D[T[x][a]], then x←T[x][a].|Each row omits x.|')
    p('|LCG82|Rank a+(x>>>16) mod82 in the previous-face hole; absorb a into a32-bit LCG.|Hole mapping is an injection into all83 labels except the last.|')
    p('|K0|Unchanged RA12/TC8 persistent permutation with supplied-key inverse check.|Inherited universal reader/action constraints.|')
    p()
    p('All arms use the same unchanged A+BE3/TB3 public-book plaintext per group, exact nine lengths totaling1,027 characters and the fixed opening tree. The source construction and K0 follow393/406/461, with edit namespace475000000; no generator was adjusted to a ciphertext target. Nine pinned EN/FI books are locally available. Main trials are475200000 upward under the modulo9 book selector, balanced16EN/16FI; pilot uses475010000 upward, balanced4EN/4FI. The implementation loads only the task-local files and the exact inherited source/helper closure in INPUT_CLOSURE; IO receipts enumerate actual reads. Initial filename discovery used task-related glob patterns across notes/scripts/results; content reads used named context files and the runtime closure. Forbidden474 and463 result directories were not opened, searched or hashed.')
    p()
    p('Step172’s canonical detector and counters are copied unchanged. Both the canonical detector and the historical independently implemented detector must return identical windows for every original, null and perturbation packet. Floors are passages/extras/max distinct signed offsets/closure certificates/noncommutations/triangle agreements, thresholds18/13/4/69/119/25. UNKNOWN closure fails; AT_LEAST is a floor certificate rather than an exact count; triangle conflicts veto the triangle hit. The protected-block null is the461 construction: preserve the complete opening plus its fork, per-body histograms, every detected block kernel under one feasible common label permutation, and zero doubles; use2,048 feasibility-conditioned transposition proposals and residual shuffling. Its mixing and uniformity are unverified; retaining planted blocks is deliberate conditioning, not independent mechanistic evidence.')
    p()
    p('Controls:3 toy plants per new arm, both alphabet sizes represented,15 total; Python independently decodes and re-encrypts every toy. The exact paired-map recursion predicts SUM83/AFF83 survival160/160 on every toy; HASH8 predicts9/7/4, TAB83 17/10/6 and LCG82 11/13/5, exactly matching a separately coded pairwise equality-kernel oracle. Every toy also passes supplied global output relabelling and zero-doubles checks. Nine initial artificial serialized per-group fixtures exercised every verdict, undefined E8, S2-only/E8-only PARTIAL and rate equality; three further fixtures validate the amended null precedence. These arithmetic fixtures are instrument checks, not population power evidence.')
    p()
    p('**Preserved preparation correction and fresh replacement main.** The initial frozen implementation defined NULL_REACHES using the full AND criterion, allowing an original PARTIAL when its null reproduced that same partial result. After viewing the first main summary, this was judged too narrow. All original files/cohort475100000 remain intact; no generator, setting, source, counter or measured row changed. The conservative amendment kills a result when its null satisfies the same partial OR criterion and the original has at least one joint hit. The amended serialized fixtures, unchanged pilot gate replay and AMENDED_MAIN_FREEZE preceded the entirely fresh475200000 cohort used below. This is a disclosed post-result protocol correction with a fresh replacement cohort, not a claim that the first freeze already contained the final rule. [AMENDMENT](../results/marathon28_game_dev_ciphers_20261030/AMENDMENT.json) pins both histories.')
    p()
    p('The final kill-first rule is: any adjacent double → DOUBLES_KILL; null joint rate≥fresh original K0’s rate and (null median S2∈[45,95] OR null median E8≤.30), with original joint hits≥1 → NULL_REACHES; original failing that partial predicate → NONE; original satisfying both S2 and E8 conditions → CANDIDATE; otherwise PARTIAL. Undefined E8 cannot satisfy its threshold. This prevents a zero/zero null “success.” K0 is assessed with the same code for completeness, so being reference PARTIAL is not a new lead.')
    p()
    p(f"Pilot PASS: K0 versus own null passages/extras mean contrast−7.75, exact paired two-sided sign-flip p=.015625, both Holm3-rejected; triangle p=.0625. The known floor-killing perturbation replaces every post-fork tail by an independent no-double chain: all8 control packets have zero passages/extras/triangle, each comparison p=.0078125 and Holm-rejected. The pilot completed in{gate['one_worker_pilot_seconds']:.3f}s; doubled main forecast{gate['doubled_main_forecast_seconds']:.3f}s; final main generation, physical validation, scoring and aggregation took{json.loads((D/'MAIN_V2_SEAL.json').read_text())['elapsed_seconds']:.3f}s. Tests resample whole paired groups; overlapping windows are not independent observations.")
    p()
    p('Step424 supplies30/64 K0 joint floors, binomial95[.342797,.597690], E8 median.418788/S2 79.5. Step422’s ec83b5fb table supplies the393 empirical eight-group-median E8 interval[.338647,.539044]. It is a planning reference, not an outcome-conditioned E8 pilot veto. The fresh final K0 median.428480 lies in that window and its16/32 floor rate is compatible with424. No empirical resampling window is claimed as an uncertainty interval for every fresh-key population.')
    p()
    p(S.table(z).strip())
    p()
    p('All entries are whole-group medians except counts/rates. Joint intervals are exact Clopper–Pearson binomial reference95 intervals; fixed book/language quotas can be heterogeneous, so they are not simultaneous mixture guarantees. SUM83 has one S2=0 group: its cohort E8 is conservatively undefined; the median of its31 defined ratios, reported only descriptively, is '+fmt(statistics.median(r['E8'] for r in ss if r['id']=='SUM83' and r['E8'] is not None))+'. No favourable threshold is awarded using that conditional value. Six-hit column order is the six-floor order above; nulls are separate matched controls.')
    p()
    p('|Arm|Flatness|b / bc|Lag bins1–4 /5–8 /9–16 /17–32 /33–64|Lmax / N4 / N8|RF|Groups Lmax≥13|')
    p('|---|---:|---|---|---|---:|---:|')
    for a,x in sorted(z.items()):
        p(f"|{a}|{fmt(x['flatness'])}|{fmt(x['b'])} / {fmt(x['bc'])}|{' / '.join(fmt(v,1) for v in x['lag_profile'])}|{fmt(x['Lmax'],1)} / {fmt(x['N4'],1)} / {fmt(x['N8'],1)}|{fmt(x['RF'])}|{sum(r['Lmax']>=13 for r in ss if r['id']==a)}/32|")
    p()
    p('The lag profile is the median of each bin; separate medians need not add to median S2. Runs are maximal consecutive aligned equalities in lags1..64 after the first divergence; N4/N8 count runs of length≥4/≥8, RF is the fraction of all lag1..64 equalities belonging to runs≥2. The published fixed reference is Lmax/N4/N8=13/2/1 and RF26/83, S2=66 and E8=15/66. The supplemental independent groupby recount matches every run/lag field and integer histogram b/bc for all384 final packets. Full64-lag pooled counts and all original/null flatness scalars are in MAIN_V2.json; per-group compact rows are in MAIN_V2_FEATURES.csv. Doubles are **0/32,576 transitions in each arm**, originals and nulls; no DOUBLES_KILL was hidden by a later verdict.')
    p()
    p('The apparent tradeoff remains: HASH8 and TAB83 can return late or merge into literal shared paths, yet neither produces any qualifying nonliteral passage in32 groups, so all six floors are0/32. AFF83 produces rich isomorph structure but S2=14 is far below45; its null retains the floor rate and low E8. SUM83’s guaranteed shared-word maps are commuting translations; chance detected windows can have other maps and therefore contribute measured noncommutation. This does not contradict the analytic commuting claim. NULL_REACHES here is a conditioned-null outcome, not a family exclusion or proof of a random cipher.')
    p()
    p('|New arm|Unrestricted mechanical tuple bits EN27 / FI30|Exact tested seed-law upper bits|Deduced key bits|')
    p('|---|---|---:|---:|')
    for a in ('SUM83','AFF83','HASH8','TAB83','LCG82'):
        b=keyspace[a]['unrestricted_tuple_bits'];p(f"|{a}|{fmt(b['27'],2)} / {fmt(b['30'],2)}|32|0|")
    p()
    p('These tuple counts include a freely keyed83-label lookup (log2(83!)='+fmt(L,6)+') and do not quotient all equivalent parameterizations. The implemented sampler derives the entire key from one32-bit seed, so the exact artificial seeded variants admit at most2^32 cheap prefix-decryption checks in principle, below2^40; no such attack was run or validated. This says nothing about an unknown developer RNG, label table, parameters or seed law. HASH8 actually has fixed multiplier31/zero history and only D is free; the original catalogue’s extra seed/phase wording is corrected here without altering the sealed catalogue. LCG82’s actual initial last state is the fixed sentinel−1; its unrestricted used tuple is D plus32-bit LCG state. No planted-input statistics deduced secret key bits. K0’s reference PARTIAL does not establish a≤2^40 ciphertext-only attack; the reader/action family has far more mechanical freedom than a32-bit RNG proposal. [KEY_SPACE](../results/marathon28_game_dev_ciphers_20261030/KEY_SPACE.json) distinguishes physical family, tuple counts, gauge caveats and artificial seed support.')
    p()
    p('The final192 originals /197,184 characters pass independent Python forward/inverse replay, each of192 nulls passes histogram/opening/block/no-double checks, and all384 detector outputs agree across both implementations. Empty-output regeneration reproduces final packet bytes, all384 score rows, aggregate and numerical prose exactly. Across the excluded pilot and both main cohorts there are432 distinct originals /443,664 planted characters,432 own nulls and8 perturbation controls; repeat replays are not counted as new plants. No readability search was performed: readable material is only the supplied public corpus plaintext. Nothing here passes the owner’s98% plus proven-equivalence unknown-key gate or authorizes an Eye run.')
    p()
    p('Reproduce scientific rows in a fresh sibling task directory under this clone with empty generated/tmp and generated/cache: study.py controls, pilot and initial main, then amended.py prepare, main and replay, followed by audit475.py. For a later replay keep the original pins and set study.START in memory to the replay UTC time; scientific seed/parameter files stay fixed. Do not run the delivery finalizer during a replay: it owns the original note and pending path. REPRODUCE.md gives exact commands and preservation cautions. [GENERATED_MANIFEST](../results/marathon28_game_dev_ciphers_20261030/GENERATED_MANIFEST.json) pins ignored bulk. Compact scripts/receipts are task-local; shared IDEAS/README/AGENTS/research maps and every other pending file are untouched. No network fetch, package install, game/save/login, private fixture, historical Eye answer, contact/external research post, other-process intervention, power/event-log access or persistent setting change occurred. Git push is the explicitly authorized delivery.')
    p()
    p('NEXT: Prove and tiny-check when one observable register forces all copied-passage maps to commute, identifying the extra hidden state needed to evade that obstruction.')
    note=ROOT/'notes/MARATHON28_GAME_DEV_CIPHERS_20261030.md';note.write_text('\n'.join(report)+'\n')
    hand=['# Step475 pending Tier1 rows','',f"Marathon28 reviewed18 programmer-style generators, including9 scoped new after a conservative overlap audit, and tested five with K0 after a passing eight-group pilot. The fresh replacement cohort found no candidate or readable unknown text: two new arms are NULL_REACHES, three are NONE; the narrow initial null rule and excluded first main are preserved in the report.",'','|Tier / ID|Hypothesis / test|Numerical outcome|Result / limits|','|---|---|---|---|']
    for a in S.ARMS:
        x=z[a];hand.append(f"|1 / step475-{a}|Synthetic83-label generator;32 balanced fresh groups plus own protected-block null; six canonical floors.|E8={fmt(x['E8'],6)}, S2={fmt(x['S2'],1)}, joint{x['joint_count']}/32; doubles0.|{x['verdict']}; no Eye fit/recovery credit; [report](../MARATHON28_GAME_DEV_CIPHERS_20261030.md).|")
    hand.extend(['','|Catalogue ID|Concrete idea and nearest existing row|Scope / status|','|---|---|---|'])
    for x in cat['ideas']:hand.append(f"|IM28-{x['id']}|{x['name']}; nearest {x['nearest']}.|{'new scoped' if x['new_scoped'] else 'extension'}; {'BUILT' if x['build'] else 'DROPPED: '+x['drop'] if x['drop'] else 'CATALOGUE ONLY / NOT RUN'}.|")
    hand.extend(['','NEXT: Prove and tiny-check when one observable register forces all copied-passage maps to commute, identifying the extra hidden state needed to evade that obstruction.'])
    (ROOT/'notes/pending/step475_IDEAS_ROWS.md').write_text('\n'.join(hand)+'\n')
    # Generated inventory includes all preserved old controls/cohorts and fresh replay.
    S.dump(D/'GENERATED_MANIFEST.json',[S.pin(p) for p in sorted(S.G.rglob('*')) if p.is_file()])
    S.clock('report_and_handoff_checkpoint')
if __name__=='__main__':main()
