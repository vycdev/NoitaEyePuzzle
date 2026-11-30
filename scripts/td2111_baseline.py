"""Freeze one diagnosis-driven change and rerun the synthetic puzzle baseline."""

from collections import Counter
from itertools import permutations
from math import floor
from pathlib import Path
from random import Random
import shutil
from time import process_time
from unittest.mock import patch
from urllib.request import urlopen

import cx2108_oracle as oracle
import cx2108_run as two
import tm2073_sheets as generator
import td2111_run as run
from cm1959_model import Contradiction
from cx2108_model import crib_tree, prepare, replay, roles, verify_key
from dr2012_model import CELLS, LENGTHS, SPACE
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, verify, write
from nj1775_run import parse_body
from wf1995_portfolio import next_slice

SOLVER = run.BUILD / "cx2111-v1"
FREEZE = run.OUT / "CX2111_V1.json"
FRESH_SEED = "step2111/2026-11-30/cx2111-v1/fresh"
FRESH = {
    "Fresh-EN": (12, (16091, 61770), (0, 1)),
    "Fresh-FI": (16, (74574, 13394), (2, 3)),
}


def repair_name(diagnosis):
    if diagnosis["decision"] == "b":
        return "unchanged"
    if diagnosis["decision"] == "c":
        return "size portfolio"
    if diagnosis["decision"] in ("a", "profile"):
        rows = [row for name, row in diagnosis["rows"].items() if name.startswith("S-")]
        full_search = sum(row.get("full_search_cpu_s", 0) for row in rows)
        total = sum(row["cpu_s"] for row in rows)
        return "direct horizon" if full_search * 2 < total else "fixed-row identity"
    raise ValueError(diagnosis["decision"])


def replace_one(path, before, after):
    source = path.read_text()
    assert source.count(before) == 1
    path.write_text(source.replace(before, after))


def rebuild(repair):
    SOLVER.mkdir(exist_ok=False)
    for spec in read(run.FROZEN)["solver_files"]:
        name = ROOT / verify(spec)["path"]
        shutil.copyfile(name, SOLVER / name.name)
        verify(spec, SOLVER / name.name)
    if repair == "direct horizon":
        path = SOLVER / "cx2108_search.py"
        # Keep the cheap opening rejections. Spend the remaining time directly
        # on full bodies instead of three more continuation warm searches.
        replace_one(path, "WARM = ((0, 9), (12, 12), (32, 18))", "WARM = ()")
    if repair == "fixed-row identity":
        path = SOLVER / "cx2108_model.py"
        replace_one(path, """            if ordinary is not None:
                self.f.equal_bits(bits, base[d], ordinary)
            for m, guards, row in rows:
""", """            # The supplied extra row and an ordinary read agree at this slot.
            # Its unchanged value needs only the single non-space guard.
            fixed_identity = (ordinary is not None and self.fixed_extra is not None
                              and self.fixed_extra[d] == d)
            if ordinary is not None:
                self.f.equal_bits(bits, base[d], ordinary[:1] if fixed_identity else ordinary)
            for m, guards, row in rows:
                if fixed_identity and m == EXTRA_ROW:
                    continue
""")
    return [pin(SOLVER / Path(spec["path"]).name) for spec in read(run.FROZEN)["solver_files"]]


def frozen_model():
    # Dependencies are identical to the verified archive. Load the modified
    # module under a distinct name so the comparison also retains the original.
    from importlib.util import module_from_spec, spec_from_file_location

    spec = spec_from_file_location("td2111_frozen_model", SOLVER / "cx2108_model.py")
    model = module_from_spec(spec)
    spec.loader.exec_module(model)
    return model


