"""Write the compact FAILMEMO report, ledger and regeneration receipts."""
import posixpath
import re
import shutil

from fm1449_run import NULL, OUT, PRACTICE, ROOT, WORK, begin, checkpoint, watch
from lb1394_common import load, pin, write

NEXT = "Measure reuse of prefix-deck composition checks on EN_c and en1 while preserving the branch trace."
FOLDER = "../results/failmemo_1449_20261119"
MARKER = "## Daily summary — November 19, 2026, step 1449"
FORMS = ("exact", "relabel", "wrong")


def read(name):
    return load(OUT / f"{name}.json")


def fraction(value):
    return f"{value:.2%}"


def run_summary(stage):
    cases = stage["cases"]
    best = lambda form: max(cases[c]["fractions"][form] for c in ("EN_c", "en1"))
    return f"{fraction(best('exact'))} EXACT and {fraction(best('relabel'))} RELABEL"


def status(row):
    return row["status"].replace("_", " ").lower()


def report():
    validation = read("VALIDATION")["cases"]
    stage = read("STAGE2")
    probes = read("PLANT_PROBES")["cases"]
    audit, toys = read("DEAD_AUDIT"), read("TOYS")
    freeze = read("PUBLISHED_FREEZE")
    null = stage["cases"][NULL]["arms"]["shadow"]
    before = stage["cases"][NULL]["arms"]["off"]
    case_rows = []
    for case in PRACTICE:
        if case in validation:
            row = validation[case]
            queued = row["memo"]["planted_expanded"]
        else:
            row = stage["cases"][case]["arms"]["shadow"]
            queued = row["planted_last_queued"]["depth"]
        correct = f'{row["selected_correct"]:,}/1,027' if row.get("selected_correct") else "Abstain"
        case_rows.append(f'| {case} | {status(row)} | {row["certificates"]:,} | {correct} | {queued} |')
    bite_rows = []
    for case in ("EN_c", "en1", NULL):
        data = stage["cases"][case]
        arms = data["arms"]
        measured = arms["shadow"]["memo"]
        pct = [fraction(data["fractions"][form]) for form in FORMS]
        rate = " / ".join(f'{arms[key]["nodes_per_second"]:.1f}' for key in ("off", "exact", "relabel"))
        cache = f'{measured["entries"][0]:,} / {measured["cache_bytes_estimate"][0]/2**20:.1f} MiB'
        refused = f'{measured["refused_inserts"][0]:,}'
        bite_rows.append(f'| {case} | {arms["shadow"]["expanded"]:,} | {" | ".join(pct)} | {rate} | {cache} | {refused} |')
    tie_rows = ", ".join(
        f'{case} {probes[case]["tied_binary"]} at depth {probes[case]["first_informative_depth"]}'
        for case in PRACTICE)
    start = read("START")
    report_path = ROOT / "notes/FAILMEMO_20261119.md"
    report_path.write_text(f"""# FAILMEMO · step 1449

**Readable synthetic text reappeared on EN_a and fi0.** EXACT and RELABEL
saved no expansions on either stalled plant. The search's binary splits
produce distinct states, and each packet uses all 29 card labels. The 30%
gate stopped the panel and the earlier **2/4 C1** result stands.
[Protocol]({FOLDER}/PROTOCOL.json) · [Bite check]({FOLDER}/STAGE2.json)

| 600 s OFF shadow | Expansions | EXACT saved | RELABEL saved | Deck omitted | OFF / EXACT / RELABEL nodes/s | Shared legal cache | Refused entries |
|---|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(bite_rows)}

OFF rates come from the plain 600 s controls. Live cache rates come from
120 s controls. The shadow left every branch in the original queue and
logged each expansion and any would-be cut in its ancestry. The plain and
instrumented searches matched on all shared complete branch records.
At every measured depth, both legal forms saved zero. The 192 MiB key
store stopped admitting entries when full. Binary partitioning rules out
repeat hits even with unlimited storage. The deliberately
incomplete form dropped legal certificates on {toys["wrong_rejected"]}/24 toys.
The saved step-1400 null finished **{status(before)}** in plain OFF and
**{status(null)}** in shadow, with zero certificates and C1 abstaining in both.
[Rate, depth and null receipts]({FOLDER}/STAGE2.json)

| Plant | Run status | Text certificates | C1 correct | Planted depth |
|---|---|---:|---:|---:|
{chr(10).join(case_rows)}

EN_a and fi0 are full-cap RELABEL validation runs. They matched the 1436
C1 and R2 witnesses byte for byte. Both legal keys replayed all nine messages
in each case, certifying EN_a's 13 differing letters. The two stalled rows
are 600 s OFF shadows and show the queued planted depth. Both planted
branches survived. On the isolated planted paths, equally scored binary
choices before the first hidden letter were {tie_rows}. RELABEL merged zero.
[Validation]({FOLDER}/VALIDATION.json) · [Planted probes]({FOLDER}/PLANT_PROBES.json)

EXACT hashes the forward masks of every move row, the initial deck bindings
and all prefix decks. The inverse masks and per-message progress are
derived from those masks and the fixed packet, which also supplies the reader
positions. Lossless root-relative compression and byte comparison resolve
hash collisions. RELABEL fixes any card label used in the full ciphertext,
a supplied deck binding or a graph observation. It sorts the other label
columns by the first deck cell that distinguishes them, leaving physical
positions and move rows fixed. A binary split separates a cell's selected
value from its complement. All descendants retain that distinction, and
each child strictly narrows its parent. EXACT therefore has no repeat
among successfully propagated nodes of this tree. RELABEL has the same
property here because all labels are fixed.
Each packet uses all 29 labels in the supplied prefixes and again in the
hidden tails.

A proof closes only after every child fails legality or already has a
dead-state proof. A legal leaf, an evicted child or unfinished work keeps its
ancestors out of the cache. Both forms reproduced {toys["total_classes"]} key
classes over 24 exhaustive seven-card packets. RELABEL had real cache hits
in toys with unused labels. A separate exhaustive checker rejected all
{audit["checked"]:,} sampled full-size entries and accepted all four planted
positive controls. With the cache off, the modified build and original
build each matched the first 150 EN_c records byte for byte.
[Toys]({FOLDER}/TOYS.json) · [Dead proofs]({FOLDER}/DEAD_AUDIT.json) · [Replay]({FOLDER}/STAGE1_REPLAY.json)

The awake clock started at {start["utc"][11:19]} UTC with
{start["first_free_bytes"]/2**30:.1f} GiB free. The bite checkpoint was at
{stage["awake_seconds"]:,.0f} of 12,600 awake seconds. All solver children
were reaped under the two-worker limit, 4 GiB watchdog and 6 GiB launch
floor. This was revealed synthetic practice, with no recovery-gate credit.
Freeze `{freeze["commit"][:9]}` reached origin before the timed controls.
The validation logs were recovered from a watchdog sampling race after
both solvers exited successfully.
[Children]({FOLDER}/CHILDREN.json) · [Controller addendum]({FOLDER}/WATCHDOG_ADDENDUM.md) · [Reproduce]({FOLDER}/REPRODUCE.md)

NEXT: {NEXT}
""")


