"""Compare withheld-reader layouts and legal keys with an independent toy oracle."""
from dataclasses import replace
from pathlib import Path
from random import Random
import sys

from cl1466_checks import toy_root
from cl1466_engine import load_case
from ds1484_checks import banks, brute, signature
from ds1484_packets import decrypt, encrypt, legal_row, replay
from kn25_1493_checks import ENGINES, assumptions, check_key, extract, singleton_root
import kn25_1493_lazy as lazy
import ro25b_eager as eager
from lf1458_family import family
from pysat.solvers import Cadical300
from ro25_inputs import LAYOUTS, clamped, from_opened, frame, menu, opened_answer
from ro25b_refute import refute
from ro25b_roots import prepare
from ro25b_runtime import Job, PYTHON, ROOT, WORK, awake, read, setup, write
from sc1409_replay_io import Case, text_hash
from sc1409_sat import FALSE, SEED

HERE = Path(__file__).resolve()
SEED_TOYS = 1504007
ASSETS = ROOT / "generated/ro25_1504/assets"


def build(solver, case, root, arm):
    if arm == "eager":
        return eager.build(solver, case, root, "E+P")
    base, arguments, _, _, _ = lazy.layout("adaptive", case, root)

    class ExhaustiveLazy(base):
        def emit(self, edge):
            choices = super().emit(edge)
            if not choices:
                raise eager.EmptyEmission(edge)
            return choices

    model = ExhaustiveLazy(lazy.MeteredFormula(solver), case, root, *arguments)
    try:
        model.prepare("A")
    except eager.EmptyEmission:
        # Emit has already added the contradiction. Exercise lazy's ordinary
        # adaptive entry point separately below.
        pass
    return model


def toy_child(packet, root, output):
    case = load_case(packet)
    domains = read(root)
    answer = {}
    for arm in ENGINES:
        with Cadical300() as solver:
            solver.configure({"seed": SEED})
            model = build(solver, case, domains, arm)
            keys = {}
            while solver.solve():
                key, pushes = extract(model, solver, arm)
                sig = signature(key["q"], key["T"])
                assert sig not in keys
                keys[sig] = text_hash(key["plaintext"])
                model.block(key, pushes)
        dest = output.with_name(f"{arm}.json")
        start = awake()
        solve = lazy.solve if arm == "lazy" else eager.solve
        solve(case, domains, dest, start + 24, 400, start, start, "adaptive" if arm == "lazy" else "E+P")
        raw = read(dest)
        assert raw["status"] in {"EXHAUSTED", "UNSAT", "UNSAT_ROOT"}, (arm, raw["status"])
        texts = {row["text_sha256"] for row in raw["certificates"]}
        assert set(keys.values()) == texts, (arm, len(keys), len(texts))
        answer[arm] = dict(keys=[[q, moves, digest] for (q, moves), digest in sorted(keys.items())],
                           texts=sorted(texts), production=raw["status"],
                           empty_emission=raw.get("empty_emission"))
    write(output, answer)


def toys(trial_ids, deadline):
    layouts = [dict(row, readers=list(row["readers"])) for row in family(7, 3)]
    legal = [row for row in layouts if row["row_zero_legal"]]
    results = []
    for trial in trial_ids:
        rng = Random(SEED_TOYS + trial)
        folder = WORK / "toys" / f"{trial:02d}"
        layout = rng.choice(legal)
        q = rng.sample(range(7), 7)
        moves = [list(rng.choice(bank)) for bank in banks(7, tuple(layout["readers"]))]
        text = [[rng.randrange(2 if trial % 5 == 0 else 3) for _ in range(12 + j)] for j in range(3)]
        text[1][0] = text[0][0]
        cipher = encrypt(text, q, moves, layout["readers"])
        if trial >= 10:
            cipher[1][0] = (cipher[1][0] + 1) % 7
        sizes = [round(len(row) * 2 / 5) for row in text]
        crib = [row[:n] + [None] * (len(row) - n) for row, n in zip(text, sizes, strict=True)]
        case = Case(7, 3, dict(zip(range(4), q)), {0: list(range(7))}, cipher, crib,
                    str(ASSETS / "lm_en.bin"), str(ASSETS / "S_en.bin"))
        expected = {row["id"]: {key: text_hash(pt) for key, pt in brute(clamped(case, row)).items()}
                    for row in legal}
        assert (signature(q, moves) in expected[layout["id"]]) == (trial < 10)
        if trial >= 10:
            assert not any(expected.values())
        summary = folder / "refute/summary.json"
        if summary.exists():
            scan = read(summary)
        else:
            scan = yield from refute(case, layouts, folder / "refute", deadline=deadline)
        assert all(row["status"] != "CAPPED" for row in scan["rows"])
        assert len(scan["survivors"]) <= 4
        actual = {}
        texts = set()
        checks = {}
        for row in legal:
            name = row["id"]
            if name not in scan["survivors"]:
                assert not expected[name], (trial, name, "refuter lost legal keys")
                continue
            target = folder / name
            output = target / "keys.json"
            root_path = target / "root.json"
            if root_path.exists():
                assert read(target / "root-worker/child.json")["returncode"] == 0
                assert load_case(target / "packet.json") == clamped(case, row)
                state = read(root_path)["status"]
            else:
                prepared = yield from prepare(case, row, target, deadline)
                state = prepared["root_state"]
            assert state in {"ROOT_COMPLETE", "UNSAT"}
            count = 0
            if state == "UNSAT":
                assert not expected[name], (trial, name, "root export lost legal keys")
            else:
                if not output.exists():
                    argv = [PYTHON, "-B", HERE, "toy-child", target / "packet.json", root_path, output]
                    timing = yield Job(target / "enumerate", 65, lambda _: argv, deadline)
                else:
                    timing = read(target / "enumerate/child.json")
                assert timing["reaped"] and timing["returncode"] == 0 and not timing["watchdog"], (trial, name)
                for arm, data in read(output).items():
                    checks.setdefault(name, {})[arm] = dict(status=data["production"],
                                                            empty_emission=data["empty_emission"])
                    keys = {signature(q, moves): digest for q, moves, digest in data["keys"]}
                    assert keys == expected[name], (trial, name, arm, len(keys), len(expected[name]))
                    texts.update(data["texts"])
                    count = len(keys)
            if count:
                actual[name] = count
        assert set(actual) == {name for name, keys in expected.items() if keys}
        results.append(dict(trial=trial, planted_layout=layout["id"], retained=scan["survivors"],
                            legal_layout_and_key_counts=actual, distinct_union_texts=len(texts),
                            reset_conflict=trial >= 10, checks=checks))
    return results