def additional_toys():
    rng = Random(2111)
    for i in range(4):
        n, space = 7, 2
        sites = [2, 4, 0]
        extra = i % 2
        all_rows = list(permutations(range(n)))
        moves = [list(rng.choice(oracle.legal_rows(
            [row for row in all_rows if oracle.support(row) == size], sites, mover)))
                 for mover, size in ((space, 3), (extra, 2 + i % 2))]
        start = [1 - extra, space, 1 - extra]
        for pos in range(i):
            start[pos] = extra
        text = [start + [extra, space, 1 - extra, extra],
                start + [1 - extra, extra, space, 1 - extra]]
        key = dict(deck=rng.sample(range(n), n), sites=sites, movers=[space, extra], moves=moves)
        packet = dict(n=n, reader_count=space + 1, space_width=[2, 3], extra_width=[2, 3],
                      ciphertext=replay(key, text), prefixes=[start[:], start[:]])
        supplied = packet | dict(extra_site=sites[extra], extra_row=moves[1])
        yield packet, supplied


def correctness(model, repair, deadline):
    start = process_time()
    original_sat = oracle.sat
    extra_rows = []

    def repaired_sat(packet, symmetry=False):
        check = lambda: run.check(deadline)
        check()
        if repair != "size portfolio":
            return original_sat(packet, symmetry)
        lo, hi = packet["space_width"]
        parts = [original_sat(packet | {"space_width": [m, m]}, symmetry) for m in range(lo, hi + 1)]
        keys = set().union(*parts)
        assert len(keys) == sum(map(len, parts))
        return keys

    with patch.multiple(oracle, CribJoin=model.CribJoin, sat=repaired_sat):
        originals = oracle.check()
        for i, (packet, supplied) in enumerate(additional_toys()):
            out = []
            for test in (packet, supplied):
                brute = oracle.brute(test)
                got = oracle.sat(test)
                equivalent = oracle.sat(test, True)
                assert brute and got == brute and equivalent == {oracle.canonical(k, test) for k in brute}
                out.append(dict(legal=len(brute), canonical=len(equivalent)))
            extra_rows.append(dict(toy=i + 1, opening_firings=i, checks=out))
    assert len(originals) == 12 and len(extra_rows) == 4
    fixture = run.load(read(run.OUT / "STAGE0.json")["known"])
    run.known_key(fixture["packet"], fixture["key"], model.CribJoin, deadline)
    return dict(old_toys=originals, fresh_toys=extra_rows, comparisons=64, bodies=len(LENGTHS),
                known_cells=CELLS, known_doubles=0, controller_cpu_s=process_time()-start)


def audit_planted(model, cases, *, exact=False, actual=None):
    rows = {}
    for tag in run.ORDER:
        entries = cases[tag]
        key = run.load(entries["answer"])["key"]
        base = run.load(entries["baseline"])
        extra = key["movers"][1]
        modes = [base]
        if exact:
            m = entries["space_size"]
            modes.append(base | {"space_width": [m, m]})
        for packet in modes:
            tree = crib_tree(packet)
            assert extra in roles(packet["reader_count"], tree[3])
            domains, _, _, _, _, arcs = model.prepare(packet, tree, extra)
            assert all(site in domain for site, domain in zip(key["sites"], domains, strict=True))
            assert all(origin in row for move, matrix in zip(key["moves"], arcs, strict=True)
                       for origin, row in zip(move, matrix, strict=True))
            verify_key(packet, key, run.HORIZON)
        row = dict(role=extra, reader_sites=len(key["sites"]), move_wires=sum(map(len, key["moves"])),
                   true_size=entries["space_size"], preparations=len(modes))
        if actual:
            attempts = actual.get(tag, {}).get("progress", {}).get("attempts", [])
            selected = [{field: arm[field] for field in ("stage", "horizon", "status")}
                        for arm in attempts if arm["role"] == extra]
            assert all(arm["status"] != "KEYLESS" for arm in selected)
            row["actual_attempts"] = selected
        rows[tag] = row
    return rows


