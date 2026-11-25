"""Prepare exact spread and concentrated cribs for the archived synthetic plants."""
from itertools import accumulate

from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write
from nj1606_common import CUTS_960, LENGTHS, check_packet, mask, protected_positions, replay, shuffler
from s83_1739_work import proposal_inputs, proposal_signature, replace
from sc1409_replay_io import text_hash

OUT = ROOT / "results/cribshape83_1767_20261125"
WORK = ROOT / "generated/cribshape83_1767"
LANE1 = ROOT.with_name("NoitaEyePuzzle")
ARCHIVES = {
    1739: ROOT / "results/sealed83_840_1739_20261124",
    1753: ROOT / "results/bracket83_1749_20261125",
}
REVISION = "0bcc8255ca0eb40d3992ebe9c7e35d0269350870"
V4W = ARCHIVES[1739] / "V4W_FREEZE.json"
CASES = ("en0", "en1", "fi0", "fi1")
ORDER = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
TOTALS = (720, 840, 960)
SHUFFLE_SEED = 1767840
ASSETS = WORK / "assets"


def deadline():
    clock = read(OUT / "START.json")
    return clock["start_awake"] + clock["hard_awake_seconds"]


def checkpoint(label, **fields):
    left = deadline() - awake()
    record = dict(utc=utc(), remaining_awake_seconds=round(left, 3),
                  awake_seconds=round(read(OUT / "START.json")["hard_awake_seconds"] - left, 3), **fields)
    write(OUT / f"{label}.json", record)
    print(label, fields.get("status"), record["remaining_awake_seconds"], flush=True)
    return record


def start_stage(label):
    assert awake() < deadline(), "Hard awake limit elapsed"
    checkpoint(label + "_START", status="RUNNING", free_bytes=free_disk())


def allocations(lengths):
    assert tuple(lengths) == LENGTHS
    # These are the published 1753, 1739, and inherited 1723 standard cuts.
    spread = {720: [67, 70, 82, 69, 98, 87, 83, 84, 80],
              840: [78, 81, 96, 81, 114, 102, 97, 98, 93],
              960: list(CUTS_960)}
    assert all(sum(spread[t]) == t for t in TOTALS)
    offsets = list(accumulate(lengths, initial=0))
    return {str(t): {"S": spread[t],
                     "C": [max(0, min(size, t - offset)) for size, offset in zip(lengths, offsets[:-1], strict=True)]}
            for t in TOTALS}


def prefix_lengths(packet):
    return [body.index(None) if None in body else len(body) for body in packet["crib"]]


def inferred_openings(ciphertext, crib):
    """Transfer letters between equal reset-anchored glyph paths."""
    known_by_path = {}
    for glyphs, letters in zip(ciphertext, crib, strict=True):
        path = ()
        for glyph, letter in zip(glyphs, letters, strict=True):
            if letter is None:
                break
            path += (glyph,)
            assert known_by_path.setdefault(path, letter) == letter
    result = []
    for glyphs in ciphertext:
        path, known = (), []
        for glyph in glyphs:
            path += (glyph,)
            if path not in known_by_path:
                break
            known.append(known_by_path[path])
        result.append(known + [None] * (len(glyphs) - len(known)))
    return result


def allocate(packet, text, cuts, infer=True):
    supplied = mask(packet | {"crib": text}, cuts)
    if not infer:
        return supplied
    return supplied | {"crib": inferred_openings(supplied["ciphertext"], supplied["crib"])}


def archive_path(spec):
    """Resolve only explicit input pins, with the owning clone as read-only fallback."""
    path = ROOT / spec["path"]
    if not path.is_file():
        path = LANE1 / spec["path"]
    verify(spec, path)
    return path


