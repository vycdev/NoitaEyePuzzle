"""Copy the long-job practice units and reproduce its suffix-shuffle recipe."""
from collections import Counter
from dataclasses import asdict, replace
from pathlib import Path
import random
import shutil

from cs1464_engine import prefix_packet
from ft1578_runtime import ROOT, pin, read, verify, write
from nj1606_common import check_packet
from wt1694_solver import SOURCE, WORK, archived_functions, stock

LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
LONG = Path("results/fulltextlong_1578_20261122")
OUT = ROOT / "results/wholetext57_1694_20261123"
FULL = ("43-en-full", "57-fi-full", "57-en-full", "83-fi-full")
SOURCE_RECORDS = ("INPUTS.json", "PLAN.md", "STAGE0.json")
NULL = "57-fi-null"
COMPACT_COUNTS = ROOT / "results/compact83_1571_20261121/STAGE2.json"
GEOMETRY = ROOT / "results/eyegeom_1279_20261110/EYE_GEOMETRY.json"


def copy(unit, spec, field):
    path = LANE3 / spec["path"]
    target = (WORK / "evaluator" / f"{unit}.json" if field == "answer"
              else WORK / "inputs" / path.name)
    verify(spec, path)
    shutil.copyfile(path, target)
    return verify(spec, target)


def inputs():
    manifest = read(LANE3 / LONG / "INPUTS.json")
    old_receipt = read(LANE3 / LONG / "STAGE0.json")
    for spec in manifest["source_code"]:
        verify(spec)
    for spec in manifest["job_freeze"]:
        if spec["path"] == str(LONG / "PLAN.md"):
            verify(spec, LANE3 / spec["path"])
    controls = {}
    compact = read(COMPACT_COUNTS)["rows"]
    for n in (43, 57, 83):
        for language in ("en", "fi"):
            label = f"{n}-{language}"
            path = LANE3 / f"generated/ft1578/pins/{label}.json"
            target = WORK / "inputs" / f"{label}.keyed-pin.json"
            control = read(path)
            assert control == old_receipt["controls"][label]["result"]
            shutil.copyfile(path, target)
            controls[label] = pin(target)
    units = {name: {field: copy(name, spec, field)
                   for field, spec in manifest["units"][name].items()}
             for name in (*FULL, "43-fi-null")}
    for name, unit in units.items():
        packet = read(ROOT / unit["packet"]["path"])
        check_packet(packet, int(name[:2]))
        assert packet["names"] == [] and packet["moves"] == [[0, list(range(packet["n"]))]]
        expected = 899 if name.endswith("null") else 1027
        assert sum(x is not None for body in packet["crib"] for x in body) == expected
        assert read(ROOT / unit["root"]["path"])["status"] == "ROOT_COMPLETE"
    initial = {}
    for name in FULL:
        label = name.removesuffix("-full")
        cards, lang = label.split("-")
        initial[name] = (read(ROOT / controls[label]["path"])["cnf"] if cards == "43" else
                         compact[cards]["full"]["cells"][lang]["compact"]["cnf"])
    return dict(units=units, controls=controls, initial_cnf=initial,
                source_code=manifest["source_code"],
                sources=[*[pin(LANE3 / LONG / name) for name in SOURCE_RECORDS],
                         pin(COMPACT_COUNTS)])


def prepare_null(pinned, run):
    tmp = WORK / "tmp"
    label = "57-fi-full"
    source = stock.load_case(ROOT / pinned["units"][label]["packet"]["path"])
    past = pinned["units"]["43-fi-null"]
    historical = stock.load_case(ROOT / past["packet"]["path"])

    scope = dict(random=random, Counter=Counter, FRACTIONS={"7_8": (7, 8)})
    archived_functions("cr1413_common.py", {"prefix_lengths"}, scope)
    archived_functions("cr1413_prepare.py", {"matched_null"}, scope)
    lengths = list(map(len, source.crib))
    geometry = read(GEOMETRY)
    assert geometry["lengths"] == lengths
    cuts = scope["prefix_lengths"](lengths, "7_8")
    assert cuts == [body.index(None) for body in historical.crib] and sum(cuts) == 899
    protected = {tuple(cell) for pair in geometry["S3"]["fixed_background"] for cell in pair}
    seed = 1568000000 + 57 * 1000 + 100 + 3
    prefix = [row[:cut] + [None] * (len(row) - cut)
              for row, cut in zip(source.crib, cuts, strict=True)]
    masked = [[-1 if x is None else x for x in row] for row in prefix]
    shuffled, details = scope["matched_null"](source.ciphertext, masked, protected, seed)
    assert all(row["changed"] > 0 for row in details)
    masked_source = replace(source, crib=prefix)
    null_case = replace(masked_source, ciphertext=shuffled)
    packet = WORK / "inputs" / f"{NULL}.json"
    write(packet, asdict(null_case) | {field: list(getattr(null_case, field).items())
                                     for field in ("names", "moves")})
    check_packet(read(packet), 57)

    # Rebuild the original native prefix mask exporter. It used historical
    # language files at load time, although root propagation never uses them.
    # Bypass those reads in root-only mode and compare to its archived masks.
    legacy = SOURCE / "mb1405_decode.cpp"
    cpp = tmp / "root_export.cpp"
    code = legacy.read_text()
    for old, new in (
        ("for(int p=0;p<a+1;++p)for(int r=0;r<n;++r)",
         "for(int p=0;p<a+states;++p)for(int r=0;r<n;++r)"),
        ("readers[x]=(n==83&&a==27)?3*x:n*x/a;", "readers[x]=n*x/a;"),
    ):
        assert code.count(old) == 1
        code = code.replace(old, new)
    for marker, tail in (("::lp.resize(", 'throw runtime_error("bad LM");'),
                         ("slp.resize(sz);", 'throw runtime_error("bad S model");')):
        assert code.count(marker) == 1 and code.count(tail) == 1
        begin = code.index(marker)
        end = code.index(tail, begin) + len(tail)
        code = code[:begin] + "if(!root_only){" + code[begin:end] + "}" + code[end:]
    cpp.write_text(code)
    exporter = tmp / "root_export"
    timings = [run("compile-root", 120, ("compile", "-Wno-deprecated-declarations",
                                        "-I", SOURCE, cpp, "-o", exporter))]
    for name, case in (("43-fi-prefix-check", historical), (NULL, masked_source)):
        prefix_file = tmp / f"{name}.prefix"
        root = (tmp if name != NULL else WORK / "inputs") / f"{name}.root.json"
        prefix_packet(case, prefix_file, 90)
        timings.append(run(f"export-{name}", 95, ("exec", exporter, prefix_file, root, "root")))
        record = read(root)
        assert record["status"] == "ROOT_COMPLETE" and record["root_consistent"]
        assert len(record["root_domains"]) > case.n * (case.a + 1)
        if name != NULL:
            assert record["root_domains"] == read(ROOT / past["root"]["path"])["root_domains"]
    return dict(unit=dict(packet=pin(packet), root=pin(root)), seed=seed, retained_prefix=899,
                cuts=cuts, protected=len(protected), shuffle_by_message=details, timings=timings,
                geometry=pin(GEOMETRY), native_exporter_source=pin(legacy),
                regenerated_exporter_source=pin(cpp), archived_43_root_masks_exact=True)
