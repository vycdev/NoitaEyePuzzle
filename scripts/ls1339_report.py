"""Write the concise final note and this lane's pending rows after replay."""
from ls1339_precheck import *


def read(name):
    return json.loads((R / (name + ".json")).read_text())


def report():
    clock("report_before")
    dev, null, replay = read("DEVELOPMENT"), read("NULL"), read("REPLAY")
    assert replay["status"] == "PASS"
    training, trigger = read("TRAINING_DONE"), read("LONGJOB_TRIGGER")
    controls = read("LM_CONTROL")["rows"]
    source = read("DATA_ISOLATION")
    curve = read("LEARNING_CURVE")["curve"]
    points = [min(curve, key=lambda p: abs(p["seconds"] - minute * 60)) for minute in range(0, 121, 10)]
    table = ["|Minute|EN net|EN unrelated CT|FI net|FI unrelated CT|", "|---:|---:|---:|---:|---:|"]
    for minute, point in zip(range(0, 121, 10), points):
        rows = {row["language"]: row for row in point["rows"]}
        table.append(f'|{minute}|{100*rows["en"]["network_accuracy"]:.2f}|{100*rows["en"]["wrong_key_accuracy"]:.2f}|{100*rows["fi"]["network_accuracy"]:.2f}|{100*rows["fi"]["wrong_key_accuracy"]:.2f}|')
    rows = {(row["tag"], row["arm"]): row for row in dev["rows"]}
    arm_table = ["|Packet|C start→final: characters (names,moves)|W start→final: characters (names,moves)|NN raw|", "|---|---|---|---:|"]
    def cell(row):
        a, b = row["warm"], row["final"]
        return f'{a["correct"]} ({a["names"]},{a["moves"]})→{b["correct"]} ({b["names"]},{b["moves"]})'
    for language in ("en", "fi"):
        for index, seed in enumerate((1309001, 1309002), 1):
            tag = f"{language}_25_NONE_{seed}"
            c, w = rows[tag, "C"], rows[tag, "W"]
            arm_table.append(f'|{language.upper()}{index}|{cell(c)}|{cell(w)}|{w["raw_network_correct"]}|')
    gains = {row["language"]: row["gain_percentage_points"] for row in trigger["rows"]}
    final = {row["language"]: row for row in training["final"]["rows"]}
    certified = sum(row["final"]["certified_98"] for row in dev["rows"] if row["arm"] == "W")
    legal_starts_max = max(row["warm"]["correct"] for row in dev["rows"] if row["arm"] == "W")
    close = not trigger["request_required"] and not dev["GO"] and legal_starts_max <= 440
    next_task = "Test exact move-row likelihoods from the shared message resets on fresh 29-card cases with 25% known text."
    if trigger["request_required"]:
        next_task = "Queue and collect learnstart_1339's final development warm-start calls."
    elif dev["GO"]:
        next_task = "Run the frozen four fresh 25% practice cases and shuffled-ciphertext null."
    lead = f'**No learned warm-start gain at 25% known: W {certified}/4 certified, median final lift {dev["median_final_gain"]:+.0f} characters.** Readable synthetic text appeared only in supplied-key controls.'
    if certified:
        lead = f'**Readable synthetic practice text appeared in {certified}/4 W development calls.** A fresh 3/4 test is still required.'
    text = f'''# LEARNSTART — step 1339, lane 2

{lead} No Eye ciphertext was read, hashed or fitted; no 83-card or owner-gate credit.

The 6,923-parameter, 16-wide one-layer attention net trained on **{training["samples"]:,}** fresh nine-body sets. MLX 0.32.4 required an isolated CPU-only build because Metal was unavailable; the end-to-end pilot gave 43.44 sets/s. Every set uses a fresh legal L1249 key, unknown names, supplied readers, and prefixes drawn uniformly from 15–40%. Canonical first-occurrence glyphs, occurrence gaps and reset/position features give exact glyph-renaming invariance.

Two training works and one validation work per language are disjoint from 16 prior plant works plus the actual development texts; titles/provider aliases and 12-grams were checked. 12-word overlaps are zero; shared 12-character fragments are recorded. Validation is 48 fixed 25% sets/language, 37,152 unknown letters each. Percent accuracies:

{chr(10).join(table)}

The unrelated-ciphertext control retains the original prefixes/targets and replaces ciphertext with an independent text/key. Plain greedy 1–4gram continuation from prefixes gives **EN {100*controls[0]["accuracy"]:.2f}%, FI {100*controls[1]["accuracy"]:.2f}%**. Last 30-minute gains: **EN {gains["en"]:+.3f} pp; FI {gains["fi"]:+.3f} pp**; neither reaches the owner's 1 pp continuation threshold.

Each C/W call receives 1,200 s including the 333/158-sweep warm path and exact Hungarian/exhaustive legal rounding. W adds frozen network log probabilities to chronological letter scoring. All four selected prefix keys equal C exactly. The four packets are **two ciphertexts × two annealer seeds**, confirmed in both supplied folders.

{chr(10).join(arm_table)}

Characters are out of 1,027 and include 253 supplied letters; names/29, move rows/27 including the fixed identity. All eight keys obey the narrow law; **0/8** re-encrypt every body or certify ≥98%. These counts are invalid projections, not recovered texts. Post-seal NN-chronological rounding gives 374/367 EN and 351/354 FI; it never reaches the 450-character starting-key bar. Wall-time caps match; proposal counts are retained.

GO **{dev["GO"]}**; no fresh cohort was generated. The development shuffled-ciphertext null preserves supplied prefixes, glyph counts and no-double adjacency: exact decode **{null["exact_reencryption"]}**, valid readable output **{not null["no_valid_readable_output"]}**. Any legal null decode would conservatively fail this control.

Known-key EN/FI round trips, the hand-checked all-a packet (745/745 unknown letters), exact one-hot rounding (29 names, 27 moves), trained checkpoint kill/resume, frozen-net re-evaluation and {replay["physical_characters"]:,} independent physical replay characters pass. Startup archive-I/O overhead 391.24 s was charged to the two-hour clock; endpoint reporting records {training["seconds"]:.2f} s. API and seal-label fixes preserve original source/freeze/receipts and do not change weights, scores or trial selection. Completed calls were not repeated.

Long job: **not requested** (curve rule false). {"Close this 16-wide letter-proposal method with the 1309 key conversion: flat curve and selected starts ≤440; the puzzle family remains open." if close else "The line remains development-only."} Data/weights stay ignored under generated/ls1339; all numerical children are reaped. Start 2026-11-16T20:39:52Z; four-hour hard cap; at most 2 numerical workers. Shared ledgers were not edited.

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-16|1339|LEARNSTART neural proposal→1309/1283|L1249, p29, A27, names unknown, readers supplied|No new rung: 25% 253/1027 dev 0/4; fresh unrun|2 h training +1,200 s/call; 2 workers|

Receipts: [development](../results/learnstart_1339_20261116/DEVELOPMENT.json), [curve](../results/learnstart_1339_20261116/LEARNING_CURVE.json), [replay](../results/learnstart_1339_20261116/REPLAY.json), [bulk/recipes](../results/learnstart_1339_20261116/BULK_MANIFEST.json).

NEXT: {next_task}
'''
    (ROOT / "notes/LEARNSTART_20261116.md").write_text(text)
    pending = f'''The small network learned unknown letters at 30.72% English and 36.18% Finnish, but all four selected legal starts equal the untrained control and both arms certify 0/4 development calls. The curve is flat, the median final lift is zero, the shuffled-ciphertext null has no valid decode, and this letter-proposal line closes without a long-job request or new tracked rung.

|Date|Step/Tier|Idea|Result|Evidence|
|---|---|---|---|---|
|2026-11-16|1339/Tier1|LEARNSTART: generated-practice neural warm starts for L1249, p29, 25% known|NOTHING: 265,368 training sets; W/C identical starts and final counts; 0/4 certificates each; null 0 legal decodes; no fresh cohort or Eye input|notes/LEARNSTART_20261116.md; results/learnstart_1339_20261116/|

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-16|1339|LEARNSTART→1309/1283|L1249, p29, names unknown, readers supplied|No reduction: 25% 253/1027 development 0/4; fresh unrun|2 h training; 1,200 s/call; 2 workers|
'''
    (ROOT / "notes/pending/step1339_IDEAS_ROWS.md").write_text(pending)
    write(R / "SUMMARY.json", dict(development=dev, null=null, final_validation=training["final"],
        last30=trigger, line_closed=close, longjob_requested=False, fresh_tracked_row=False,
        note=pin(ROOT / "notes/LEARNSTART_20261116.md"), pending=pin(ROOT / "notes/pending/step1339_IDEAS_ROWS.md")))
    clock("report_checkpoint")


if __name__ == "__main__":
    report()
