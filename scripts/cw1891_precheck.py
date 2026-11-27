"""Replay archived row counts and the hard Eye supply before the freeze."""

from itertools import combinations

from es1884_build import committed_rows
from es1884_load import letter_records, load_eye
from fs1883_geometry import forks

from cw1891_intake import (CC, CP, ES, FL, LANGUAGE, OUT, ROOT, begin, check_bytes, clock,
                          cpu, get_packet, input_json, pin, read, report)
from cw1891_metrics import Geometry, geometry_for, measure


def eye_geometry():
    recipe = read(ROOT / CC / "RECIPE_R.json")
    bundle_path = ROOT / recipe["repaired_bundle"]["path"]
    check_bytes(bundle_path.read_bytes(), recipe["repaired_bundle"])
    bundle = load_eye(bundle_path)
    glyphs = bundle["header"]["receipts"]["glyphs"]
    raw = (ROOT / glyphs["path"]).read_bytes()
    check_bytes(raw, glyphs)
    _, rows = committed_rows(raw)
    lengths = list(map(len, rows))
    pairs = forks(rows)
    hard = letter_records(bundle)
    links = [r["cells"] for r in hard if r["relation"] == "letter_equal"]
    geometry = Geometry(lengths, pairs, [])
    # All hard opening equalities must exactly coincide with the glyph-derived relation.
    assert set(map(tuple, bundle["header"]["opening_pairs"])) == set(pairs)
    rebuilt = {((a, t), (b, t)) for a, b, depth in pairs for t in range(depth)}
    assert {tuple(map(tuple, edge)) for edge in links} == rebuilt
    different = {tuple(map(tuple, r["cells"])) for r in hard if r["relation"] == "letter_different"}
    assert different == {((a, t), (b, t)) for a, b, t in pairs}
    for a, b in different:
        assert geometry.labels[geometry.index[a]] != geometry.labels[geometry.index[b]]
    assert len(geometry.classes) == bundle["header"]["hard_letter_partition"]["classes"] == 918
    assert bundle["header"]["known_letters"] == 0 and len(pairs) == len(list(combinations(rows, 2)))
    legacy = read(ROOT / ES / "RECIPE.json")
    check_bytes((ROOT / legacy["bundle"]["path"]).read_bytes(), legacy["bundle"])
    crib = []
    for old, guessed in zip(legacy["crib"]["eye"], (10, 25, 50), strict=True):
        seed = {(0, i) for i in range(guessed)}
        assert seed == set(map(tuple, old["cells"]))
        reached = len(geometry.close({geometry.index[cell] for cell in seed}))
        assert reached == old["fixed"]
        crib.append(reached)
    assert crib == [42, 85, 110]
    window_links = [r["cells"] for r in bundle["constraints"]
                    if r["class"] == "window" and r["relation"] == "letter_equal"]
    assert len(window_links) == 148
    return geometry, window_links, dict(classes=len(geometry.classes), legacy_reach=crib,
                                        fork_pairs=len(pairs), hard_equalities=len(links),
                                        revised_bundle=pin(bundle_path), glyphs=glyphs,
                                        repaired_recipe=pin(ROOT / CC / "RECIPE_R.json"),
                                        original_recipe=pin(ROOT / ES / "RECIPE.json"))


def known(packet, geo):
    return {i for i, (m, t) in enumerate(geo.cells) if packet["crib"][m][t] is not None}


def contiguous(geo, supplied):
    return sum(next((t for t in range(length) if geo.index[m, t] not in supplied), length)
               for m, length in enumerate(geo.lengths))


def practice(tag):
    packet = get_packet(tag)
    text = input_json(f"{tag}_answer")["plaintext"]
    windows = input_json(f"{tag}_windows")["trimmed"]
    geometry = geometry_for(packet, windows, forks(packet["ciphertext"]))
    return text, geometry


