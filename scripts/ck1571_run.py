"""Execute the COMPACT83 practice ladder and preserve stage receipts."""
from dataclasses import replace
from pathlib import Path
import shutil
import sys

from ck1571_runtime import CAP, CEILING, CLOSEOUT, GIB, OUT, PYTHON, ROOT, WORK
from ck1571_runtime import child, remaining, setup, stamp

setup()

from cl1466_engine import load_case
from ds1484_packets import encrypt, replay
from dt1568_prepare import GEOMETRY, audit_root, make_context, matched_null, write_case
from nm1399_run import physical
from sc1409_replay_io import pin, read, text_hash, verify, write

SIZES = (29, 37, 43, 57, 83)
LANGS = ("en", "fi")
MODES = ("full", "7_8")
LANE = ROOT.with_name("NoitaEyePuzzle-lane3")
SOURCE = ROOT / "results/decktext83_1568_20261121"
WORKER = ROOT / "scripts/ck1571_worker.py"
C1 = ROOT / "results/coregate360_1551_20261121/PINS.json"
EPLUS = ROOT / "results/tiecore360_1549_20261121/PINS.json"


def paths(label):
    return WORK / "inputs" / f"{label}.json", WORK / "inputs" / f"{label}.root.json"


def answer(label):
    return WORK / "answers" / f"{label}.json"


def worker(label, cap, action, *args):
    dest = WORK / "outputs" / f"{label}.json"
    timing = child(label, cap, [PYTHON, "-B", WORKER, action, *args, dest])
    if timing["returncode"] or timing["watchdog"] or not dest.is_file():
        log = (ROOT / timing["log"]["path"]).read_text()[-3000:]
        raise RuntimeError(f"{label}: {timing}\n{log}")
    return dict(read(dest), timing=timing)


def copied(spec, source):
    rel = Path(spec["path"])
    destination = WORK / rel.parent.name / rel.name
    shutil.copyfile(source, destination)
    return verify(dict(spec, path=str(destination.relative_to(ROOT))))


