"""Check the 800-letter crop and run opened practice cases on the frozen selector."""

from collections import Counter
from pathlib import Path
from random import Random
from shutil import disk_usage
import sys
from unittest.mock import patch

from br1619_prefix import independent_positions
from cf1583_worker import prefix_packet
from fm1577_common import GIB, LENGTHS, ROOT, awake, decrypt, draw_row, encrypt, read, replay, utc, write
import lf1672_panel as panel
import lf1672_run as previous
from ore1638_checks import legal_witness
import s770_1650_panel as shape
from se1669_run import SITES, cuts, full_shuffle
import se1669_run as pilot
import sr1652_panel as stack
import sr1652_runtime as runtime

WORK = ROOT / "generated/rung800_1676"
OUT = ROOT / "results/rung800_1676_20261123"
HISTORY = previous.OUT
PARENT = HISTORY / "FREEZE.json"
PARENT_REVISION = "9162022f7"
CUTS = cuts(800)
PLANTS, ROLES = panel.PLANTS, previous.ROLES
checked, pin = runtime.checked, runtime.pin


def crop(packet):
    cropped = prefix_packet(packet)
    assert (packet["n"], packet["a"], packet["sites"]) == (29, 27, SITES)
    assert tuple(map(len, packet["ciphertext"])) == LENGTHS
    assert tuple(map(len, cropped["crib"])) == CUTS
    return cropped


def pack(text):
    return pilot.pack(text) | dict(crib=[body[:cut] + [None] * (len(body) - cut)
                                         for body, cut in zip(text, CUTS, strict=True)])


def worker(label, script, cap, arguments):
    mode, expected = {"sr1652_prefix": ("prefix", 900), "sr1652_pool": ("pool", 300)}[script]
    assert cap == expected
    return runtime.child(label, lambda stop, budget: [
        sys.executable, "-B", "scripts/rg1676_worker.py", mode, *arguments(stop, budget)
    ], cap, uses_deadline=True, allowed_cap=True)


def configure():
    with patch.multiple(previous, WORK=WORK, OUT=OUT):
        previous.configure()
    stack.crop, stack.worker = crop, worker


def precheck(deadline):
    free = disk_usage(WORK).free
    assert free >= 6*GIB, f"Free bytes {free} below 6 GiB"
    from lg1603_runtime import verify_commit

    freeze_pin = verify_commit(PARENT, PARENT_REVISION)
    frozen = read(checked(freeze_pin))
    assert frozen["law"]["supplied_cuts"] == list(cuts(840))
    assert round(frozen["threshold"], 6) == 1.574744
    panel.assert_software(frozen)
    for name in ("calibration", "shuffle_queries", "precheck", "start", "parent_freeze"):
        checked(frozen[name])
    for spec in frozen["reservations"]:
        checked(spec)

    prefix = read(checked(frozen["precheck"]))["protocol"]
    protocol = read(checked(prefix))
    assert shape.prefix_freeze() == protocol["prefix"]
    assert frozen["versions"] == protocol["prefix"]["versions"]
    checked(frozen["versions"]["native"])
    assert frozen["models"] == protocol["models"]
    assert runtime.RULE == frozen["stock"] | {"min_lift": 3.5}
    assert (frozen["budgets"]["prefix"], frozen["budgets"]["pool"]) == (900, 300)
    native = []
    for spec in frozen["native"]:
        src = checked(spec)
        dst = WORK / "tmp" / src.name
        dst.write_bytes(src.read_bytes())
        native.append(pin(checked(spec, dst)))

    rng = Random(1652007)
    text = [[rng.randrange(27) for _ in range(size)] for size in LENGTHS]
    truth = dict(q=rng.sample(range(29), 29), T=[draw_row(rng, 29, "W4") for _ in SITES],
                 plaintext=text)
    packet = pack(text) | dict(ciphertext=encrypt(text, truth["q"], truth["T"], SITES))
    assert decrypt(packet["ciphertext"], truth["q"], truth["T"], SITES) == text
    assert legal_witness(packet, truth) == replay(packet, truth, "W4") == 9
    request = crop(packet)
    evidence = independent_positions(request, truth | dict(plaintext=request["crib"]))
    assert evidence == dict(messages=9, letters=800, readable_boundaries=0)
    withheld = [[lo+1, hi] for lo, hi in zip(CUTS, cuts(840), strict=True)]
    assert sum(hi-lo+1 for lo, hi in withheld) == 40
    assert awake() < deadline
    write(OUT / "PRECHECK.json", dict(status="PASS", utc=utc(), free_disk_bytes=free,
          parent=freeze_pin, code_pins=len(frozen["code"]), models=frozen["models"],
          native=native, versions=frozen["versions"], known_key=evidence,
          full_bodies=9, full_letters=sum(LENGTHS), cuts=CUTS, cuts_840=cuts(840),
          hidden_letters=227, newly_withheld_body_order_one_based_inclusive=withheld))


