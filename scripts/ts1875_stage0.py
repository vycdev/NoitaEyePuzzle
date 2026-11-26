"""Check the existing ledger and rebuild only the published Eye geometry."""

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import time

from ts1875_tree import branches, forks, glyph_windows, postfork_ties, tree, trim


OUT = Path("results/treescan_1875_20261126")
WORK = OUT / "generated"
CLOCK = OUT / "ts1875_clock.jsonl"
LIMIT = 10800


def load(path):
    return json.loads(Path(path).read_bytes())


def save(name, obj):
    destination = OUT / f"ts1875_{name}.json"
    with destination.open("x") as stream:
        json.dump(obj, stream, ensure_ascii=False, indent=2, sort_keys=True)
        stream.write("\n")


def pin(path):
    data = Path(path).read_bytes()
    return dict(path=str(path), bytes=len(data), sha256=sha256(data).hexdigest())


def git(*args):
    return subprocess.check_output(["git", "-c", "pack.threads=1", *args], text=True,
                                   timeout=45).strip()


def awake():
    with CLOCK.open() as stream:
        start = json.loads(stream.readline())["uptime_anchor"]
    return time.clock_gettime(time.CLOCK_UPTIME_RAW) - start


def check():
    if awake() >= LIMIT:
        raise TimeoutError("Step 1875 awake deadline reached")


def checkpoint(event, **details):
    check()
    row = dict(event=event, utc=datetime.now(timezone.utc).isoformat(),
               awake_seconds=round(awake(), 3), **details)
    with CLOCK.open("a") as stream:
        print(json.dumps(row), file=stream)
    print(json.dumps(row), flush=True)


LEDGER = {
    "CRIBTREE_20261108": "Tree as a search condition in the prefix solver, plus synthetic source-shaped joins.",
    "CRIB_DRAG_20261103": "Word-level dictionary and read-path reachability.",
    "TC_VERSE_REFRAIN_SCREEN_20261029": "Constructed repeated refrains on practice corpora.",
    "CRIBBANK2_20261109": "Separate corpus starts and partial fixed-position crib menus.",
    "KALEVALA_TREE_CRIBS_20261104": "Full natural line-start tree counts, with synthetic imposed copies used only for power.",
    "FORM_TEMPLATES_20261102": "Natural nine-record tree scan in 167 documents; no whole-tree hits to score.",
    "CRIBFORM_20261106": "Designed full forms and natural prose continuations in practice.",
    "FRAMEIND_20261126": "Frame-glyph correlation with known geometry and windows.",
    "ADVCYCLE_20261126": "Window-cycle model, with copied practice text imposed by construction.",
    "POSTFORK_20261126": "Same-letter precision and coordinates for 15 early ties.",
}
QUERY = (r"treescan|tree.scan|nine.unit|nine.record|nine.passages|kalevala.tree|cribtree|"
         r"cribbank2|cribform|verse.refrain|form.templates|"
         r"natural.{0,50}(tree.{0,50}window|window.{0,50}tree)")


def main():
    from en1840_measure import CSV, CORPUS, REPAIRS, SKELETON, WINDOWS, rebuild, s3_windows

    check()
    archived = Path("results/advcycle_1854_20261126/STAGE0.json")
    frame_archive = Path("results/frameind_1860_20261126/fi1860_stage0.json")
    tie_archive = Path("results/postfork_1874_20261126/EYE_TIES.json")
    trim_archive = Path("results/commtrim_1761_20261125/STAGE3.json")
    facts_file = Path("notes/EYE_FACTS.md")
    bodies, names, frames, physical = rebuild()
    pairs = forks(bodies)
    opening_tree = tree(pairs, len(bodies))
    split_records = sorted(branches(opening_tree))
    prior = load(archived)["geometry"]
    prior_frame = load(frame_archive)["geometry"]
    digest = sha256(json.dumps(bodies, separators=(",", ":")).encode()).hexdigest()
    assert digest == prior["body_sha256"]
    assert [list(p) for p in pairs] == prior["opening_pairs"] == prior_frame["opening_pairs"]
    assert [[d, group] for d, group in split_records] == prior["opening_tree"] == prior_frame["opening_tree"]
    assert [d for d, _ in split_records] == [2, 5, 9, 20, 24]
    assert [len(group) for _, group in split_records] == [2, 3, 2, 3, 3]
    assert {row[0] for row in bodies} == {66}
    assert {row[2] for row in bodies} == {48, 49}
    assert frames == prior_frame["frames"]
    assert sum(map(len, bodies)) == 1027 and physical == 3108
    facts = facts_file.read_text()
    assert re.search(r"^100\. .*full opening tree", facts, re.M)
    assert re.search(r"^106\. .*48 and 49 at body position 2", facts, re.M)
    assert re.search(r"^124\. .*15 optional letter ties", facts, re.M)
    assert not re.search(r"^125\. ", facts, re.M)
    windows = [tuple(w[k] for k in "isjtn") for w in s3_windows()]
    assert [tuple(w[k] for k in "isjtn") for w in prior["windows"]] == windows
    assert len(windows) == 18 and sum(w[-1] for w in windows) == 515
    assert glyph_windows(bodies, pairs, windows) == windows
    trimmed = trim(windows)
    trim_result = load(trim_archive)
    assert trim_result["trim"] == [9, 9] and sorted(trimmed) == sorted(map(tuple, trim_result["trimmed"]))
    ties = postfork_ties(bodies, pairs)
    expected_ties = []
    fork_by_pair = {(a, b): d for a, b, d in pairs}
    for row in load(tie_archive)["pairs"]:
        (left, p), (right, q) = row["cells"]
        a, b = names.index(left), names.index(right)
        assert p == q and p - fork_by_pair[a, b] == row["clock"]
        expected_ties.append((a, b, p))
    assert len(ties) == 15 and ties == expected_ties
    matches = {}
    for filename in ("notes/IDEAS.md", "data/research-map.json"):
        text = Path(filename).read_text()
        matches[filename] = dict(pin=pin(filename), matching_line_numbers=[
            n for n, row in enumerate(text.splitlines(), 1) if re.search(QUERY, row, re.I)
        ])
    save("stage0", dict(
        base=git("rev-parse", "HEAD"),
        ledger=dict(query=QUERY, records=matches, joint_duplicate=False,
                    related=[dict(pin=pin(f"notes/{name}.md"), scope=scope)
                             for name, scope in LEDGER.items()]),
        geometry=dict(names=names, lengths=list(map(len, bodies)), body_sha256=digest,
                      first_body_glyph=66, body_glyphs=1027, fork_glyphs=sorted({row[2] for row in bodies}),
                      pairs=pairs, splits=split_records, windows=windows,
                      trimmed_windows=trimmed, ties=ties),
        inputs=[pin(p) for p in (CSV, CORPUS, REPAIRS, SKELETON, WINDOWS, archived, frame_archive,
                                 tie_archive, trim_archive, facts_file)],
        eye_crib_comparisons=0,
    ))
    checkpoint("stage0_complete", body_glyphs=1027, pairs=36, windows=18, ties=15,
               exact_ledger_duplicate=False)


if __name__ == "__main__":
    main()
