"""Compact deterministic delivery from sealed step179 receipts; no source/key reads."""
from collections import defaultdict
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
import platform
import re
import subprocess

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
def read(name): return json.loads((OUT/name).read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,x): (OUT/name).write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def clock(stage):
    now=dt.datetime.now(dt.timezone.utc)
    elapsed=(now-dt.datetime.fromisoformat('2026-10-29T16:02:18+00:00')).total_seconds()
    assert elapsed<10800
    with (OUT/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,remaining_seconds=10800-elapsed))+'\n')

def main():
    clock('before_delivery')
    counts=read('CLASS_COUNTS.json')['cases']; census=read('CENSUS.json')['cases']
    injection=read('INJECTION_CERTIFICATES.json')['cases']; validation=read('VALIDATION.json')
    assert validation['verdict']=='PASS' and all(r['full'] for r in injection)
    # Preserve the pretty originals as ignored bulk; compact JSON retains all values.
    for name in ('CLASS_COUNTS.json','REHEARSAL.json'):
        obj=read(name); before=(OUT/name).read_bytes()
        backup=OUT/'generated'/('pretty_'+name)
        if not backup.exists(): backup.write_bytes(before)
        (OUT/name).write_text(json.dumps(obj,separators=(',',':'),ensure_ascii=False)+'\n')
        assert read(name)==obj
    save('ENVIRONMENT.json',dict(python=platform.python_version(),platform=platform.platform(),
        node=subprocess.check_output(['node','--version'],text=True).strip(),
        packages_required='Python standard library and Node standard library only; no installs',
        process_policy='One active worker; Python waits while Node regenerates; no pools; Node single-threaded/v8-pool-size=1; UV threadpool1; all caches task-local',
        priority='No priority elevation requested; below-normal priority was not verified.'))
    bulk=[]
    for p in sorted((OUT/'generated').rglob('*')):
        if p.is_file(): bulk.append(dict(path=str(p.relative_to(OUT)),bytes=p.stat().st_size,sha256=sha(p)))
    save('GENERATED_MANIFEST.json',dict(files=bulk,total_bytes=sum(x['bytes'] for x in bulk),
        scope='Only newly generated task-local bulk, including preserved preliminary/pretty rehearsal receipts; no historical generated file opened.'))
    rows=[]; queryrows=[]; menur=[]; hashrows=[]; groups=defaultdict(list)
    for a,b,c in zip(counts,census,injection):
        z=a['counts']; ident=a['id']; groups[(a['cell'],a['language'])].append((a,b,c))
        factors=' × '.join(f"{r['letter'] if r['letter']!=' ' else 'SPACE'}:{r['distinct_actions']}" for r in z['letters'] if r['distinct_actions']>1)
        if int(z['initial_deck_count'])>1: factors+=f" × {len(z['unqueried_initial_sites'])}! (D)"
        rows.append(f"| {ident} | {a['language'].upper()} | {z['exact_restricted_class_count']} | {z['log2_restricted_class_count']:.6f} | {len(c['common_letters'])}/83 |")
        q=sum(len(r['action_query_sites']) for r in z['letters']); denom=len(z['letters'])*83
        queryrows.append(f"| {ident} | {q}/{denom} ({100*q/denom:.2f}%) | {len(z['initial_query_sites'])}/83 | {sum(len(r['free_layers']) for r in z['letters'])} | {factors} |")
        menur.append(f"| {ident} | {b['menu_keys']} / {b['base_different']} / {b['base_equivalent']} / {b['base_unknown']} | {b['distinct_signatures']} ({b['log2_distinct_signatures']:.6f}) | {b['shortest_witness']}–{b['longest_shortest_witness']} | {b['probe_count']} / {b['greedy_probe_count']} / {b['greedy_total_characters']} | {b['expansions']} |")
        hashrows.append(f"| {ident} | {a['trial']} | {a['book']['id']} / {a['book']['start']} | `{a['input']['sha256']}` |")
    group_rows=[]
    for (model,lang),items in groups.items():
        bs=[b for _,b,_ in items]; allq=sum(sum(len(r['action_query_sites']) for r in a['counts']['letters']) for a,_,_ in items)
        possible=sum(len(a['counts']['letters'])*83 for a,_,_ in items)
        group_rows.append(f"| {model} | {lang.upper()} | {sum(b['menu_keys'] for b in bs)} | {sum(b['base_different'] for b in bs)} / 0 / 0 | {sum(b['probe_count'] for b in bs)} / {sum(b['greedy_probe_count'] for b in bs)} | {allq}/{possible} ({100*allq/possible:.2f}%) |")
    clockrows=[json.loads(line) for line in (OUT/'CLOCK.jsonl').read_text().splitlines()]
    finish=next(r for r in reversed(clockrows) if r['stage']=='independent_validation_complete'); now=dt.datetime.now(dt.timezone.utc)
    total_keys=sum(b['menu_keys'] for b in census); alt=total_keys-12
    total_bfs=sum(b['all_bfs_calls'] for b in census); total_exp=sum(b['expansions'] for b in census)
    report=f"""# Training-key freedom versus functional deck behavior — step179, 2026-10-29

The twelve authenticated full plants have **45 to 3.7977256819669587 × 10^59 distinct training-equivalent transducers** in the exact restricted constructive families. Their fixed-coordinate physical tuple counts and certified functional counts coincide: **5.491853–197.918893 log2 cardinality units**, excluding the83! coordinate gauge. This is a cardinality result conditioned on supplied generating keys, not an entropy or posterior calculation.

The deterministic menu contains **{total_keys} keys:12 bases plus{alt} alternatives**. Every alternative changes future behavior; all{total_keys} response signatures are distinct. There are **0 all-word-equivalent alternatives and0 UNKNOWNs**, with shortest pair witnesses of **2–5 letters**. The{total_bfs} BFS calls use{total_exp:,} pair expansions. No readable plaintext was recovered; the only plaintexts are the supplied, regenerated public-source synthetic training bodies. No Eye input or unknown-key fit was used.

The10.52-bit minimum in the task context omits `main_1_0`: its existing step123 receipt is45 keys, **5.491853 bits**. All12 per-letter selected counts, query counts and reported logarithms reproduce step123, without changing the historical report.

## Scope, preparation and input authentication

The start was **2026-10-29T16:02:18Z**; the hard cap is3 hours (deadline19:02:18Z), with20 minutes reserved for delivery. Only one worker runs at a time. `study.py` waits for its single Node generator child and then computes serially; no process pools or numerical packages are used. All temporary/cache/bulk writes are under this task's ignored `generated/`. No package installation, network fetch, login, contact, external research post, game/process intervention, settings or power/event-log access occurred.

Read-only overlap checks searched `notes/IDEAS.md` and `data/research-map.json` for functional/all-word/training-key/known-text/reachable-set/information-bound terms. Prior tiny equivalence tests and the step123 oracle class are already known; this study adds shortest witnesses, a bounded full-size menu census and an injectivity proof for the exact restricted classes. It does not run174's census on121/141 keys,173–177 outputs,181's unknown-plaintext study, or any unknown-key recovery. Shared ledgers/maps are unedited; the lane1 handoff is `notes/pending/step179_IDEAS_ROWS.md`.

Preparation read the named step123 protocol/seal/jobs/law/information/residual/certificate/factory/manifest/reproduction receipts and its implementation. Old generated/evaluator answers and old generated/certificate keys were neither opened nor hashed. `regenerate.cjs` calls only the pure public `Q.source(trial,'A')` and `makeKey` functions for the **12 existing main tags**, never the old controller or its CLI. A tag's historical `null` flag concerns its separate shuffled companion; the regenerated/authenticated packet here is always the full non-null planted packet. No companion nulls, pilot tags, new full-size tags or held-out windows are generated.

The wrapper refuses all data reads except the exact nine pinned public books, two required public generator protocols and named step123 metadata; historical script dependencies are read as code only. It checks every book's byte size/SHA256 and the historical protocol/generator pins. `AUTHENTICATION.json` gives every dependency path, size and SHA256, and all12 packet identities. Packet authentication hashes the exact historical `JSON.stringify(packet)+'\\n'` bytes in memory. **12/12 INPUT hashes match**. Full keys remain task-local memory and are regenerated for independent verification, rather than opened from historical answers.

| Packet | Existing trial | Book / normalized source start | INPUT packet SHA256 |
|---|---:|---|---|
{chr(10).join(hashrows)}

## Exact finite-training class derivation

Use function composition `(f g)(x)=f(g(x))`. At letter `a`, emit `D[r_a]`, then pull the deck by `U_a=S τ_0 … τ_(m−1)`. A reset plaintext `a_0…a_t` emits at time`t`

`D0[U_(a_0) … U_(a_(t−1))(r_(a_t))]`.

For each output, start at its reader and traverse **every preceding occurrence in reverse chronological order**. Immediately before applying the occurrence of action`U_a`, record its input site in`Q_a`, then apply`U_a`. Record the final site in`I`. This is not a trace only through distinct letters or through first occurrences. Across all9 bodies this includes every repeated occurrence and every reset. The independent validator instead builds forward prefix permutations and, separately for each earlier occurrence, all later suffix permutations; its site sets agree exactly.

If every replacement`V_a` agrees with`U_a` on`Q_a`, induction backward along each recorded dependency shows the replacement visits the same sites and returns the same final initial site. If`D'` agrees with`D0` on`I`, every training ciphertext remains identical. Replacements across different letters combine independently: the induction uses only their individual agreement on the unchanged recorded queries. The full model's universal no-double condition is row-local, `U_a(R)` excludes`r_a`, so retaining it separately for every replacement retains it jointly.

At layer`j`, each action-input query`q∈Q_a` reaches `τ_(j+1)…τ_(m−1)(q)`. Call their set`Q_(a,j)`. Query propagation through **each** suffix layer is essential. If the original pair`{{x,y}}` misses`Q_(a,j)`, its transposition is the identity on all those queries. Replacing it by any pair in the complement also acts identically there. Freeze one free layer per letter by minimum`(|Q_(a,j)|,j)`. Enumerate unordered pairs lexicographically, build the entire action, reject universal no-double violations, and deduplicate by the resulting83-entry action permutation.

For a single selected layer, fixed bijective left/right factors imply `L τ R=L τ' R ⇒ τ=τ'`. Distinct unordered replacement pairs therefore produce distinct actions; the explicit deduplication checks this rather than counting ordered endpoint recipes. Each replacement retains an **exactly m** transposition transcript, including legal repeated pairs. Uniform factors use step123's deterministic minimum-distance factorization padded by equal pairs; TC uses its displayed generating transcript. Original generating swap order is not identified.

With`S,r` fixed, distinct per-letter actions give distinct physical key tuples. The initial deck may independently permute its labels over`83−|I|` sites outside`I`, yielding exactly`(83−|I|)!` possibilities. Only the seven unused deck sites in`main_2_0` and eighteen in`main_2_3` contribute nontrivial factorials. Thus the chosen restricted family's exact count is

`K_restricted = (83−|I|)! × ∏_a c_a`.

This is an exact cardinality for that Cartesian construction and a **constructive lower count** for the complete training-fit set, conditional on the known key/factorization. Counts of free layers or unqueried cells are coverage diagnostics, never entropy lower bounds. Full-support permutation counts and ordered swap-recipe counts are not used as lower bounds.

| Packet | Language | Exact restricted physical AND functional count | log2 of each count | Fixed common actions / reached sites |
|---|---|---:|---:|---|
{chr(10).join(rows)}

The last column means the displayed number of unchanged whole-letter actions reaches all83 sites. Exact factors below also specify all lower counts without floating-point rounding. Factors `letter:c` count distinct actions; every omitted letter has count1.

| Packet | Queried U cells / possible | Initial queried sites | Free layers (not independent variables) | Exact nontrivial factors |
|---|---|---|---:|---|
{chr(10).join(queryrows)}

## Coordinate gauge, invisible completion and genuine functional freedom

For any site permutation`g`, set `D'(gq)=D(q)`, `r'_a=g(r_a)` and `U'_a=g U_a g^-1` (and conjugate`S`/all endpoint pairs). This preserves every output, exact-m transcripts and legality. There are83! coordinate names, **413.899301 log2 units**; none is multiplied into the restricted counts. The full-size gauge negative control certifies all-word equivalence on83 synchronized pairs.

More generally, alterations on a reader-inaccessible invariant component can be completely invisible. The tiny completion fixture changes both actions and deck labels in such a component and passes full paired-deck closure. For a fixed base reachable set`C`, replacements identical to base actions on`C`, and arbitrary label permutations outside`C`, form a certified invisible subfamily. All12 bases reach all83 sites, so this simple invisible subfamily contains only the base.

**A stronger exact separation applies to the entire restricted families, including D permutations.** Let`F` be all letters whose enumerated action list has size1; their full actions are identical in every member. Close the fixed reader bank under only these common actions. `INJECTION_CERTIFICATES.json` supplies83-site rooted parent/action certificates for every plant, with13–27 common actions. These are the12 permitted bases, not another key cohort.

Suppose two members have identical outputs for every finite word. Histories containing only common actions have identical site paths under both keys. Because their reader closure covers all83 sites, equality of these outputs forces **the entire initial decks to agree**, including every label unused by training. For any site`q` in that closure, choose a common-action path to`q`; prepend any letter`b` to the corresponding chronological history. Its final output compares `D[U_b(q)]` under the two keys. Injectivity of the now-identical deck forces their`U_b(q)` values to agree. Doing this for every`q,b` makes every action identical. Thus distinct restricted tuples cannot be all-word equivalent.

This proves the product counts represent **different transducers**, rather than multiplying separately distinguished alternatives without justification. It also rules out residual gauge duplicates or nontrivial all-word-invisible alterations **within these restricted families**. It does not rule out other equivalent keys elsewhere in the complete legal support. The4-key deterministic tiny injection fixture checks all6 pairs independently. This extra analytic certificate was constructed after the menu run; it did not change the frozen selector, caps or probe choices and has no statistical selection interpretation.

## Independent synchronized-site capability gate and frozen census

For two keys, initialize a multi-source FIFO queue with every corresponding reader pair. From`(x,y)`, apply each letter's simultaneous pull `(U_a(x),V_a(y))`. Compare `D_left[x]` and `D_right[y]` before expanding. A closed set containing all roots and having equal labels on every pair is an all-word equivalence certificate: it covers every reversed action word, and reversal is a bijection on finite words. At most83²=6889 pairs exist.

A path with edge letters`b1,…,bd` from reader`a` reaches `U_bd … U_b1(r_a)`. Its actual chronological distinguishing plaintext is **`bd,…,b1,a`**, not`b1,…,bd,a`. Recovering predecessor edges from the leaf naturally gives that reversed order. Multi-source FIFO guarantees no shorter mismatch; tie witnesses are deterministic, without claiming lexicographic minimum. Every witness is encoded as a whole word by a separate physical card-position encoder and a deck-pull encoder.

Capability PASS: four explicit fixtures (noncommuting actions, coordinate conjugation, late first distinction, truly invisible completion),36 exhaustive two-action pairs on3 sites, exhaustive words through the claimed first distinction, and **complete paired-deck state closure**, including all states after a mismatch. The late fixture agrees through length4 and first differs at5. The noncommuting fixture's correct word `[1,0,1]` distinguishes, while the erroneous unreversed-history word `[0,1,1]` does not. Equal-pair padding checks exact-m parity. The full-packet positive control is a legal training-equivalent behavior-changing alternative; the full-packet gauge control is equivalent.

Rehearsal timed all12 authentications, exact class/certificate construction and physical training replay, plus fixtures and the first fixed129-key packet. The first packet census took about0.40s. Preliminary receipts were preserved under ignored `generated/`; the second preparation added the explicit reversed-history trap, complete tiny state closure and invisible-subfamily receipt. It changed no selector or expansion cap. The final `protocol.json`/`protocol.sha256` was sealed **before any other plant's alternative behavior was inspected**; primary code pins remain unchanged.

The selector is: base; reserve the lexicographically first swap of two unused initial sites when available; then **single-letter** alternatives round-robin in alphabet-index order, each selected-layer pair list lexicographic, deduplicated by action, skipping base. Stop at128 alternatives. No future output influences selection. `main_1_0` exhausts its44 alternatives; all other menus contain128. One deck alternative is included in each of the two applicable TC menus.

Frozen pair cap=6889 expansions; frozen plant cap=60,000,000; at most8256 unordered pairs per129-key menu. The latter cap exceeds8256×6889=56,875,584, so the finite pair-state bound fits it. Explicit UNKNOWN handling is retained and never interpreted as equivalence. Actual work is101,719 expansions across all plants, far below the cap and measured time limit.

Initial probes are all distinct base/alternative shortest witnesses. Sort by(length,token word). In menu-index order, compare members still sharing a response signature to their first representative; add a checked shortest witness for each distinction and repeat. Cache equivalence/UNKNOWN certificates. Replay every menu key on every resulting reset word. Distinct full ciphertext response signatures certify a lower bound; only a BFS certificate may equate two keys. Here every signature is distinct, so the exact finite-menu functional count is45 or129. A deterministic greedy cover chooses the probe separating the most remaining unequal-signature pairs, breaking ties by(length,word). Its3–28 probes per plant are a **constructive teaching-set size upper bound for that finite menu**, not a global optimum.

| Packet | Keys / different from base / equivalent / UNKNOWN | Distinct signatures (log2) | Shortest-pair word length range | All probes / greedy probes / greedy chars | Pair expansions |
|---|---|---|---|---|---:|
{chr(10).join(menur)}

| Model | Language | Menu keys | Different alternatives / equivalent / UNKNOWN | All probes / greedy probes | Training action query coverage |
|---|---|---:|---|---|---|
{chr(10).join(group_rows)}

There are480 distinct reset probe words across the12 per-plant suites (deduplicated within each plant), and145 greedy probe selections. Counts are not multiplied across plants or languages. `CENSUS.json` exports all probe token words and greedy subsets; `WITNESSES.json` exports all1608 checked shortest pair witnesses with both ciphertexts and search receipts. Detailed FIFO/search/response receipts live in ignored `generated/main_*.census.json`, authenticated by committed manifests. `CLASS_COUNTS.json` includes every selected-layer query set, free list, action-list digest, menu descriptor and key-identity digest needed to reproduce them.

## Independent physical validation and one two-point prediction statement

`independent_validate.py` imports neither primary algorithms nor old evaluators. It regenerates the same authenticated packets, rebuilds action lists via independent suffix-permutation query construction, checks exact products/factorials, reconstructs every menu key from its public descriptor, and pushes labeled cards through inverse pull maps. All **41,850 exact-m letter transcripts** and universal no-double conditions pass. All13,176 training-body replays pass (**1,503,528 characters**), as do all61,248 menu/probe word replays (**177,675 characters**). An additional independent replay checks all12 simultaneous multi-letter certificates and the full-size gauge control on another13,351 training characters. The validator recomputes signatures and proves every claimed minimum length with independent set-based breadth layers; it also checks every exported equivalence invariant and greedy separation. Result: **PASS**,1608 independent shortest witnesses,12 full restricted-family injectivity certificates,0 mismatches.

Fix `main_0_0` base and menu index1 (P, selected layer1 replaced by pair`[0,1]`). They give the same nine training bodies and satisfy the same model rules. For the reset word **`PE`** (tokens`[15,4]`) they predict **`[32,72]`** and **`[32,26]`**. The first letter agrees; the second differs. This pair is fixed by the selector and first BFS, not chosen for a held-out score.

For an observer given only those nine known plaintext/ciphertext bodies and the model, restricted to these two possible keys, any randomized predictor of the **entire ciphertext of this specified reset word**, evaluated by exact-sequence0/1 error, has worst-case error at least1/2. Under the explicitly equal two-point prior the Bayes error is exactly1/2; choosing each of the two outputs with probability1/2 attains that bound. A deterministic predictor is wrong on at least one key. This statement applies only to this word and this observation/loss contract. It is not an original TC-prior posterior claim or a population failure rate.

In particular, a changed future ciphertext does **not** imply failure of the owner's **98% observed-plaintext plus proven equivalence gate**. This study supplies known plaintext and keys, makes no unknown-plaintext recovery attempt, and runs no gate or actual-Eye experiment. No held-out256-character comparison was added; there is no descriptive/exposed window accuracy to reinterpret. The constructive counts are neither full key entropy, actual-Eye bit reduction, a practical decoder, nor a population recovery bound. Zero distinctions in any other bounded menu would remain inconclusive outside that menu.

## Clocks, preservation and reproduction

Final scientific validation checkpoint: **{finish['utc']}**, **{finish['charged_awake_seconds']:.3f} charged seconds** from the conservative start. Primary census ended16:08:14.709621Z (356.710s); the initial independent validation ended16:08:24.148972Z (366.149s), followed by the final audit adding joint/gauge replays. The task finished research well before the160-minute research allowance, retaining the full delivery reserve. `CLOCK.jsonl` records checks before every stage/plant and checkpoints afterward. There was no helper left running after completion.

See `REPRODUCE.md` for exact serial commands, dependency pins, output seals and ignored-bulk regeneration. This is deterministic exposed synthetic analysis, not a blind planted recovery gate. `GENERATED_MANIFEST.json` records bulk byte sizes/SHA256; `OUTPUT_SEALS.json` seals compact scientific receipts. No shared historical file, ledger, map, source or receipt was edited. The delivery runs the staged artifact-budget check, commits only owned paths and pushes origin main; no research-map build is run in this side lane.

Single proposed next agent-only task: derive and test a constructive common-action probe basis that separates the **entire restricted training class**, with a proved query-size bound, on these same authenticated synthetic packets. This is an analytical chosen-query extension, not an unknown-key campaign or Eye fitting authorization.
"""
    # Space prose quantities while preserving packet IDs, filenames and token arrays.
    report=re.sub(r'\b(The|the|All|all|Only|only|Across|across|For|for|on|under|at|is|of|by|and|or|in|has|took|both|including|contains|includes|with|within|from|using|their|through|reaches|reach|after|before|another|ended|PASS|than)(?=\d)',r'\1 ',report)
    report=re.sub(r'(?<=\d)(?=(?:hours|minutes|seconds|bits|keys|characters|letters|probes|sites|pairs|bodies|bases|alternatives|actions|witnesses|independent|full|unchanged|distinct|per|unordered|unknown|equivalent|common)\b)',' ',report)
    lines=[]
    for line in report.splitlines():
        parts=line.split('`')
        for i in range(0,len(parts),2):
            if i and parts[i] and parts[i][0].isalnum(): parts[i]=' '+parts[i]
            if i+1<len(parts) and parts[i] and parts[i][-1].isalnum(): parts[i]+=' '
        lines.append('`'.join(parts))
    report='\n'.join(lines)+'\n'
    (ROOT/'notes/TRAINING_VS_FUNCTIONAL_KEY_FREEDOM_20261029.md').write_text(report)
    save('SUMMARY.json',dict(menu_keys=total_keys,alternatives=alt,base_equivalent=0,unknown=0,
        distinct_menu_signatures=total_keys,bfs_calls=total_bfs,pair_expansions=total_exp,
        shortest_word_length=2,longest_shortest_word_length=5,
        full_restricted_classes_injective=12,min_physical_and_functional_log2=min(a['counts']['log2_restricted_class_count'] for a in counts),
        max_physical_and_functional_log2=max(a['counts']['log2_restricted_class_count'] for a in counts),
        research_finish_utc=finish['utc'],research_awake_seconds=finish['charged_awake_seconds'],
        no_recovered_readable_text=True,no_eye_access=True,no_gate_run=True))
    receipts=[]
    for p in sorted(OUT.iterdir()):
        if p.is_file() and p.name not in ('OUTPUT_SEALS.json','CLOCK.jsonl'):
            receipts.append(dict(path=p.name,bytes=p.stat().st_size,sha256=sha(p)))
    save('OUTPUT_SEALS.json',dict(utc=now.isoformat(),files=receipts,
        note='Scientific receipt seals after compacting semantically identical JSON. Not a blind answer reveal. CLOCK remains append-only for delivery.'))
    clock('delivery_checkpoint')

if __name__=='__main__': main()