def archive_arm(tag, quota):
    text, geo = practice(tag)
    if tag in ("FA", "FB"):
        spec = input_json(f"{tag}_{quota}_mask")
        packet = input_json(f"{tag}_{quota}_packet")
        direct = geo.prefix(spec["cuts"])
        effective = known(packet, geo)
        archive = {i: spec["mask"][m][t] for i, (m, t) in enumerate(geo.cells)}
        assert all(archive[i] == int(i in effective) + int(i in effective - direct)
                   for i in range(len(geo.cells)))
        assert direct <= effective
    else:
        direct = known(input_json(f"{tag}_untied"), geo)
        assert quota in ("untied", "tied")
        effective = known(input_json(f"{tag}_{quota}"), geo)
    if quota != "untied":
        assert effective == geo.one_hop(direct)
    assert all(packet_letter is None or packet_letter == text[m][i]
               for m, row in enumerate((packet if tag in ("FA", "FB")
                                        else input_json(f"{tag}_{quota}"))["crib"])
               for i, packet_letter in enumerate(row))
    return measure(text, geo, direct, effective), contiguous(geo, effective)


def archival_checks():
    cp_path = ROOT / CP / "cp1876_ROW_EXPOSURE.json"
    cp = read(cp_path)["decks"]
    grades = read(ROOT / CP / "cp1876_STAGE1.json")["grades"]
    later = read(ROOT / FL / "fl1887_CHECK_B.json")["decks"]
    checked_rows = 0
    no_new_pairs = {}
    for tag in ("EN0", "EN1", "FI0"):
        name = tag.lower()
        untied, old_prefix = archive_arm(tag, "untied")
        tied, new_prefix = archive_arm(tag, "tied")
        raw = {arm: set(grades[name][arm]["wrong_rows"]) for arm in ("untied", "tied")}
        used = {arm: sorted(x for x in raw[arm] if sum(tied["rows"][x][k] for k in
                       ("original", "copied", "other_hidden"))) for arm in raw}
        expected = cp[name]
        assert used == expected["wrong_used_rows"]
        assert all(used[arm] == later[name][arm]["wrong_letters"] for arm in used)
        assert sorted(raw["untied"] - raw["tied"]) == expected["repaired"]
        assert sorted(raw["tied"] - raw["untied"]) == expected["newly_wrong"]
        assert (old_prefix, new_prefix) == (expected["original_prefix"], expected["tied_prefix"])
        assert tied["distinct_pairs"] - untied["distinct_pairs"] == expected["new_distinct_adjacent_constraints"]
        no_new_pairs[tag] = [untied["distinct_pairs"], tied["distinct_pairs"]]
        rows = {}
        for x in sorted(raw["untied"] | raw["tied"]):
            row = tied["rows"][x]
            rows[str(x)] = {k: row[k] for k in ("original", "copied", "other_hidden")} | dict(
                tied_known_transitions=row["known_transitions"],
                untied_known_transitions=untied["rows"][x]["known_transitions"])
        assert rows == expected["wrong_rows"], name
        checked_rows += len(rows)
    fl_path = ROOT / FL / "fl1887_RUNG_480.json"
    diagnostics = read(fl_path)["grades"]["FA"]["diagnosis"]
    fa, _ = archive_arm("FA", 480)
    for x, row in enumerate(fa["rows"]):
        exposure = {k: row[k] for k in ("original", "copied", "other_hidden", "known_transitions")}
        assert exposure == diagnostics["exposure"][str(x)]
    pairs = {x: [fa["rows"][x][k] for k in ("original", "copied")] for x in diagnostics["wrong_letters"]}
    assert pairs == {3: [0, 0], 6: [2, 2], 9: [4, 1], 17: [2, 2]}
    return dict(cp1876_rows_checked=checked_rows, cp1876_pairs=no_new_pairs,
                fa_480_rows_checked=len(fa["rows"]), fa_480_wrong_row_counts=pairs,
                row_exposure=pin(cp_path), fa480=pin(fl_path))


if __name__ == "__main__":
    begin("PRECHECK")
    archives = archival_checks()
    _, _, eye = eye_geometry()
    manifest = read(OUT / "cw1891_INTAKE.json")
    assert len(manifest["practice"]) == len(LANGUAGE)
    report("STAGE0", dict(**clock(), status="PASS", measured_cpu_seconds=round(cpu(), 6),
                          intake=pin(OUT / "cw1891_INTAKE.json"), archives=archives, eye=eye))
    print(archives, eye)
