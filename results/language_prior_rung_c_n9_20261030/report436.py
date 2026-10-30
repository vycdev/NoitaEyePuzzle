"""Pure report renderer, rehearsed before pilot on all verdict branches."""
import json
from common import ROOT,REPO,clock,save,digest

def render(data):
    lm=data['lm'];pilot=data['pilot'];dev=data['development'];rung=data['rung']
    lines=['# Language-prior rung (c), N9 — step436','',
        f'**Verdict: {data["verdict"]}.** No human-readable text appeared: all experimental plaintexts use three anonymous letter classes. Synthetic data only; no Eye input read, hashed or fitted, no owner recovery-gate credit.',
        '', 'Owner/orchestrator Tier1, lane3. Start **2026-10-30T02:21:43Z**; four-hour measured monotonic cap. One computational worker with numerical thread pools set to1. All new task/temp/cache/compiler/bulk writes remain in this task’s directory. Stage clocks and checkpoints are in [CLOCK.jsonl](../results/language_prior_rung_c_n9_20261030/CLOCK.jsonl).',
        '', '## Frozen kernel and source', '',
        'All349 V4_FREEZE pins were checked, using lane5 read-only for its ignored executable. The C++ source was copied byte-for-byte, rebuilt locally, and the selected class of development packet349200000 was reproduced. Its archived input/output seals were checked. No418 or425 paths, seeds or outputs were accessed.',
        '', 'N=9, A=3, two swap factors per letter; nine resets, 476 characters. The 349 packet lengths, TC key prior, opening tree, 12% substitution edits, motif geometry and BE construction remain fixed. Only the background/motif/BE token source changes from uniform independent draws to contiguous mapped book windows. Fork letters remain uniformly distinct. Maximum fork arity 3 equals the alphabet size, so 402 fallback framing is unnecessary.',
        '', 'Fixed map: **0 = AEIOUYÄÖÅ;1 = BCDFGHJKLMNPQRSTVWXZ;2 = SPACE**. Strip recognized Gutenberg wrappers, uppercase NFC, replace other runs by one space. Nine historically pinned books:1400,1342,5186,11940,13691,13920,36190,7000,45046. Each book’s first60% trains the models,60–75% validates them,80–100% supplies plants;75–80% is unused. No cross-book/split windows. Each packet selects one book uniformly. Plants retain manufactured shared openings and copies, so this is a language-like toy source, not nine independently natural passages.',
        '', '## Heldout language precheck', '', '| Order | Heldout bits/character |','|---:|---:|']
    lines += [f'|{order}|{value:.9f}|' for order,value in lm.get('orders',{}).items()]
    lines += [f'|v4 exact body0 marginal|{lm["v4_bits_per_character"]:.9f}|','',
        f'Best model: **{lm["best_bits_per_character"]:.9f}bits/character**, versus **{lm["v4_bits_per_character"]:.9f}**. Order selection uses only heldout text. Add1/2 smoothing; contexts reset at each52-character validation window.',
        '', 'The v4 comparison is its exact **single-body marginal**, uniform iid3 for body0, which has no repeated motif. It is not the full coupled packet likelihood. Therefore this precheck proves a marginal language gain and does not establish that the replacement prior improves the full packet posterior.',
        '', '## Arms and controls', '',
        'A is unchanged349: min2/max4 independent60-second native seeds,420-second whole-case cap, exact Fraction98%ball selection, bootstrap stop at.8. B uses the same pooled catalogue at A’s stopping point, replacing its synthetic source likelihood with the book Markov prior and retaining estimated conditional key-class masses. The prior sums over all six global symbol namings. Hard equality cribs require t<LCP to agree. B uses Float64 log scores/ball sums and lexicographic exact-tie selection; its posterior is conditional on discovered classes. C is omitted to isolate rescoring; no guided-search result is claimed.',
        '', 'O is a pilot control only, using add1/2 n-grams trained on its own planted text. A/B outputs are sealed before O receives the oracle model. It is a favorable empirical control, not a theorem bounding every possible language prior. The null has no plant and uses the ordinary model.',
        '', 'Readability requires the selected decrypt’s book score to exceed the99th percentile under200 random legal TC keys of the same ciphertext. Incomplete decryption scores−infinity. If all200 keys fail complete decoding, the threshold is−infinity; this degeneracy is reported and is not a calibrated natural-language test. No selected complete witness means not readable. Matched nulls retain the first7 labels and draw the rest uniformly without adjacent repeats, exactly as349.',
        '', 'Physical grading is349’s global symbol alignment and98%bar. Every returned key is legal and independently re-encrypts all nine messages. The planted and returned full witnesses plus changed coordinates certify every residual difference is ciphertext-equivalent. Key identity is not required.',
        '', 'Identical reset ciphertext prefixes already force identical plaintext prefixes with injective readers and deterministic updates. Thus these opening cribs can be redundant; removed-class counts below make that explicit. They are not extra secret plaintext information.',
        '', '## Pilot', '', f'Status: **{pilot.get("status")}**. Oracle-separating plants: {pilot.get("oracle_separating_plants","not measured")}/2. Successes: {pilot.get("successes",{})}; readable nulls: {pilot.get("nulls_readable",{})}.',
        '', '## Development', '',f'Status: **{dev.get("status")}**; successes at98%: {dev.get("successes",{})} of {dev.get("plants",0)}. Mean discovered-class entropy reduction A−B: {dev.get("mean_entropy_bits_gained")}bits.',
        '', '| Plant | A correct | B correct | Planted rank A/B | H(A)−H(B), bits | B miss |', '|---:|---:|---:|---|---:|---|']
    for row in dev.get('rows',[]):
        a=row['arms']['A'];b=row['arms']['B'];gain=row['entropy_bits_gained']
        lines.append(f'|{row["tag"]}|{a["accuracy"]:.4%}|{b["accuracy"]:.4%}|{a["planted_rank"]}/{b["planted_rank"]}|{gain if gain is not None else "undefined"}|{b["miss_cause"] or "PASS"}|')
    lines += ['', 'A zero/absent planted-class mass means DISCOVERY, not zero true posterior. A discovered planted class with a failed B selection is a POSTERIOR error in this finite catalogue. Entropy reductions can be negative and are descriptive, not unicity or crib-bit laws.',
        '', '## Fresh rung', '', f'Status: **{rung.get("status")}**. Plants: {rung.get("successes",{})} of {rung.get("plants",0)}; readable nulls: {rung.get("nulls_readable",{})} of {rung.get("nulls",0)}.',
        '', rung.get('blocker','Fresh outputs were sealed together before grading; the fresh rule requires at least3/4 B recoveries and0/4 B-readable nulls.'),
        '', '## Receipts and limits', '',
        'Compact receipts: [FREEZE](../results/language_prior_rung_c_n9_20261030/FREEZE.json), [LM_ENTROPY](../results/language_prior_rung_c_n9_20261030/LM_ENTROPY.json), [PILOT](../results/language_prior_rung_c_n9_20261030/PILOT.json), [DEVELOPMENT](../results/language_prior_rung_c_n9_20261030/DEVELOPMENT.json), [RUNG](../results/language_prior_rung_c_n9_20261030/RUNG.json). Bulk catalogues, inputs, answers and certificates remain ignored with sizes/hashes in GENERATED_MANIFEST.json. REPRODUCE.md gives exact commands.',
        '', 'The four-hour cap includes setup and closeout. No unicity/crib-bit calculation, Eye data, private fixture, historical Eye answer, game/save/login, external post/contact, system/power setting, event log, other-process intervention or global installation was used. Shared README,IDEAS,AGENTS and research-map files are untouched. This toy rung cannot authorize an Eye run.', '']
    return '\n'.join(lines)

def main():
    load=lambda name:json.loads((ROOT/name).read_text())
    data=dict(verdict=load('VERDICT.json')['verdict'],lm=load('LM_ENTROPY.json'),pilot=load('PILOT.json'),development=load('DEVELOPMENT.json'),rung=load('RUNG.json'),forecast=load('FORECAST.json') if (ROOT/'FORECAST.json').exists() else {})
    text=render(data);(REPO/'notes/LANGUAGE_PRIOR_RUNG_C_N9_20261030.md').write_text(text)
    save('REPORT_RECEIPT.json',dict(report_sha256=__import__('hashlib').sha256(text.encode()).hexdigest(),checkpoint=clock('report_checkpoint')))

if __name__=='__main__':main()