def archived_cases():
    """Restore exact plaintexts from graded witnesses, never reopening locked files."""
    cases, provenance = {}, {}
    diagnostics = read(ARCHIVES[1753] / "SESSION2_DIAGNOSTICS.json")["misses"]
    for step, directory in ARCHIVES.items():
        intake = read(directory / "SEALED_INPUTS.json")
        grades = read(directory / "GRADE.json")["cases"]
        for tag in CASES:
            name = f"{step}-{tag}"
            pinned = intake["inputs"][tag]
            packet_path, root_path, prefix_path = (archive_path(pinned[field])
                                                   for field in ("packet", "root", "proposal_packet"))
            packet = read(packet_path)
            check_packet(packet, 83)
            grade = grades[tag]
            oracle = diagnostics[tag]["true_row_reader"] if step == 1753 and tag in diagnostics else None
            witness_spec = (oracle or grade)["witness"]
            key = read(archive_path(witness_spec))
            physical = replay(packet, key, "L1249")
            text = [row.copy() for row in key["plaintext"]]
            exact_key = False
            if oracle:
                hard_packet_spec = oracle["inputs"]["packet"]
                hard_packet = read(archive_path(hard_packet_spec))
                assert hard_packet == (packet | {"moves": [[x, row] for x, row in enumerate(key["T"])]})
                assert oracle["correct"] == 1027 and oracle["exact_reset"]
                assert physical == oracle["physical"]
                exact_key = True
                rating = {}
            else:
                rating = grade.get("rating", grade.get("grade"))
                assert text_hash(text) == rating["text_sha256"]
                assert len(rating["residuals"]) == 1027 - rating["correct"]
                for m, i, expected, actual in rating["residuals"]:
                    assert text[m][i] == actual
                    text[m][i] = expected
            assert [len(row) for row in text] == list(LENGTHS)
            assert allocate(packet, text, prefix_lengths(packet), infer=False) == packet
            cases[name] = dict(packet=packet, key=key, text=text, paths=(packet_path, root_path, prefix_path),
                               exact_planted_key=exact_key)
            provenance[name] = dict(packet=pin(packet_path), root=pin(root_path), proposal_packet=pin(prefix_path),
                                    witness=pin(archive_path(witness_spec)), witness_replay=physical,
                                    witness_has_exact_planted_key=exact_key, source_text_sha256=text_hash(text),
                                    source_letters_restored_from_grade=len(rating.get("residuals", [])))
            if oracle:
                provenance[name]["fixed_planted_rows_packet"] = pin(archive_path(hard_packet_spec))
    return cases, provenance


def packet_pair(tag, packet):
    import ws1709_worker

    directory = WORK / "packets"
    directory.mkdir(exist_ok=True)
    pair = tuple(directory / f"{tag}.{kind}.json" for kind in ("packet", "root"))
    check_packet(packet, 83)
    write(pair[0], packet)
    ws1709_worker.NATIVE = ASSETS / "ws1709_root.dylib"
    ws1709_worker.export_root(*pair)
    root = read(pair[1])
    assert root["root_consistent"] and root["root_complete"]
    proposal = proposal_inputs(pair, directory / f"{tag}.prefix.packet.json")
    return pair, proposal


def exposure(text, cuts, packet):
    """Count unknown letters and rows lacking any observed following emission."""
    alphabet = set(range(packet["a"]))
    seen = {x for row, cut in zip(text, cuts, strict=True) for x in row[:cut]}
    hidden = {x for row, cut in zip(text, cuts, strict=True) for x in row[cut:]}
    known_rows = {x for row, cut in zip(text, cuts, strict=True) for x in row[:max(0, cut - 1)] if x}
    used_rows = {x for row in text for x in row[:-1] if x}
    literally_hidden_rows = {x for row, cut in zip(text, cuts, strict=True) for x in row[cut:-1] if x}
    return dict(unseen_alphabet=sorted(alphabet - seen),
                hidden_only_letters=sorted(hidden - seen),
                absent_rows=sorted(used_rows - known_rows),
                absent_rows_at_literal_hidden_positions=sorted(literally_hidden_rows - known_rows))


def matched_shuffle(packet):
    from collections import Counter

    cuts = prefix_lengths(packet)
    protected = protected_positions()
    assert len(protected) == 185
    original = shuffler()
    shuffle = replace(original, ((
        "        source = [row[t] for t in eligible]\n",
        "        if not eligible:\n"
        "            output.append(row[:])\n"
        "            receipt.append(dict(eligible=0, changed=0, attempts=0))\n"
        "            continue\n"
        "        source = [row[t] for t in eligible]\n",
    ),))
    effective = [[-1 if x is None else x for x in body] for body in packet["crib"]]
    glyphs, receipts = shuffle(packet["ciphertext"], effective, protected, SHUFFLE_SEED)
    for m, (before, after, cut, receipt) in enumerate(zip(packet["ciphertext"], glyphs, cuts, receipts, strict=True)):
        eligible = {i for i in range(cut, len(before)) if (m, i) not in protected}
        changed = {i for i, (a, b) in enumerate(zip(before, after, strict=True)) if a != b}
        assert changed <= eligible and bool(changed) == bool(eligible)
        assert len(changed) == receipt["changed"] and len(eligible) == receipt["eligible"]
        assert Counter(before) == Counter(after)
        assert all(a != b for a, b in zip(after, after[1:]))
    assert sum(row["changed"] for row in receipts) > 0
    return packet | {"ciphertext": glyphs}, dict(seed=SHUFFLE_SEED, protected_background=len(protected),
                                                protected_prefixes=cuts, messages=receipts)


def describe_pair(pair, prefix):
    return dict(packet=pin(pair[0]), root=pin(pair[1]), proposal_packet=pin(prefix[0]),
                proposal_signature=proposal_signature(prefix))
