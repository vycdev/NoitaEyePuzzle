"""Read-only replay of opened Noita practice pool seals for step 1526."""
from dataclasses import dataclass, field
from functools import cache
from hashlib import sha256
import json
from pathlib import Path

from ag1502_common import pool_for
from ag1502_select import choose, first_choice, merge
from ds1484_packets import replay
from fg1389_sources import normalized_body as normalize
import hy3025_fresh as thirty_generator
from hy3025_eval import replay_key
from hy3025_inputs import answer as dev_key
from hy1497_case import load_case
import kn25_1493_grade as floor_archive
from lb1394_common import FLOOR, LENGTHS
from lf1458_family import make_context
import pf1474_select as c1
from pin1503_select import enumerate_pool
import pr1521_run as withheld
import ro25b_run

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/sf1526"
OUT = ROOT / "results/selfloor_1526_20261120"
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
C1_ASSETS = ROOT / "generated/pr1521/assets"
THIRTY = "pinsolve30_25_1514"
PINS = "pinsolve25rw_1521"
SEVEN = "known718_1520"
TWO = "fresh25_1498"
READER = "readersoff25b_1506"
AB = "abcdefghijklmnopqrstuvwxyz "
VERIFY_29 = c1.verify_key
ENCODE = str.maketrans({char: chr(i) for i, char in enumerate(AB)})


def read(path):
    return json.loads(Path(path).read_bytes())


def receipt(directory, name):
    return read(ROOT / f"results/{directory}_20261120/{name}.json")


def encoded(value):
    return (json.dumps(value, indent=2) + "\n").encode()


def flat(rows):
    return bytes(x for row in rows for x in row)


def split(text):
    start = 0
    result = []
    for size in LENGTHS:
        result.append(list(text[start:start + size]))
        start += size
    assert len(text) == start
    return result


@dataclass
class Case:
    panel: str
    label: str
    template: object
    streams: tuple
    archived: dict
    method: str
    fallback: tuple = ()
    raw: list = field(default_factory=list)
    reference: bytes | None = None
    # When a sealed seed cannot be read, enumerate independently constrained
    # synthetic source variants. Exact grading is required for any pick.
    variants: tuple = ()
    null: bool = False
    opened_case: object = None

    @property
    def id(self):
        return f"{self.panel}/{self.label}"

    @property
    def language(self):
        return c1.language(self.opened_case or self.template.case)

    def united(self, streams=None):
        if self.template is None:
            return []
        return merge(self.template, self.streams if streams is None else streams).entries

    def original_pick(self):
        if self.template is None:
            return None, "abstain"
        picked = first_choice(self.template, self.streams)
        return choose("shared", self.fallback, picked) if self.fallback else picked


def configured(cards=29):
    c1.verify_key = VERIFY_29 if cards == 29 else replay_key
    c1.ASSETS = C1_ASSETS
    floor_archive.WORK = C1_ASSETS.parent
    floor_archive.parse = load_case
    ro25b_run.C1_TABLES = C1_ASSETS


@cache
def check_pin(path, size, digest):
    data = path.read_bytes()
    assert len(data) == size and sha256(data).hexdigest() == digest, path
    return path


def checked(spec, base=ROOT):
    path = base / spec["path"]
    if not path.exists() and path.is_relative_to(ROOT):
        path = LANE2 / path.relative_to(ROOT)
    return check_pin(path, spec["bytes"], spec["sha256"])


def relocated(spec, base):
    return None if spec is None else dict(spec, path=str(checked(spec, base)))


def arms_at(arms, base):
    return {label: dict(row, output=relocated(row["output"], base)) for label, row in arms.items()}


def entry_at(entry, base):
    return dict(entry, packet=relocated(entry["packet"], base))


def pool30(phase):
    configured(30)
    decision = receipt(THIRTY, phase + "_DECISIONS")
    if phase == "FRESH":
        entries = receipt(THIRTY, "FRESH_ROOTS")["cases"]
        hybrids = receipt(THIRTY, "FRESH_HYBRIDS")["cases"]
        sources = {label: dict(packet=entry["clause"], pools=hybrids[label]) for label, entry in entries.items()}
        solves = decision["solves"]
        reveal = receipt(THIRTY, "FRESH_REVEAL")["labels"]
    else:
        sources = receipt(THIRTY, "STAGE0")["cases"]
        solves = read(checked(decision["pools"]))["cases"]
        reveal = {label: label for label in decision["cases"]}
    cases = []
    archive = {}
    for label, recorded in decision["cases"].items():
        base_label = label.removesuffix("_removed")
        source = sources[base_label]
        if base_label not in archive:
            archive[base_label] = pool_for(source["packet"], source["pools"])
        template, arms, _ = archive[base_label]
        reference = None
        if phase != "FRESH" and base_label != "shuffle":
            spec = receipt("hybrid30_25_1509", "INPUTS")["cases"][base_label]["answer"]
            reference = replay(template.case.packet(), dev_key(spec))
        if label.endswith("_removed"):
            arms = tuple([row for row in arm if correct(row, reference) < 1007] for arm in arms)
        more = enumerate_pool(template, solves[label])
        cases.append(Case("1516-fresh" if phase == "FRESH" else "1514-" + phase.lower(),
                          reveal[label].removeprefix("fresh_"), template, (*arms, more), recorded,
                          "pinned", arms[:2], reference=reference, null="shuffle" in reveal[label]))
    return cases


def raw_floor(case_entry, raw, base, already):
    rows = []
    for name, arm in raw.items():
        if not arm["output"] or already[name]["output"]:
            continue
        single, _ = floor_archive.solution_pool(case_entry, arms_at({name: arm}, base))
        rows.extend(single.entries)
    return rows