def public_book(book, limit, deadline):
    path = run.WORK / "sources" / f"pg{book}.txt"
    catalog = f"https://www.gutenberg.org/ebooks/{book}"
    directory = f"https://mirrors.xmission.com/gutenberg/{'/'.join(str(book)[:-1])}/{book}"
    suffixes = ("", "-8", "-0") if book < 20000 else ("-0", "", "-8")
    urls = tuple(f"{directory}/{book}{suffix}.txt" for suffix in suffixes) + (
        f"https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt",)
    if path.exists() and (cached := read(path.with_suffix(".json"))):
        verify(cached["file"], path)
        return cached
    errors = []
    for url in urls:
        run.check(deadline)
        free_disk()
        try:
            with urlopen(url, timeout=20) as connection:
                content = connection.read(2_000_001)
            assert 1_000 <= len(content) <= 2_000_000
            encoding = "latin-1" if url.endswith("-8.txt") else "utf-8-sig"
            _, body = parse_body(content.decode(encoding))
            assert len(body) >= 10_000
        except (OSError, ValueError, AssertionError) as error:
            errors.append(f"{url}: {error}")
            continue
        path.parent.mkdir(exist_ok=True)
        path.write_text(content.decode(encoding), encoding="utf-8")
        info = dict(file=pin(path), id=book, catalog=catalog, url=url, encoding=encoding,
                    lex_limit=limit, prior_url_errors=errors)
        write(path.with_suffix(".json"), info)
        return info
    raise OSError(f"No text for book {book}: {errors}")


def low_firing_draw(tag, book, root, band, deadline):
    mover_seed = generator.seed(root, tag, "mover-identity")
    fires = {}
    original = generator.draw_source

    def capture(*args, **kwargs):
        text, info = original(*args, **kwargs)
        fires.clear()
        # Each distinct tree cell is visited once, counting its literal token.
        nodes = {tuple(row[:depth]) for row in text for depth in range(1, 31)}
        fires.update(Counter(path[-1] for path in nodes))
        return text, info

    class MoverRandom(Random):
        def sample(self, candidates, k):
            allowed = [a for a in candidates if band[0] <= fires.get(a, 0) <= band[1]]
            if not allowed:
                allowed = [a for a in candidates if fires.get(a, 0) <= 3]
            return super().sample(allowed or candidates, k)

    def random(seed):
        return MoverRandom(seed) if seed == mover_seed else Random(seed)

    with patch.multiple(generator, draw_source=capture, Random=random), \
         patch.object(two, "check", lambda: run.check(deadline)):
        return two.draw(tag, book, root)


def fresh_cases(deadline):
    directory = run.WORK / "sheets"
    results = (read(run.OUT / "FRESH_SHEETS.json") or {}).get("cases", {})
    for tag, (limit, books, band) in FRESH.items():
        if tag in results:
            continue
        errors = []
        for book_id in books:
            try:
                book = public_book(book_id, limit, deadline)
                draw_limit = min(deadline, awake() + 240)
                case, key, packet = low_firing_draw(tag, book, FRESH_SEED, band, draw_limit)
                break
            except (OSError, RuntimeError) as error:
                errors.append(dict(book=book_id, error=str(error)))
        else:
            run.check(deadline)
            raise RuntimeError(f"{tag} could not draw from either public book: {errors}")
        tree = crib_tree(packet)
        extra = key["movers"][1]
        paths = {}
        folder = directory / tag
        folder.mkdir(exist_ok=True)
        for field, value in (("answer", dict(case=case, key=key)), ("development", packet),
                             ("baseline", two.baseline_packet(packet, key))):
            target = folder / f"{field}.json"
            write(target, value)
            paths[field] = pin(target)
        fires = sum(label == extra for label in tree[3].values())
        results[tag] = dict(paths, source=book, failed_sources=errors, space_size=case["sizes"][0],
                            extra_size=case["sizes"][1], unique_firings=fires,
                            per_body_firings=[prefix.count(extra) for prefix in packet["prefixes"]],
                            desired_unique_firings=band, within_0_to_3=0 <= fires <= 3)
        run.checkpoint("FRESH_SHEETS", status="DRAWN" if len(results) == len(FRESH) else "DRAWING",
                       seed=FRESH_SEED, cases=results)
    return results