def stage0():
    stamp("STAGE0_START", status="RUNNING")
    original = read(SOURCE / "STAGE0.json")
    assert original["status"] == "PASS"
    assert read(C1)["seed"] == 1409
    pins = [verify(spec) for spec in read(EPLUS)["dependencies"]]
    assets = {}
    for spec in read(C1)["assets"]:
        name = Path(spec["path"]).name
        other = next(row["local"] for row in read(EPLUS)["assets"]
                     if Path(row["local"]["path"]).name == name)
        assert all(spec[f] == other[f] for f in ("bytes", "sha256"))
        assets[name] = copied(spec, LANE / spec["path"])
    plants = {}
    for label, row in original["plants"].items():
        answer_pin = copied(row["answer"], LANE / row["answer"]["path"])
        key = read(answer(label))
        modes = {}
        for mode, entry in row["modes"].items():
            files = {k: copied(v, LANE / v["path"]) for k, v in entry["files"].items()}
            packet, root_path = paths(f"{label}-{mode}")
            case = load_case(packet)
            assert case.readers == row["readers"] == [case.n * x // case.a for x in range(case.a)]
            assert len(replay(case.packet(), key)) == 1027
            physical(case.packet(), key, key["plaintext"], case.names, case.moves)
            modes[mode] = dict(files=files, root_check=audit_root(read(root_path), case, key),
                               exact_messages=len(case.ciphertext))
        plants[label] = dict(answer=answer_pin, modes=modes)
    rows = {}
    for n in (29, 83):
        row = worker(f"stock-{n}-en-count", 180, "count", "stock", *paths(f"{n}-en-full"))
        expected = read(SOURCE / "STAGE1.json")["formula_rows"][str(n)]["full"]["cells"]["en"]
        assert all(row[k] == expected[k] for k in ("cnf", "families", "topology")), n
        rows[n] = row
    stamp("STAGE0", status="PASS", pins=dict(eplus=pin(EPLUS), c1=pin(C1), dependencies=pins),
          assets=assets, plants=plants, frozen_counts=rows)


TRANSPORT = ("prefix_transport", "suffix_transport")
PRICE_FILE = ROOT / "results/eplus38_1490_20261120/SIZE.json"


def grade(case, records, truth, label):
    from lr1434_score import Model, select
    from rv1454_grade import GUARDS

    grades = []
    for cert in records:
        key = cert["witness"]
        text = key["plaintext"]
        assert len(replay(case.packet(), key)) == 1027
        physical(case.packet(), key, text, case.names, case.moves)
        assert cert["text_sha256"] == text_hash(text)
        correct = sum(a == b for row, target in zip(text, truth["plaintext"], strict=True)
                      for a, b in zip(row, target, strict=True))
        hidden = [(text[j][i], truth["plaintext"][j][i]) for j, crib in enumerate(case.crib)
                  for i, given in enumerate(crib) if given is None]
        relabel = dict(zip(truth["q"], key["q"], strict=True))
        seen = {card for row in case.ciphertext for card in row}
        grades.append(dict(correct=correct, exact_text=correct == 1027,
                           exact_move_rows=sum(a == b for a, b in zip(key["T"], truth["T"], strict=True)),
                           move_rows=case.a,
                           exact_move_entries=sum(a == b for row, target in zip(key["T"], truth["T"], strict=True)
                                                  for a, b in zip(row, target, strict=True)),
                           move_entries=case.a * case.n,
                           exact_reset_slots=sum(a == b for a, b in zip(key["q"], truth["q"], strict=True)),
                           exact_reset_slots_after_global_relabelling=case.n, reset_slots=case.n,
                           unchanged_observed_glyph_names=sum(relabel[glyph] == glyph for glyph in seen),
                           observed_glyph_names=len(seen), supplied_readers=case.a,
                           hidden_correct=sum(a == b for a, b in hidden), hidden_total=len(hidden),
                           replay_messages=len(text), text_sha256=cert["text_sha256"]))
    if grades and grades[0]["hidden_total"]:
        case.lm, case.source_model = (str(WORK / "assets" / Path(p).name)
                                      for p in (case.lm, case.source_model))
        cuts = read(GUARDS)["cutoffs"]["worst_message"]
        picks, scores = select(Model(case), records, cuts)
        for row, score in zip(grades, scores, strict=True):
            row.update(old4=score["old4"], S=score["S"])
    else:
        picks = None
    if records:
        keep = {0}
        if picks and picks["C1"] is not None:
            keep.add(picks["C1"])
        for i in sorted(keep):
            write(OUT / f"CERT_{label}_{i + 1}.json", records[i])
    return dict(certificates=len(grades), first=grades[0] if grades else None, c1_indices=picks,
                c1_grade=grades[picks["C1"]] if picks and picks["C1"] is not None else None,
                exact_plant_certificates=sum(row["exact_text"] for row in grades),
                readable_4gram_certificates=sum(row.get("old4", -100.0) >= -2.46 for row in grades))


def search(label, variant, packet, root_path, answer_path, *, null=False, expected=None):
    if remaining() < CAP + CLOSEOUT:
        return stamp(f"RUN_{label}", status="NOT_RUN_HARD_LIMIT", needed_awake_seconds=CAP + CLOSEOUT)
    dest = WORK / "outputs" / f"{label}.solver.json"
    print(f"SEARCH {label} ({CAP} awake s)", flush=True)
    timing = child(label, CAP, lambda t: [PYTHON, "-B", WORKER, "solve", variant, packet, root_path,
                                         dest, t + CAP - .8, t, 400 if null else 1])
    seal = pin(dest.relative_to(ROOT)) if dest.exists() else None
    raw = read(dest) if seal else {}
    if raw and expected is not None:
        assert raw["initial_cnf"] == expected
    eligible = [item for item in raw.get("certificates", [])
                if item["seconds"] + raw["solver_startup_seconds"] <= CAP
                and item["peak_rss_bytes"] < CEILING]
    case = load_case(packet)
    rated = grade(case, eligible, read(answer_path), label)
    status = raw.get("status")
    if timing["watchdog"] == "memory":
        outcome = "RSS-WATCHDOG"
    elif eligible:
        outcome = ("NULL-MATCH" if rated["exact_plant_certificates"] else "NULL-OTHER") if null else (
            "READ" if rated["first"]["exact_text"] else "OTHER-TEXT")
    elif status in ("UNSAT", "UNSAT_ROOT"):
        outcome = status
    elif timing["watchdog"] == "time" or (status == "CAPPED" and timing["returncode"] == 0):
        outcome = "WALL"
    else:
        outcome = "ERROR"
    return stamp(f"RUN_{label}", status=outcome, solver_status=status, timing=timing, solver_hash=seal,
                 first_certificate_awake_seconds=(eligible[0]["seconds"] + raw["solver_startup_seconds"]
                                                  if eligible else None),
                 first_certificate_cpu_seconds=raw.get("first_certificate_cpu_seconds") if eligible else None,
                 initial_cnf=raw.get("initial_cnf"), initial_families=raw.get("initial_families"),
                 final_cnf=raw.get("current_cnf"), final_families=raw.get("families"),
                 final_topology=raw.get("topology"), sat=raw.get("sat"),
                 replay_rejections=raw.get("replay_rejections"), **rated)


def check_freeze():
    expected = read(OUT / "FREEZE.json")
    for spec in expected["code"]:
        verify(spec)
    verify(expected["plan"])


def freeze():
    code = [pin(path) for path in sorted(Path("scripts").glob("ck1571_*.py"))]
    plan = OUT / "PLAN.md"
    with plan.open("a") as stream:
        stream.write("\n## Freeze\n\n")
        for spec in code:
            stream.write(f"- `{spec['path']}` SHA-256 `{spec['sha256']}`\n")
    stamp("FREEZE", status="FROZEN", code=code, plan=pin(plan.relative_to(ROOT)),
          search_awake_seconds=CAP, ceiling_bytes=CEILING, disk_floor_bytes=6 * GIB)


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    check_freeze()
    stamp("STAGE1_START", status="RUNNING")
    toys = worker("toy", 180, "toy")
    pilot = {}
    for variant in ("compact", "stock"):
        pilot[variant] = search(f"29-en-full-{variant}", variant, *paths("29-en-full"), answer("29-en"))
        if variant == "compact":
            assert pilot[variant]["status"] == "READ", "New 29-card formula did not return a certificate"
    keyed = {}
    original = read(SOURCE / "STAGE0.json")["plants"]
    for n in SIZES:
        for lang in LANGS:
            label = f"{n}-{lang}"
            packet, root_path = paths(f"{label}-full")
            case, truth = load_case(packet), read(answer(label))
            control = original[label]["one_row"]
            x = control["letter"]
            donor, _ = make_context(case.readers)["keygen"](control["donor_seed"], n)
            altered = truth["T"].copy()
            altered[x] = donor["T"][x]
            cipher = encrypt(truth["plaintext"], truth["q"], altered, case.readers)
            assert [sum(a != b for a, b in zip(row, other, strict=True))
                    for row, other in zip(cipher, case.ciphertext, strict=True)] == control["changed_per_message"]
            mutation = WORK / "answers" / f"{label}.wrong.json"
            write(mutation, dict(letter=x, row=altered[x]))
            keyed[label] = {}
            for variant in ("compact", "stock"):
                row = worker(f"{label}-keyed-{variant}", 240, "keyed", variant, packet, root_path,
                             answer(label), mutation)
                assert row["plant"] == "SAT" and row["wrong_row"] == "UNSAT"
                keyed[label][variant] = row
            print("KEYED", label, flush=True)
    stamp("STAGE1", status="PASS", toys=toys, keyed=keyed,
          pilot_runs={key: row["status"] for key, row in pilot.items()})


def transport(families):
    return sum(families.get(name, {}).get("clauses", 0) for name in TRANSPORT)


def stage2():
    check_freeze()
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    stamp("STAGE2_START", status="RUNNING")
    scan = ("compact83", "ck1571", "deferred rotation arc", "lazy bit planes")
    for p in (ROOT / "notes/IDEAS.md", ROOT / "data/research-map.json"):
        existing = p.read_text().lower()
        assert not any(item in existing for item in scan), f"Exact test may already exist in {p}"
    old = read(SOURCE / "STAGE1.json")["formula_rows"]
    price = read(PRICE_FILE)["historical_peak_bytes_per_clause"]
    measured = {}
    for variant in ("stock", "compact"):
        row = read(OUT / f"RUN_29-en-full-{variant}.json")
        if row["initial_cnf"]:
            measured[variant] = row["timing"]["peak_rss_bytes"] / row["initial_cnf"]["clauses"]
    sizes = {}
    for n in SIZES:
        sizes[n] = {}
        for mode in MODES:
            by_lang = {}
            for lang in LANGS:
                label = f"{n}-{lang}-{mode}"
                stock = old[str(n)][mode]["cells"][lang]
                fresh = worker(f"{label}-compact-count", 180, "count", "compact", *paths(label))
                without_transport = lambda families: {k: v for k, v in families.items() if k not in TRANSPORT}
                assert without_transport(stock["families"]) == without_transport(fresh["families"]), label
                before, after = transport(stock["families"]), transport(fresh["families"])
                by_lang[lang] = dict(stock_cnf=stock["cnf"], stock_families=stock["families"],
                                     compact=fresh, stock_transport=before, compact_transport=after,
                                     cut_factor=before / after if after else None,
                                     stock_eplus_peak_bytes=round(price * stock["cnf"]["clauses"]),
                                     compact_eplus_peak_bytes=round(price * fresh["cnf"]["clauses"]),
                                     compact_pilot_price_peak_bytes=round(
                                         measured["compact"] * fresh["cnf"]["clauses"]))
            estimate = max(row["compact_eplus_peak_bytes"] for row in by_lang.values())
            sizes[n][mode] = dict(cells=by_lang, estimated_peak_bytes=estimate, fits=estimate < CEILING)
        print("SIZE", n, flush=True)
    cut = min(cell["cut_factor"] for mode in sizes[83].values() for cell in mode["cells"].values())
    stamp("STAGE2", status="PASS" if cut >= 2 else "COMPACT-NONE", rows=sizes,
          minimum_83_transport_cut=cut, historical_bytes_per_clause=price,
          pilot_peak_bytes_per_clause=measured, duplicate_sources=["notes/IDEAS.md", "data/research-map.json"])


def null_at(n, language, sizes):
    label = f"{n}-{language}-null"
    plant_label = f"{n}-{language}"
    packet, root_path = paths(plant_label + "-7_8")
    plant = read(SOURCE / "STAGE0.json")["plants"][plant_label]
    case = load_case(packet)
    geometry = read(GEOMETRY)
    protected = {tuple(cell) for pair in geometry["S3"]["fixed_background"] for cell in pair}
    seed = plant["seeds"]["shuffle"]
    masked = [[-1 if letter is None else letter for letter in row] for row in case.crib]
    ciphertext, changes = matched_null(case.ciphertext, masked, protected, seed)
    assert ciphertext != case.ciphertext
    target, _ = paths(label)
    write_case(replace(case, ciphertext=ciphertext), target)
    counts = worker(f"{label}-count", 180, "count", "compact", target, root_path)
    estimate = round(counts["cnf"]["clauses"] * sizes["historical_bytes_per_clause"])
    stamp("NULL_INPUT", status="READY" if estimate < CEILING else "MEMORY_ESTIMATE", label=label,
          packet=pin(target.relative_to(ROOT)), root=pin(root_path.relative_to(ROOT)), counts=counts,
          estimate_bytes=estimate, seed=seed, shuffle_by_message=changes, protected_cells=len(protected))
    if estimate >= CEILING:
        return stamp(f"RUN_{label}", status="MEMORY_ESTIMATE")
    return search(label, "compact", target, root_path, answer(plant_label), null=True, expected=counts["cnf"])


def stage3():
    check_freeze()
    sizes = read(OUT / "STAGE2.json")
    assert sizes["status"] == "PASS"
    stamp("STAGE3_START", status="RUNNING")
    largest = 29
    language = "en"
    results, stop = {}, "COMPLETE"
    for n in (43, 57, 83):
        preflight = sizes["rows"][str(n)]["full"]
        if not preflight["fits"]:
            stop = f"MEMORY_ESTIMATE_{n}"
            break
        pair = {}
        results[n] = pair
        for lang in LANGS:
            label = f"{n}-{lang}-full"
            row = search(label, "compact", *paths(label), answer(f"{n}-{lang}"),
                         expected=preflight["cells"][lang]["compact"]["cnf"])
            pair[lang] = row["status"]
            if row["status"] == "READ" and n > largest:
                largest, language = n, lang
            if row["status"] in {"NOT_RUN_HARD_LIMIT", "RSS-WATCHDOG", "ERROR"}:
                stop = f"{row['status']}_{n}_{lang}"
                break
        if stop != "COMPLETE":
            break
        if set(pair.values()) == {"WALL"}:
            stop = f"BOTH_CAP_{n}"
            break
    null = null_at(largest, language, sizes)
    stamp("STAGE3", status=stop, full_text=results, largest_deck_read=largest,
          first_language_at_largest=language, null_status=null["status"])


def stage4():
    check_freeze()
    stage = read(OUT / "STAGE3.json")
    sizes = read(OUT / "STAGE2.json")
    n = stage["largest_deck_read"]
    stamp("STAGE4_START", status="RUNNING", cards=n)
    result = {}
    for lang in LANGS:
        label = f"{n}-{lang}-7_8"
        preflight = sizes["rows"][str(n)]["7_8"]["cells"][lang]
        row = search(label, "compact", *paths(label), answer(f"{n}-{lang}"),
                     expected=preflight["compact"]["cnf"])
        result[lang] = row["status"]
    stamp("STAGE4", status="COMPLETE" if "NOT_RUN_HARD_LIMIT" not in result.values() else "TIME_LIMIT",
          cards=n, partial=result)


if __name__ == "__main__":
    actions = sys.argv[1:]
    for action in actions:
        try:
            globals()[action]()
        except Exception as exc:
            stamp(action.upper() + "_ERROR", status=type(exc).__name__, detail=str(exc))
            raise
