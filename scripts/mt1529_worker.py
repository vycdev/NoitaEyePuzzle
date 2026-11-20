"""Run individual timed synthetic Noita checks and assumption probes."""
import ctypes
from pathlib import Path
from random import Random
import sys

from mt1529_common import FRACTIONS, HITS, MISSES, NULL, OUT, SEEDS, WORK, awake, read, remaining, write

action, dest, invoked, deadline, *arguments = sys.argv[1:]
dest, invoked, deadline = Path(dest), float(invoked), float(deadline)
started = awake()
if action == "trace":
    sys.path.insert(0, str(WORK / "native"))

import kn25_1493_checks as checks
import kn25_1493_eager as eager
import kn25_1493_lazy as lazy
from ds1484_packets import replay
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import FixedValues


def load(label):
    spec = read(WORK / "roots.json")[label]
    case, root = checks.load(spec)
    return case, root, read(spec["answer"]["path"])


def move_literals(encoding, key):
    for letter, (row, move) in enumerate(zip(key["T"], encoding.moves, strict=True)):
        for new, choices in enumerate(move.inverse):
            wanted = (row[new] + 1) % encoding.case.n
            for old, lit in choices.items():
                if abs(lit) > 1:
                    yield letter, lit, old == wanted


def hidden(encoding, key):
    for crib, path, text in zip(encoding.case.crib, encoding.paths, key["plaintext"], strict=True):
        for position, value in enumerate(crib):
            if value is None:
                yield encoding.letters[path[position + 1]], text[position]


def initial_pins(encoding, key, label, fraction, seed, mode):
    rng = Random(seed)
    if mode == "move":
        absent = set(read(OUT / "ROOT_FEATURES.json")[label]["absent"])
        choices = list(dict.fromkeys(lit for x, lit, ok in move_literals(encoding, key) if ok and x in absent))
        if len(choices) < fraction:
            raise ValueError("Insufficient distinct absent-letter move arcs")
        return rng.sample(choices, fraction), fraction
    choices = list(hidden(encoding, key))
    indices = list(range(len(choices)))
    rng.shuffle(indices)
    count = round(len(indices) * fraction / 100) if mode == "percent" else fraction
    sampled = [choices[index] for index in indices[:count]]
    return list(dict.fromkeys(row.get(letter, FALSE) for row, letter in sampled)), count


def trace_install(solver, encoding, key):
    fixed = FixedValues(solver)
    records = {}
    for options, value in hidden(encoding, key):
        for letter, variable in options.items():
            if abs(variable) > 1:
                signed = variable if letter == value else -variable
                assert records.setdefault(abs(variable), (signed, 1)) == (signed, 1)
    for _, variable, correct in move_literals(encoding, key):
        signed = variable if correct else -variable
        assert records.setdefault(abs(variable), (signed, 2)) == (signed, 2)
    install = fixed.library.mt1529_install
    install.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.POINTER(ctypes.c_int),
                        ctypes.POINTER(ctypes.c_int), ctypes.c_int]
    install.restype = None
    vals, classes = zip(*records.values())
    install(fixed.pointer, encoding.formula.variables, (ctypes.c_int * len(vals))(*vals),
            (ctypes.c_int * len(vals))(*classes), len(vals))
    return fixed.library


def trace_records(lib):
    get = lib.mt1529_value
    get.argtypes = [ctypes.c_int, ctypes.c_int]
    get.restype = ctypes.c_int64
    fields = ("conflicts", "hidden_assigned", "hidden_wrong", "move_assigned", "move_wrong")
    first = get(-1, 0)
    return dict(first=None if first < 0 else dict(conflicts=first,
                  variable=get(-1, 1), kind={1: "hidden", 2: "move"}[get(-1, 2)],
                  decision=bool(get(-1, 3))),
                checkpoints=[dict(zip(fields, (get(i, j) for j in range(len(fields))), strict=True))
                             for i in range(get(-2, 0))])