def relocate_links(document):
    def shift(match):
        destination = posixpath.normpath(posixpath.join("notes/pending", match[1]))
        return "](" + posixpath.relpath(destination, "notes") + ")"
    return re.sub(r"\]\((\.\./[^)]+)\)", shift, document)


def fold_ledger():
    path = ROOT / "notes/IDEAS.md"
    data = path.read_text()
    pending = ROOT / "notes/pending"
    archive = WORK / "pending"
    archive.mkdir(exist_ok=True)
    history, consumed = [], []
    for item in sorted(pending.glob("*_IDEAS_ROWS.md")):
        spec = pin(item)
        stamp = f"<!-- FOLDED_{item.stem}_{spec['sha256'][:12]} -->"
        if stamp not in data:
            data += "\n\n" + stamp + "\n" + relocate_links(item.read_text().strip()) + "\n"
        shutil.copyfile(item, archive / item.name)
        history.append(dict(source=spec, archive=pin(archive / item.name)))
        consumed.append(item)
    if MARKER not in data:
        results, toys, audit = read("STAGE2"), read("TOYS"), read("DEAD_AUDIT")
        cases = results["cases"]
        dropped = run_summary(results)
        lines = f"""{MARKER}

We tested whether the puzzle solver was revisiting the same card arrangements.
Both versions of the check passed all 24 small examples, and an independent search checked a thousand dead ends from the practice messages.
The checks skipped no guesses on the two stalled examples because the branches preserve different choices and all 29 card labels appear in the messages.
The earlier English and Finnish practice texts reappeared, so the recorded result remains two of four.
Next we will measure whether reusing smaller card-position calculations can speed up the same search.

<!-- BEGIN_FAILMEMO_1449 -->
## Step 1449 · FAILMEMO

| Tier 1 ID | Hypothesis and test | Result |
|---|---|---|
| 1449-LEGAL | Fully closed failures can be shared by identical states or across unnamed-card relabelling. | Both forms matched {toys["total_classes"]} exhaustive key classes on 24 toys and {audit["checked"]:,} sampled proofs passed an independent search. Omitting deck state failed all 24 toy controls. |
| 1449-BITE | A legal cache saves at least 30% of expansions on a stalled 3/8 plant. | NOTHING. Maximum {dropped}. The {cases["EN_c"]["arms"]["shadow"]["expanded"]:,} EN_c and {cases["en1"]["arms"]["shadow"]["expanded"]:,} en1 expansions all survived both legal caches. |
| 1449-C1 | Cache reuse gets new readable practice recoveries under frozen C1. | EN_a and fi0 matched 1,014 and 1,027 correct. The saved null abstained with zero certificates. The 30% stop rule withheld the 3/8 panel and 5/16 handoff. |

[Report](FAILMEMO_20261119.md) · [Receipts]({FOLDER}/)
<!-- END_FAILMEMO_1449 -->

"""
        data = lines + data
    path.write_text(data)
    for item in consumed:
        item.unlink()
    return history


def children_manifest():
    directory = WORK / "runs"
    children = []
    for launch_path in sorted(directory.glob("*.launch.json")):
        child_path = launch_path.with_name(launch_path.name.removesuffix(".launch.json")+".child.json")
        child = load(child_path) if child_path.is_file() else None
        if child is None:
            raise RuntimeError(f"Owned child has no reap receipt: {launch_path.name}")
        children.append(dict(tag=launch_path.name.removesuffix(".launch.json"),
                             launch=load(launch_path), reaped=child))
    write(OUT/"CHILDREN.json", children)
    return len(children)


def main():
    watch.setup()
    begin("CLOSEOUT")
    report()
    folded = fold_ledger()
    count = children_manifest()
    bulk = sorted(path for path in (WORK/"runs").iterdir()
                  if path.suffix in (".jsonl", ".tsv", ".bin"))
    for path in sorted((WORK/"inputs").iterdir()):
        if path.is_file():
            bulk.append(path)
    write(OUT/"BULK_MANIFEST.json", [pin(path) for path in bulk])
    checkpoint("CLOSEOUT", folded=folded, children=count, bulk_items=len(bulk))


if __name__ == "__main__":
    main()