def pool_floor(directory, phase):
    configured()
    decision = receipt(directory, phase + "_DECISIONS")
    seal = receipt(directory, phase + "_SEAL")
    if phase == "FRESH":
        entries = receipt(directory, "FRESH_ROOTS")["cases"]
    else:
        entries = receipt(directory, "OPENED_ROOTS")["cases"]
        if phase == "DEV":
            entries |= receipt(directory, "DEV_NULL_ROOTS")["cases"]
    cases = []
    for label, recorded in decision["cases"].items():
        spec = entry_at(entries[label], LANE2)
        admitted = seal["union_inputs"][label]
        template, _ = floor_archive.solution_pool(spec, arms_at(admitted, LANE2))
        raw = raw_floor(spec, seal["cases"][label], LANE2, admitted)
        cases.append(Case(("1498" if directory == TWO else "1520") + "-" + phase.lower(),
                          label.removeprefix("fresh_"), template, (template.entries,), recorded,
                          "floor", raw=raw, null="null" in label))
    return cases


def prior_layout_inputs():
    spec = receipt(READER, "FRESH_OUTPUTS")
    entries = read(checked(spec["roots"], LANE2))
    seals = {}
    for row in spec["cases"]:
        path = checked(row, LANE2)
        label = path.name.removeprefix("FRESH_").removesuffix("_SEAL.json").lower()
        seals[label] = read(path)["engines"]
    return entries, seals


def pool_readers():
    configured()
    entries, seals = prior_layout_inputs()
    cases = []
    for label, grade in receipt(READER, "FRESH_GRADE")["cases"].items():
        output = checked(next(row for row in receipt(READER, "FRESH_OUTPUTS")["cases"]
                              if Path(row["path"]).name == f"FRESH_{label.upper()}_SEAL.json"), LANE2)
        archived = read(output)["decision"]
        template, _ = ro25b_run.pooled(entries[label], seals[label])
        assert archived["C1"] is None or grade["C1"]["text_sha256"] == archived["C1"]["text_sha256"]
        cases.append(Case("1512-fresh", label, template, (template.entries,) if template else (),
                          archived, "reader", null=label == withheld.NULL))
    return cases


def pool_pins(phase, references):
    configured()
    if phase == "FRESH":
        entries = receipt(PINS, "FRESH_ROOTS")["entries"]
        seals = {label: receipt(PINS, f"FRESH_SEARCH_{label.upper()}")["arms"]
                 for label in entries}
    else:
        entries, seals = prior_layout_inputs()
    decision = receipt(PINS, phase + "_DECISIONS")
    solves = read(checked(decision["pools"]))["cases"]
    cases = []
    for label, archived in decision["cases"].items():
        base_label = label.removesuffix("_removed")
        view = withheld.load_view(entries[base_label], seals[base_label])
        reference = references.get(base_label)
        if label.endswith("_removed"):
            assert reference is not None
            view = {layout: (template, tuple([row for row in arm if correct(row, reference) < 1007]
                                             for arm in arms), stats)
                    for layout, (template, arms, stats) in view.items()}
        template = next((item[0] for item in view.values()), None)
        original = tuple(arm for _, arms, _ in view.values() for arm in arms)
        fallback = tuple([dict(row, rank=i) for i, row in enumerate(
            (row for _, arms, _ in view.values() for row in arms[index]), 1)] for index in range(2))
        pinned = tuple([dict(row, layout=layout) for row in enumerate_pool(item[0], solves[label][layout])]
                       for layout, item in view.items())
        cases.append(Case("1523-fresh" if phase == "FRESH" else "1521-" + phase.lower(),
                          label, template, (*original, *pinned), archived, "pins", fallback,
                          reference=reference, null=base_label == withheld.NULL))
    return cases


def correct(row, reference):
    return sum(a == b for a, b in zip(row["flat"], reference, strict=True))


def recorded_witness(row, original, case):
    path = checked(original)
    actual = (json.dumps(row["witness"], sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    assert actual == path.read_bytes(), (case.id, path, "witness bytes")
    return dict(original, bytes=len(actual), sha256=sha256(actual).hexdigest())


def reproduce(case, row, rule):
    """Reconstruct the original decision fields and compare their JSON bytes."""
    original = case.archived
    choices = case.united()
    key = "C1" if case.method in ("floor", "reader") else "selected"
    prior = original[key]
    assert bool(row) == bool(prior), (case.id, rule, original["rule"])
    data = None
    if row is not None:
        data = dict(rank=row["rank"], text_sha256=row["text_sha256"], exact_messages=9,
                    witness=recorded_witness(row, prior["witness"], case))
        if key == "C1":
            data.update(engines=row["engines"], fourgram=row["old4"], S=row["S"],
                        worst_message=row["worst"])
            if case.method == "reader":
                old = case.template.entries[row["rank"] - 1]
                data.update(layout=old["layout"], also_layouts=old["also_layouts"])
        else:
            data.update(arm=row["arm"], fourgram=row["old4"], fivegram=row["S"])
            if case.method == "pins":
                data["layout"] = row["layout"]
    test = {key: data, "rule": rule}
    if "distinct" in original:
        test.update(distinct=len(choices), readable=sum(r["old4"] >= FLOOR for r in choices))
    # Preserve the archive's JSON key order while independently recomputing values.
    assert set(test) == set(original), (case.id, test.keys(), original.keys())
    actual = encoded({k: test[k] for k in original})
    expected = encoded(original)
    assert actual == expected, (case.id, original, test)
    return dict(decision_sha256=sha256(actual).hexdigest(), rule=rule, distinct=len(choices),
                readable=sum(r["old4"] >= FLOOR for r in choices), pick=data)