def find_wrong(case, key):
    # Keep the known prefix valid and change exactly one legal move row.
    from ro25_refute import prefix_case

    prefix = prefix_case(case)
    rng = Random(150429)
    sites = list(range(case.n))
    for attempt in range(7800):
        letter = 1 + attempt % (case.a - 1)
        row = sites.copy()
        a, b, c, d = rng.sample(sites, 4)
        if attempt % 2:
            c = b
        row[a], row[b] = row[b], row[a]
        row[c], row[d] = row[d], row[c]
        if row == key["T"][letter] or not legal_row(row, letter, case.readers, case.n):
            continue
        moves = key["T"].copy()
        moves[letter] = row
        if (decrypt(prefix.ciphertext, key["q"], moves, case.readers, prefix.crib) == prefix.crib
                and decrypt(case.ciphertext, key["q"], moves, case.readers, case.crib) is None):
            return letter, moves, attempt
    raise AssertionError("No legal prefix-preserving wrong row found")


def supplied_child(packet, root, answer, output):
    case, domains, key = load_case(packet), read(root), read(answer)
    assert len(replay(case.packet(), key)) == 1027
    letter, wrong, attempt = find_wrong(case, key)
    partial = replace(case, names=dict(enumerate(key["q"])),
                      moves={i: row for i, row in enumerate(key["T"]) if i != letter})
    outcome = {}
    for arm in ENGINES:
        with Cadical300() as solver:
            solver.configure({"seed": SEED})
            model = build(solver, case, singleton_root(case, domains, key), arm)
            check_key(model, solver, key, arm)
        with Cadical300() as solver:
            solver.configure({"seed": SEED})
            model = build(solver, partial, toy_root(partial), arm)
            check_key(model, solver, key, arm)
            given = assumptions(model, dict(q=key["q"], T=wrong))
            assert FALSE not in given
            assert not solver.solve(assumptions=given)
        outcome[arm] = dict(planted="SAT", wrong_legal_row="UNSAT", exact_messages=9)
    write(output, dict(arms=outcome, changed_letter=letter, wrong_row=wrong[letter], attempt=attempt,
                       known_reads_preserved=410))


def supplied(deadline):
    # Use the Finnish stride case to test a genuinely non-floor vector.
    label = "fi0"
    layout = {row["id"]: row for row in menu()}
    case = frame(from_opened(label)[0])
    folder = WORK / "supplied-fi0"
    saved = folder / "check.json"
    if saved.exists():
        timing = read(folder / "supplied-worker/child.json")
        assert timing["reaped"] and timing["returncode"] == 0 and not timing["watchdog"]
        return dict(layout=LAYOUTS[label], **read(saved))
    prepared = yield from prepare(case, layout[LAYOUTS[label]], folder, deadline)
    assert prepared["root_state"] == "ROOT_COMPLETE"
    key, _ = opened_answer(label, case, layout)
    answer, output = folder / "supplied-key.json", folder / "check.json"
    write(answer, key)
    argv = [PYTHON, "-B", HERE, "supplied-child", prepared["packet"]["path"],
            prepared["root"]["path"], answer, output]
    timing = yield Job(folder / "supplied-worker", 120, lambda _: argv, deadline)
    assert not timing["watchdog"]
    return dict(layout=LAYOUTS[label], **read(output))


if __name__ == "__main__":
    setup()
    action, *args = sys.argv[1:]
    {"toy-child": toy_child, "supplied-child": supplied_child}[action](*map(Path, args))