def size_portfolio(tag, entries, budget):
    packet = run.load(entries["baseline"])
    directory = run.WORK / "stage2" / tag
    events, spent, witness = [], 0, None
    status = "CAPPED"
    while (job := next_slice(events, run.SIZES, first=60)) is not None:
        cap = min(job["cpu_ceiling"], floor(budget - spent - 1))
        if cap < 4:
            break
        size = job["m"]
        target = directory / f"slice-{len(events):03}"
        target.mkdir(parents=True, exist_ok=True)
        item = target / "input.json"
        write(item, packet | {"space_width": [size, size]})
        row = read(target / "reaped.json")
        if row is None:
            row = yield target, item, cap, "two", SOLVER
        spent += row["cpu_s"]
        status = row["status"]
        events.append(row | job)
        if status not in ("KEYLESS", "CAPPED"):
            witness = row["witness"]
            break
    if status == "KEYLESS" and {r["m"] for r in events if r["status"] == "KEYLESS"} != set(run.SIZES):
        status = "CAPPED"
    result = dict(status=status, cpu_s=round(spent, 6), cap=budget, slices=events, witness=witness,
                  spent_by_size={str(m): round(sum(r["cpu_s"] for r in events if r["m"] == m), 6)
                                 for m in run.SIZES})
    return two.report_row(tag, entries, result, "baseline")


def preregister_next(cases, frozen):
    run.checkpoint("CRIB_ONLY_PREREG", status="FROZEN_NOT_RUN", solver=pin(FREEZE),
                   settings=dict(crib=30, hidden=["reset deck", "second row", "second site", "space size",
                                                 "second size"], support_ranges=[[8, 16], [4, 12]],
                                 budget_cpu_s=2400, workers=2),
                   opened={tag: cases[tag]["development"] for tag in run.ORDER},
                   controls=dict(tree_shuffle={"donor": "FI1", "seed": FRESH_SEED + "/tree-control",
                                                 "algorithm": "cd2089_run.shuffle; retain published prefix forks and zero doubles"},
                                 wrong_crib={"donor": "EN1", "seed": FRESH_SEED + "/wrong-control",
                                             "algorithm": "Change the lexicographically first singleton crib cell to the lowest different ordinary letter that preserves the fork tree."}),
                   grading="One first legal full witness per call. Require at least three of six with 1,007 named cells and nine-body replay, and zero legal full control witnesses. Full CPU budget applies to both controls.",
                   scope="Crib-only development on the six opened practice sheets. No gate or Eye run.")