def reserve_remedy_time(label, fraction, seed, mode):
    if mode != "percent" or seed != SEEDS[1] or label not in HITS or remaining() >= 80 * 60:
        return False
    receipt = read(OUT / "LADDER_ROWS.json")
    cap = read(OUT / "LADDER_PILOT.json")["cap"]

    def get(case, value, sample):
        return receipt.get(f"{case}-percent-{value}-{sample}-{cap}", {})

    # The user allowed dropping second hit seeds when short of time. Keep
    # going until this hit has an actual two-seed distance. Reserve time only
    # once the low-fraction shuffle has stayed quiet and both miss traces
    # show the same early class, so a remedy is plausibly in scope.
    repeat_witnessed = any(all(get(label, value, sample).get("first") for sample in SEEDS)
                           for value in FRACTIONS if value < fraction)
    if not repeat_witnessed:
        return False
    for value in FRACTIONS[:-1]:
        for sample in SEEDS:
            row = get(NULL, value, sample)
            if not row.get("reaped") or row.get("first") or row.get("watchdog") == "memory":
                return False
    first_classes = [(get(miss, 0, SEEDS[0]).get("trace") or {}).get("first") for miss in MISSES]
    return bool(all(first_classes) and first_classes[0]["kind"] == first_classes[1]["kind"])


def probe(label, fraction, seed, mode, trace=False):
    fraction, seed = int(fraction), int(seed)
    if reserve_remedy_time(label, fraction, seed, mode):
        write(dest, dict(status="DROPPED_SECOND_HIT_SEED_FOR_TIME", certificates=[]))
        return
    case, root, key = load(label)
    prior_build, prior_write, base = eager.build, eager.write, eager.Cadical300
    pins, trace_lib, nominal = [], None, 0

    class Pinned(base):
        def solve_limited(self, assumptions=(), **kwargs):
            return super().solve_limited(assumptions=[*assumptions, *pins], **kwargs)

    def build(solver, *args):
        nonlocal trace_lib, nominal
        encoding = prior_build(solver, *args)
        if encoding.names is not None:
            chosen, nominal = initial_pins(encoding, key, label, fraction, seed, mode)
            # Formula reserves literal one as true. Missing parent letters on
            # the shuffle still produce a real contradictory assumption.
            pins.extend(lit for lit in chosen if lit != TRUE)
            if trace:
                trace_lib = trace_install(solver, encoding, key)
        return encoding

    def snapshot(path, value):
        prior_write(path, dict(value, nominal_pins=nominal, assumption_count=len(pins),
                               missing_parent_letter=FALSE in pins, trace=trace_records(trace_lib)
                               if trace_lib else None))

    eager.build, eager.Cadical300, eager.write = build, Pinned, snapshot
    eager.solve(case, root, dest, deadline, 1, started, invoked, "E+P")


def remedy(packet, root, cap, language, kind, variable_class, variant):
    from mt1529_hints import apply_cube, set_hints

    prior_build = eager.build

    def build(solver, *args):
        encoding = prior_build(solver, *args)
        if encoding.names is None:
            return encoding
        if kind == "C":
            set_hints(encoding, language, variable_class, int(variant))
        else:
            assert kind == "B"
            apply_cube(encoding, language, int(variant))
        return encoding

    eager.build = build
    eager.solve(eager.load_case(packet), read(root), dest, deadline, int(cap), started, invoked, "E+P")


if action in ("probe", "trace"):
    probe(*arguments, trace=action == "trace")
elif action == "remedy":
    remedy(*arguments)
elif action == "toys":
    write(dest, checks.toy_panel(dest))
elif action == "plant":
    label, engine = arguments
    case_map = read(WORK / "roots.json")
    spec = case_map[label]
    write(dest, checks.check_plant(spec, spec, engine, specialize=False))
elif action == "wrong":
    specs = {label: spec for label, spec in read(WORK / "roots.json").items()
             if label.startswith("391-open")}
    write(dest, checks.wrong_row(specs, specs))
elif action == "archive":
    label, source = arguments
    case, _, _ = load(label)
    row = read(source)["certificates"][0]
    assert eager.text_hash(row["witness"]["plaintext"]) == row["text_sha256"]
    assert len(replay(case.packet(), row["witness"])) == 1027
    write(dest, dict(status="PASS", messages=9, characters=1027, text_sha256=row["text_sha256"]))
else:
    raise ValueError(action)