def repack_opened():
    grade = read(checked(previous.committed(HISTORY / "GRADE.json")))
    seal = read(checked(previous.committed(HISTORY / "INPUT_SEAL.json")))
    frozen = read(checked(read(OUT / "PRECHECK.json")["parent"]))
    assert grade["passed"] and seal["freeze"] == pin(PARENT)
    packets, inputs = {}, {}
    for label in PLANTS:
        spec = seal["packets"][label]
        assert grade["plants"][label]["state"] == "qualified"
        packet, truth = (read(checked(spec[key])) for key in ("packet", "answer"))
        assert legal_witness(packet, truth) == replay(packet, truth, "W4") == 9
        packet = packet | dict(crib=pack(truth["plaintext"])["crib"])
        assert legal_witness(packet, truth) == 9
        seed = frozen["shuffle_seeds"][label]
        shuf, recipe = full_shuffle(packet, seed, CUTS)
        assert crop(shuf) == crop(packet)
        assert all(a != b and Counter(a[cut:]) == Counter(b[cut:]) for a, b, cut in
                   zip(shuf["ciphertext"], packet["ciphertext"], CUTS, strict=True))
        for name, target in ((label, packet), (label+"-shuffle", shuf)):
            path = WORK / "packets" / f"dev-{name}.json"
            write(path, target)
            packets[name] = (target, truth)
            inputs[name] = dict(packet=pin(path), antecedent=spec["packet"],
                                opened_answer=spec["answer"], language=spec["language"])
        inputs[label+"-shuffle"]["shuffle_recipe"] = recipe
    write(OUT / "DEV_INPUTS.json", dict(utc=utc(), source_seal=pin(HISTORY / "INPUT_SEAL.json"),
          opened_grade=pin(HISTORY / "GRADE.json"), inputs=inputs))
    return frozen, packets


def result_record(name, raw, prefix):
    path = WORK / "tmp" / f"{name}-pool-output.json"
    return dict(status=panel.outcome_status(raw, prefix), prefix=prefix,
                raw=pin(path) if raw and path.exists() else None,
                metrics=previous.metrics(raw) if raw else None,
                pool=stack.summary(raw) if raw else None)


def evaluate(row, packet, truth, raw, refs, frozen):
    selection, reason = panel.decide(raw, refs, frozen)
    leader = (previous.leader(raw) or {}).get("certificate") if raw else None
    row.update(accepted=bool(selection), reason=reason, references=refs,
               leader_grade=shape.grade(packet, truth, leader) if leader else None)
    if selection:
        assert selection == leader


def develop(deadline):
    frozen, packets = repack_opened()
    rows, nulls, setups, pools = {}, {}, {}, {}
    order = (*PLANTS, *(f"{name}-shuffle" for name in PLANTS))

    def save():
        write(OUT / "DEVELOPMENT.json", dict(utc=utc(), order=order,
              threshold=frozen["threshold"], queries=rows, nulls=nulls,
              unrun_queries=[name for name in order if name not in rows]))

    try:
        for name in order:
            if awake() >= deadline:
                break
            packet, truth = packets[name]
            worker_name = "dev-" + name
            with runtime.stage(f"Stage 1 {name}"):
                prefix, key = stack.prefix(worker_name, packet)
                raw = None
                with patch.multiple(pilot, CUTS=CUTS):
                    diagnostic = pilot.row_diagnostic(dict(prefix=prefix), truth)
                if key is not None and awake() < deadline:
                    with patch.object(shape, "CUTS", CUTS):
                        fixed, weak, means = stack.constraints(packet, key, name[:2])
                    setups[name] = (key, fixed, weak)
                    raw = stack.pool(worker_name+"-query", packet, key, fixed, weak, name[:2])
                pools[name] = raw
                row = rows[name] = result_record(worker_name+"-query", raw, prefix)
                row["prefix_rows_vs_paired_plant"] = diagnostic
                if raw is not None:
                    row.update(weak_body=weak+1, suffix_scores=means)
                evaluate(row, packet, truth, raw, [], frozen)
                row["provisionally_accepted"] = row["accepted"]
                save()
        for name in PLANTS:
            if not rows.get(name, {}).get("provisionally_accepted"):
                continue
            packet, truth = packets[name]
            key, fixed, weak = setups[name]
            for role, seed in zip(ROLES, frozen["null_seeds"][name], strict=True):
                if awake() >= deadline:
                    break
                label = f"{name}-{role}"
                worker_name = "dev-" + label
                with runtime.stage(f"Stage 1 {label}"):
                    with patch.multiple(shape, CUTS=CUTS, check_crop=crop):
                        target, recipe = shape.shuffle_body(packet, weak, seed)
                    path = WORK / "packets" / f"{worker_name}.json"
                    write(path, target)
                    raw = pools[label] = stack.pool(worker_name, target, key, fixed, weak, name[:2])
                    nulls[label] = result_record(worker_name, raw, rows[name]["prefix"])
                    nulls[label].update(packet=pin(path), recipe=recipe)
                    evaluate(nulls[label], target, truth, raw, [], frozen)
                    save()
    except TimeoutError:
        runtime.checkpoint("Stage 1 worker budget", "TIME_LIMIT")
    finally:
        for name, row in rows.items():
            if name in PLANTS:
                evaluate(row, *packets[name], pools[name], panel.null_references(name, pools), frozen)
        for name, row in nulls.items():
            parent, role = name.rsplit("-", 1)
            evaluate(row, read(checked(row["packet"])), packets[parent][1], pools[name],
                     panel.null_references(parent, pools, exclude=role), frozen)
        save()


if __name__ == "__main__":
    configure()
    if sys.argv[1] == "develop":
        with previous.stages("Stage 1 opened development", 4500) as finish:
            develop(finish)
    else:
        assert sys.argv[1] == "precheck"
        with previous.stages("Stage 0 checks", 900 - (awake() - runtime.START["start_awake"])) as finish:
            precheck(finish)