def stage2():
    from td2111_metrics import publish_profile

    diagnosis = publish_profile("STAGE1")
    repair = repair_name(diagnosis)
    budget = 2400 if repair == "unchanged" else 1200
    # The eight unmodified calls can need 9,600 wall seconds even at perfect
    # throughput. Use the remaining hard window, with an explicit closeout reserve.
    started = read(run.OUT / "STAGE2_START.json")
    deadline = started["stage_limit_awake"] if started else run.begin(
        "STAGE2", 14400 if budget == 2400 else 5700)
    opened_cases = read(run.OUT / "PREREG.json")["opened"]
    cases = {tag: opened_cases[tag] for tag in run.ORDER}
    if frozen := read(FREEZE):
        assert frozen["repair"] == repair and frozen["cap_cpu_s"] == budget
        for card in [*frozen["source_files"], *frozen["guard"], frozen["naming"], frozen["backend"]]:
            verify(card)
        model = frozen_model()
        first_audit = read(run.OUT / "PLANTED_AUDIT.json")["before_search"]
    else:
        if SOLVER.is_dir():
            shutil.rmtree(SOLVER)
        sources = rebuild(repair)
        model = frozen_model()
        checks = correctness(model, repair, deadline)
        first_audit = audit_planted(model, cases, exact=(repair == "size portfolio"))
        run.checkpoint("STAGE2_ORACLE", status="PASS", repair=repair, **checks)
        run.checkpoint("PLANTED_AUDIT", status="PASS", before_search=first_audit)
        run.check(deadline)
        frozen = run.checkpoint("CX2111_V1", status="FROZEN", solver="cx2111-v1", repair=repair,
                                base=pin(run.FROZEN), diagnosis=pin(run.OUT / "STAGE1_PROFILE.json"),
                                source_files=sources, worker=pin(ROOT / "scripts/td2111_worker.py"),
                                guard=[pin(run.BUILD / name) for name in ("js2005-v1", "mf1956_vm.dylib")],
                                naming=pin(run.BUILD / "names.json"), backend=read(run.FROZEN)["backend"],
                                builder=pin(ROOT / "scripts/td2111_baseline.py"),
                                controller=pin(ROOT / "scripts/td2111_run.py"),
                                oracle=pin(run.OUT / "STAGE2_ORACLE.json"), cap_cpu_s=budget,
                                size_schedule="Ascending exact 8–16; 60/120/240/... CPU s" if repair == "size portfolio"
                                else "Single 8–16 support interval",
                                selection="First legal full witness. Frozen cx2108-v1 naming.",
                                pass_rule="6/8 reads, including >=1/2 fresh; each >=1,007/1,027, nine-body replay.",
                                start_policy="Fresh-EN and Fresh-FI first, then opened sheets in interleaved language order.")
        write(run.OUT / "CX2111_V1_SHA256.json", pin(FREEZE))
    fresh = fresh_cases(deadline)
    inputs = fresh | cases
    jobs = {tag: (size_portfolio(tag, entry, budget) if repair == "size portfolio" else
                  run.two_search("stage2", tag, entry, budget, "baseline", SOLVER))
            for tag, entry in inputs.items()}
    rows = run.batch("STAGE2", jobs, deadline)
    write(run.WORK / "stage2-raw.json", rows)
    checked = audit_planted(model, cases, exact=(repair == "size portfolio"), actual=rows)
    run.checkpoint("PLANTED_AUDIT", status="PASS", before_search=first_audit, observed=checked)
    opened_reads = sum(rows.get(tag, {}).get("read", False) for tag in cases)
    fresh_reads = sum(rows.get(tag, {}).get("read", False) for tag in fresh)
    passed = opened_reads + fresh_reads >= 6 and fresh_reads >= 1
    incomplete = len(rows) < len(inputs) or any(row["status"] in ("AWAKE_LIMIT", "ERROR", "RESOURCE_LIMIT")
                                               for row in rows.values())
    result = {tag: {field: row[field] for field in ("status", "read", "correct", "cpu_s", "reencrypted_bodies")}
              for tag, row in rows.items()}
    run.checkpoint("STAGE2", status="PASS" if passed else "PARTIAL" if incomplete else "FAIL",
                   repair=repair, solver=frozen["solver"], cap_cpu_s=budget, rows=result,
                   opened_reads=opened_reads, fresh_reads=fresh_reads,
                   unopened=sorted(set(inputs)-rows.keys()),
                   maximum_total_with_incomplete=opened_reads+fresh_reads+len(inputs)-len(rows)+sum(
                       r["status"] in ("AWAKE_LIMIT", "ERROR", "RESOURCE_LIMIT") for r in rows.values()))
    if passed:
        preregister_next(cases, frozen)
    publish_profile("STAGE2")


if __name__ == "__main__":
    environment(run.WORK / "tmp")
    interruptible()
    try:
        stage2()
    except (OSError, RuntimeError, TimeoutError, AssertionError, Contradiction) as error:
        run.checkpoint("STAGE2_BLOCKER", status="STOPPED", error=repr(error))
        raise
