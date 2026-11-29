"""Independent Stage 0 checks for the two-mover deck repair."""

from itertools import pairwise
from random import Random

from br2061_build import stable_reader_output
from br2061_grade import literal
from da2046_model import Scorer, native
from dr2012_model import CELLS, IDENTITY, LENGTHS, SPACE
from ft1578_runtime import ROOT, awake, pin, read, verify, write
from tr2087_build import BR, LEGACY, PROGRAM, WORK, check, command, models
from tr2087_model import bank_legal, draw, grade, ingest_books, packet, physical_paths, reference, scores, wire
from tm2073_sheets import verify_replay


def toy_move(rng, n, size, site, bank):
    for _ in range(1000):
        active = rng.sample(range(n), size)
        pull = list(range(n))
        for p, q in zip(active, active[1:] + active[:1], strict=True):
            pull[p] = q
        if pull.index((site - 1) % n) not in bank:
            return pull
    raise RuntimeError("toy generator could not draw a legal move")


def oracle_toys():
    rng = Random(208700)
    checks = overlap_count = absent = identity_cases = 0
    for index in range(27):
        n = (11, 13, 15)[index % 3]
        deck = rng.sample(range(n), n)
        readers = 4
        space, extra, *ordinary = [0, 3, 6, 8]
        bank = [space, extra, *ordinary]
        pull = toy_move(rng, n, 4, space, bank)
        pull2 = list(range(n)) if index >= 24 else toy_move(rng, n, 5, extra, bank)
        identity_cases += pull2 == list(range(n))
        assert bank_legal(bank, n, space, pull, extra, pull2)
        overlap_count += any(p != a and p != b for p, (a, b) in enumerate(zip(pull, pull2, strict=True)))
        source = [[rng.choice(bank) for _ in range(19)], [ordinary[0], space, ordinary[1], ordinary[0]],
                  [extra, ordinary[1], space, extra, ordinary[0]]]
        glyphs = []
        for body in source:
            cards, encoded = deck[:], []
            for p in body:
                encoded.append(cards[p])
                move = pull if p == space else pull2 if p == extra else list(range(n))
                cards = [cards[(i + 1) % n] for i in move]
            glyphs.append(encoded)
        assert physical_paths(glyphs, deck, space, pull, extra, pull2) == source
        assert all(a != b for body in glyphs for a, b in pairwise(body))
        absent += extra not in source[1]
        trials = []
        for swaps in (1, 2, 3, 6):
            trial = deck[:]
            for _ in range(swaps):
                a, b = rng.sample(range(n), 2)
                trial[a], trial[b] = trial[b], trial[a]
            trials.append(trial)
        for site in (extra, *ordinary, -1, space, 1):
            for horizon in (4, 20):
                observed, alternates = scores(glyphs, deck, space, pull, site, pull2,
                                              readers=readers, word=horizon, trials=trials)
                expected = [reference(glyphs, d, space, pull, site, pull2, readers=readers,
                                      word=horizon, brute=True)[0] for d in (deck, *trials)]
                assert [observed, *[x for x, _ in alternates]] == expected
                assert [observed, *[y for _, y in alternates]] == expected
                checks += 1 + 2 * len(trials)
    assert overlap_count and absent == 27 and identity_cases == 3
    return dict(decks=27, comparisons=checks, overlapping_support=overlap_count,
                extra_absent_from_one_body=absent, identity_extra=identity_cases)


def identity_scorer(build, end):
    dll = native(ROOT / verify(build["scorer_2046"])["path"])
    cases = read(BR / "PILOT_INPUTS.json")["jobs"]
    out = {}
    for label in ("en1", "en2", "fi1", "fi2"):
        check(end)
        entry = cases[f"K-scrambled-24-{label}"]["evaluator_input"]
        archive = read(ROOT / verify(entry)["path"])
        sheet = archive["case"]
        key, glyphs = sheet["key"], sheet["glyphs"]
        # The Basin Reach pilots span widths. Use Separator16 with the same
        # archived frozen practice geometry and source for all four.
        if sum(p != q for p, q in enumerate(key["row"])) != 16:
            from dr2012_model import encrypt, make_key
            from tr2087_model import tm
            from el1774_model import universal_no_double
            rng = Random(f"2087/identity/{label}")
            for _ in range(1000):
                pull = tm.random_move(rng, 16, key["sites"][SPACE])
                if universal_no_double(pull, SPACE, key["sites"]):
                    break
            else:
                raise RuntimeError("could not build legal Separator16 audit sheet")
            key = make_key(key["physical"], 1, key["sites"], pull)
            glyphs = encrypt(key, sheet["plain"])
        deck, pull, space = key["physical"], key["row"], key["sites"][SPACE]
        assert sum(p != q for p, q in enumerate(pull)) == 16
        records = []
        with Scorer(dll, glyphs, pull) as frozen:
            for reset in (deck, archive["deck"]):
                value, winner = frozen.score(reset)
                all_sites = [scores(glyphs, reset, site, pull, -1, IDENTITY)[0] for site in IDENTITY]
                assert all_sites[winner] == min(s for s in all_sites if s >= 0) == value
                assert all_sites[space] == literal(glyphs, reset, pull, space)[0]
                records.append(dict(frozen_score=value, frozen_site=winner,
                                    matching_minimum=value, supplied_site_score=all_sites[space]))
        assert records[0]["supplied_site_score"] == 0
        out[label] = dict(width=16, archived_parent=entry, results=records)
    return out


