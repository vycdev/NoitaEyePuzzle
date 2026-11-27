"""Recount the saved chart calibration and round-trip the practice adapter."""

from collections import Counter
import json

from cc1886_chart import OUT
from cc1886_release import project_practice
from cc1886_run import STRATA, statistics
from es1884_load import digest, load_eye, pin, read
from es1884_recipe import project_practice as parent_project
from fs1883_geometry import forks
from fs1883_sources import ALPHABET, Book, encode, make_pair, rng


def main():
    main = read(OUT / "MAIN_SUMMARY.json")
    rule = read(OUT / "RELEASE_RULE.json")
    pools = {}
    prepared = []
    for lang, law in STRATA:
        arm = f"{lang}/{law}"
        receipt = read(OUT / f"MAIN_{lang.upper()}_{law.upper()}.json")
        assert len(receipt["cases"]) == 40
        assert len({r["label"] for r in receipt["cases"]}) == 40
        for kind in ("baseline", "first", "selected", "shuffle"):
            rows = [r[kind] for r in receipt["cases"]]
            expected = statistics(rows)
            assert json.loads(json.dumps(expected)) == main["per_arm"][arm][kind]
            pools.setdefault((law, kind), []).extend(rows)
        prepared.extend(receipt["cases"])
    for (law, kind), rows in pools.items():
        assert json.loads(json.dumps(statistics(rows))) == main["by_move"][law][kind]
    assert len(prepared) == 240
    all_cores = Counter(min(r["selected"]["core_sizes"]) for r in prepared if r["selected"]["conflict"])
    assert sum(all_cores.values()) == sum(s["selected"]["overall"]["conflicts"] for s in main["per_arm"].values())
    assert all(pin(p["path"]) == p for p in read(OUT / "PROTOCOL.json")["pins"])
    assert sum(s["selected"]["geometry"]["decks"] for s in main["per_arm"].values()) == sum(
        r["selected"]["geometry"] for r in prepared)

    old = load_eye(verify_receipts=True)
    repaired = load_eye(OUT / "EYE_SUPPLY_R.json", verify_receipts=True)
    opening = [tuple(p) for p in old["header"]["opening_pairs"]]
    substituted = repaired["header"]["chart_release"]
    ranking = substituted["ranked_single_releases"]
    assert abs(sum(r["probability"] for r in ranking) - 1) < 1e-12
    assert {r["id"] for r in old["constraints"]} - {r["id"] for r in repaired["constraints"]} == {ranking[0]["record"]}
    assert len(repaired["constraints"]) == len(old["constraints"]) - 1
    generator = rng("cc1886/adapter-smoke/book")
    book = Book(0, "".join(generator.choices(ALPHABET, k=16384)), (), {})
    seed = "cc1886/adapter-smoke/1"
    text = make_pair(book, seed, opening)[0]["FORM"][0]
    practice, details = project_practice(text, seed, language="English", law="L1249")
    assert forks(practice) == opening
    assert details["wrong_soft"]["window"] == 1
    case = next(r for r in old["constraints"] if r["id"] == details["chosen_window_error"])
    (i, p), (j, q) = case["cells"]
    assert practice[i][p] != practice[j][q]
    if rule["adopted"]:
        choices = [c["record"] for c in ranking]
        expected, = rng(f"cc1886/practice-release/{seed}").choices(choices, [c["probability"] for c in ranking])
        assert details["chosen_window_error"] == expected
    else:
        assert (practice, details) == parent_project(text, seed, old, language="English", law="L1249")
    cipher = encode(practice, "L1249", f"{seed}/physical")
    assert forks(cipher) == opening

    closeout = read(OUT / "CLOSEOUT.json")
    smoke = closeout["adapter_smoke"]
    assert smoke["seed"] == seed and smoke["selected_release"] == case["id"]
    assert smoke["glyph_sha256"] == digest(cipher)
    assert smoke["roundtrip_symbols"] == sum(map(len, cipher))
    print(f"Recounted {len(prepared)} cases and replayed the {smoke['roundtrip_symbols']}-glyph adapter control.")


if __name__ == "__main__":
    main()