def archived_repair(end):
    label = "K-retained-scramble-16-fi1"
    archived = read(BR / "PILOT_SEAL.json")["jobs"][label]
    raw = (ROOT / verify(archived["input"])["path"]).read_text()
    expected = (ROOT / verify(archived["output"])["path"]).read_bytes()
    header, *lines = raw.splitlines()
    fields = header.split()
    fields[4] = str(end)
    legacy_wire = "\n".join([" ".join(fields), *lines]) + "\n"
    trial_wire = legacy_wire + "-1\n" + " ".join(map(str, IDENTITY)) + "\n"
    rows = {}
    for binary, data in ((LEGACY, legacy_wire), (PROGRAM, trial_wire)):
        output = command([str(binary), *map(str, models())], end, input=data.encode(), capture_output=True)
        # The stage receipt's exact/search and final cpu line carry timing.
        def stable(blob):
            return b"\n".join(line for line in stable_reader_output(blob).splitlines()
                              if not line.startswith(b"cpu "))
        assert stable(output.stdout) == stable(expected)
        assert b"final 0 1027 0\n" in output.stdout
        inp = WORK / f"archived-{binary.name}.in"
        out = inp.with_suffix(".out")
        inp.write_text(data)
        out.write_bytes(output.stdout)
        rows[binary.name] = dict(input=pin(inp), output=pin(out), exact_trajectory=True)
    return dict(archive=label, archived_input=archived["input"], archived_output=archived["output"],
                comparison="Exact output apart from the exact/search clock and final CPU breakdown", arms=rows)


def roundtrip(end):
    sheet = draw("stage0", "known", "G-EN1", lambda: check(end))
    supplies = packet(sheet, "stage0", "known", true=True)
    arguments = (supplies["glyphs"], supplies["deck"], supplies["space"], supplies["space_pull"],
                 supplies["extra"], supplies["extra_pull"])
    assert scores(*arguments)[0] == reference(*arguments)[0] == 0
    assert verify_replay(sheet["key"], sheet["plain"], sheet["glyphs"]) == LENGTHS
    write(WORK / "known-key.json", sheet)
    # Prove the production reader sees the same score and tests its named outputs.
    out = command([str(PROGRAM), *map(str, models())], end, input=wire(
        supplies, supplies["deck"], supplies["extra"], "K", 45, end), text=True, capture_output=True)
    assert "final 0 1027 0\n" in out.stdout
    native_names = next(line.split()[3:] for line in out.stdout.splitlines() if line.startswith("names "))
    result = dict(deck=supplies["deck"], site=supplies["extra"], score=0, names=list(map(int, native_names)))
    named = grade(supplies, result, sheet)
    assert named["correct"] == CELLS
    path = WORK / "known-key.out"
    path.write_text(out.stdout)
    return dict(score=0, correct_with_supplied_key=CELLS, unnamed_input_correct=named["correct"],
                bodies_reencrypted=len(LENGTHS),
                key=pin(WORK / "known-key.json"), output=pin(path), sizes=sheet["sizes"])


def run_checks(end, build):
    return dict(toy=oracle_toys(), identity=identity_scorer(build, end), archive=archived_repair(end),
                book_copies=ingest_books(), roundtrip=roundtrip(end))


if __name__ == "__main__":
    from tr2087_build import begin, checkpoint
    end = begin("STAGE0_CHECKS")
    build = read(WORK / "BUILD.json")
    checkpoint("STAGE0", status="PASS", builds=build, **run_checks(end, build))
