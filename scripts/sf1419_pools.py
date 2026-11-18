"""Load only the revealed Noita practice inputs named by SELECTFI."""
from dataclasses import dataclass
import hashlib
import itertools
from pathlib import Path

from sf1419_common import (
    ARCHIVE, LANE1, LANE2, MIN_CORRECT, ROOT, SELECT, TOTAL, bp_candidates,
    digest, flat, legacy_decrypt, load, normalize, np, parse, records, replay,
    verify, with_meta,
)
from lb1394_common import parse_packet

R = ROOT / "results"
CUTS = (1200, 3600, 7200, 14400)
EARLY = R / "gate38ready_1411_20261118/lb1394_partial"
LATE = R / "gate38ready_1411_20261118/lb1394_remaining"
COPY = R / "copyrung_1413_20261118"
W4 = R / "w4exact_1414_20261118"


@dataclass
class Pool:
    cohort: str
    tag: str
    cutoff: float | str
    language: str
    known: int
    family: str
    null: bool
    count: int
    retained: int
    packet: dict | None
    rows: list | None
    truth: dict | None = None
    groups: tuple = ()
    historical: dict | None = None
    source: str = "saved certificates"

    def identity(self):
        return self.cohort, self.tag, self.cutoff

    def annotate(self):
        if self.truth is None:
            return None, False if self.count == 0 else None
        target = replay(self.truth, self.packet, self.family, self.groups)
        present = [row for row in self.rows if row.text is not None]
        if not present:
            return None, False if self.count == 0 else None
        matrix = np.frombuffer(b"".join(row.text for row in present), np.uint8).reshape(-1, TOTAL)
        accuracies = np.count_nonzero(matrix == np.frombuffer(target, np.uint8), axis=1)
        for row, count in zip(present, accuracies, strict=True):
            row.correct = int(count)
        best = max(present, key=lambda row: row.correct)
        verified = False
        if best.correct >= MIN_CORRECT:
            verified = any(replay(row.witness, self.packet, self.family, self.groups) == row.text
                           for row in present if row.correct >= MIN_CORRECT)
        return best.correct, verified if verified or len(present) == self.count else None

    def info(self):
        best, truth_present = self.annotate()
        return dict(cohort=self.cohort, case=self.tag, cutoff=self.cutoff, language=self.language,
                    known=self.known, family=self.family, null=self.null, certificates=self.count,
                    witnesses=self.retained, truth_present=truth_present, best_saved=best, source=self.source)


def witness(path):
    result = next(records(path))["witness"] if path.suffix == ".jsonl" else load(path)
    return dict(result["key"], plaintext=result["plaintext"]) if "key" in result else result


def native_pool(cohort, tag, cutoff, packet, metadata, saved, truth=None, *, family="L1249",
                null=False, groups=(), historical=None):
    rows = [row for row in with_meta(metadata, saved) if row.seconds <= cutoff]
    return Pool(cohort, tag, cutoff, packet["language"], sum(x is not None for msg in packet["crib"] for x in msg),
                family, null, len(rows), sum(row.witness is not None for row in rows), packet, rows,
                truth, groups, historical)


def indexed(paths):
    entries = {}
    hashes = set()
    for path in paths:
        sha = digest(path)
        if sha in hashes:
            continue
        hashes.add(sha)
        for row in records(path):
            old = entries.setdefault(row["rank"], row)
            assert old["seconds"] == row["seconds"] and flat(old["witness"]) == flat(row["witness"])
    return entries


def longbudget():
    long = R / "longbudget_1394_20261117"
    for case in load(long / "STAGE1.json")["cases"]:
        tag = case["case"]
        receipt = load((LATE if tag in ("1378_en1", "1389_fi1") else EARLY) / f"{tag}.json")
        directory = ARCHIVE / receipt["attempt"]
        original = verify(case["input"], ARCHIVE / case["input"]["path"])
        packet = normalize(parse_packet(original))
        truth = witness(verify(case["answer"], ARCHIVE / case["answer"]["path"])) if case.get("answer") else None
        sealed = load(directory / "SEALED.json")
        by_name = {Path(pin["path"]).name: pin for pin in sealed["files"]}
        verify(by_name["input.txt"], directory / "input.txt")
        streams = [verify(pin, directory / name) for name, pin in by_name.items()
                   if name.startswith("snapshot-") or name == "native.json.texts.jsonl"]
        meta_name = "native.json.certificates.jsonl"
        metadata = list(records(verify(by_name[meta_name], directory / meta_name))) if meta_name in by_name else []
        assert len(metadata) == sealed["certificates"]
        assert [r["rank"] for r in metadata] == list(range(1, len(metadata) + 1))
        assert [r["seconds"] for r in metadata] == sorted(r["seconds"] for r in metadata)
        saved = indexed(streams)
        for frozen, graded, cutoff in zip(sealed["evaluations"], receipt["evaluations"], CUTS, strict=True):
            assert frozen["seconds"] == graded["seconds"] == cutoff
            yield native_pool("1394 cutoffs", tag, cutoff, packet, metadata, saved, truth,
                              null=truth is None, historical=dict(frozen=frozen, grade=graded))


def prefix_truth(packet):
    key = dict(q=packet["q"], T=packet["T"])
    return dict(key, plaintext=legacy_decrypt(packet["ciphertext"], key, packet["n"], packet["a"]))


def historic_cutoff(row):
    if row["cohort"].startswith("1400"):
        return "fixed prefix endpoint" if row["cohort"].endswith("prefixes") else 1200
    for item in row["pins"]:
        path = Path(item["path"])
        if path.name.startswith("SEAL_"):
            data = load(ROOT / path)
            for key in ("seconds", "cap_seconds", "budget"):
                if isinstance(data.get(key), (int, float)):
                    return data[key]
    return "saved endpoint"


def panel():
    freeze = load(SELECT / "SELECTION_FREEZE.json")
    correction = load(SELECT / "ROLE_CORRECTION.json")
    bp = LANE2 / "generated/bp1400"
    opened = LANE2 / "generated/sl1403"
    old = {(r["cohort"], r["tag"]): r for r in load(SELECT / "STAGE2.json")["rows"]}
    stage0 = load(opened / "stage0_panel.json")
    tracked_stage0 = load(SELECT / "STAGE0.json")["rows"]
    assert all(tracked_stage0[tag] == row for tag, row in stage0["rows"].items())
    guard_history = load(R / "guard38_1404_20261118/STAGE2.json")
    guarded = {(r["cohort"], r["tag"]): r for r in guard_history["saved_grades"]}
    hashes = {row["reference_text_sha256"] for row in freeze["datasets"]}
    truths = {}
    for tag in ("EN_a", "FI0", "EN_b", "FI_c", "FI_b"):
        result = load(opened / f"opened_{tag}.json")
        hashed = hashlib.sha256(flat(result)).hexdigest()
        assert hashed in hashes
        truths[hashed] = result

    for frozen in freeze["datasets"]:
        cohort, tag = frozen["cohort"], frozen["tag"]
        key = cohort, tag
        null = frozen["role"] == "null" or "/".join(key) == correction["case"]
        lang = "fi" if "fi" in tag.lower() or cohort == "1400 fixed prefixes" else "en"
        assert null == (guarded[key]["role"] == "null"), key
        historical = dict(old=old[key], guard=guarded[key], freeze=frozen)
        historical["r2"] = (tracked_stage0.get(tag) if (cohort == "1400 portfolio" or key == ("1398 fresh", "en1"))
                            else None)
        if key == ("1398 fresh", "en1"):
            historical["r2"] = tracked_stage0["1398_en1"]
        cutoff = historic_cutoff(frozen)
        count, retained = frozen["total"], frozen["retained"]
        known = frozen["known"]
        packet = truth = None
        if cohort.startswith("1400"):
            pins = [item for item in frozen["pins"] if item["path"].startswith("generated/bp1400/")]
            inputs = [verify(item, LANE2 / item["path"]) for item in pins
                      if Path(item["path"]).parent.name == "inputs"]
            packet = parse(inputs[0], bank=True)
            lang = packet["language"]
            truth = truths.get(frozen["reference_text_sha256"])
            entries = []
            seen_keys = set()
            for item in pins:
                if not item["path"].endswith(".json.texts.jsonl"):
                    continue
                for entry in records(verify(item, LANE2 / item["path"])):
                    if cohort != "1400 fixed prefixes" and entry["seconds"] > cutoff:
                        continue
                    w = entry["witness"]
                    k = tuple(w["q"] + list(itertools.chain.from_iterable(w["T"])))
                    if cohort != "1400 portfolio" or k not in seen_keys:
                        entries.append(entry)
                        seen_keys.add(k)
            candidates = bp_candidates(entries, packet)
            assert len(candidates) == retained, key
            source = "saved certificates"

        elif cohort.startswith(("1393", "1398")):
            allowed = (LANE1 / "generated/nc1393", LANE1 / "generated/fg1398")
            paths = [verify(item, Path(item["path"])) for item in frozen["pins"]
                     if any(Path(item["path"]).is_relative_to(base) for base in allowed)]
            inp = next(path for path in paths if path.parent.name == "inputs" and path.stem == tag)
            packet = parse(inp)
            lang = packet["language"]
            cutoff = float(inp.read_text().splitlines()[0].split()[3])
            raw = next(path for path in paths if path.name.endswith(".json.texts.jsonl"))
            saved = indexed([raw])
            metadata = next((path for path in paths if path.name.endswith(".json.certificates.jsonl")), None)
            candidates = list(with_meta(list(records(metadata)), saved)) if metadata else []
            assert len(candidates) == count
            assert sum(row.witness is not None for row in candidates) == retained
            answer = next((path for path in paths if path.parent.name == "answers"), None)
            tracker = next((path for path in paths if path.name.startswith("truth_")), None)
            if answer:
                truth = witness(answer)
            elif tracker:
                keydata = [int(x) for x in tracker.read_text().split()]
                n = packet["n"]
                moves = [keydata[i:i+n] for i in range(n, len(keydata), n)]
                truth = prefix_truth(dict(packet, q=keydata[:n], T=moves))
            elif tag == "dev_roundtrip_en0":
                truth = prefix_truth(packet)
            elif tag == "fast_dev_en0":
                truth = next(row.witness for row in candidates
                             if row.text_sha256 == frozen["reference_text_sha256"])
            source = "saved certificates"
        elif retained == 0:
            candidates = []
            source = "verified committed empty-pool decision"
        else:
            candidates = None
            source = "nonempty pool pinned outside input allowlist"
        if truth:
            assert hashlib.sha256(flat(truth)).hexdigest() == frozen["reference_text_sha256"], key
        yield Pool(cohort, tag, cutoff, lang, known, "L1249", null, count, retained,
                   packet, candidates, truth, historical=historical, source=source)


def copyrung():
    freeze = load(COPY / "INPUTS.json")
    groups = load(verify(freeze["ties"], COPY / "TIES.json"))["nonsingleton_classes"]
    for path in sorted(COPY.glob("RUN_*.json")):
        row = load(path)
        tag, frac, tied = row["case"], row["fraction"], row["ties"]
        null = tag == "null"
        arm = freeze["nulls"][frac] if null else freeze["cases"][tag]["arms"][f"{frac}_{'ties' if tied else 'base'}"]
        packet_pin = arm["packet"]
        packet = normalize(load(verify(packet_pin, ROOT / packet_pin["path"])))
        answer = None if null else freeze["cases"][tag]["answer"]
        truth = witness(verify(answer, ROOT / answer["path"])) if answer else None
        seal = load(verify(row["output_seal"], ROOT / row["output_seal"]["path"]))
        pins = {Path(pin["path"]).name: pin for pin in seal["artifacts"]}
        paths = {name: verify(pins[name], ROOT / pins[name]["path"]) for name in
                 ("native.json", "native.json.texts.jsonl", "native.json.certificates.jsonl") if name in pins}
        metadata = list(records(paths["native.json.certificates.jsonl"])) if "native.json.certificates.jsonl" in paths else []
        assert len(metadata) == load(paths["native.json"])["distinct_texts"]
        saved = indexed([paths["native.json.texts.jsonl"]])
        yield native_pool("1413 practice", path.stem.removeprefix("RUN_"), row["budget"], packet,
                          metadata, saved, truth, null=null, groups=groups if tied else (), historical=row)


    manifest = {pin["path"]: pin for pin in load(COPY / "BULK_MANIFEST.json")["files"]}
    def pinned(name):
        key = f"generated/cr1413/{name}"
        return verify(manifest[key], ROOT / key)

    control_input = normalize(legacy_packet(pinned("prefix_input.txt")), "en")
    truth_spec = next(row for row in load(R / "longbudget_1394_20261117/STAGE1.json")["cases"]
                      if row["case"] == "1389_en0")["answer"]
    l1249_truth = witness(verify(truth_spec, ARCHIVE / truth_spec["path"]))
    for label in ("prefix_base", "prefix_ties"):
        native = load(pinned(f"{label}.json"))
        assert native["status"] == "NODE_LIMIT" and native["distinct_texts"] == 0
        yield native_pool("1413 controls", label, native["elapsed_seconds"], control_input,
                          [], {}, l1249_truth)


def wide():
    folder = LANE1 / "generated/w4x1414"
    manifest = {item["path"]: item for item in load(W4 / "BULK_MANIFEST.json")["files"]}
    for case in load(W4 / "PLANT_FREEZE.json")["cases"].values():
        manifest[case["answer"]["path"]] = case["answer"]
        for rung in case["rungs"].values():
            manifest[rung["packet"]["path"]] = rung["packet"]

    def pinned(rel):
        return verify(manifest[f"generated/w4x1414/{rel}"], folder / rel)

    for path in sorted(W4.glob("GRADE_*.json")):
        row = load(path)
        tag, pct, cap = row["case"], row["known_percent"], row["budget"]
        packet = normalize(load(pinned(f"inputs/{tag}_{pct}.json")))
        null = tag == "null"
        truth = None if null else witness(pinned(f"inputs/{tag}.truth.json"))
        stem = path.stem.removeprefix("GRADE_")
        seal = load(W4 / f"SEAL_{stem}.json")
        specs = {Path(item["path"]).name: item for item in seal["artifacts"]}
        metadata = []
        saved = {}
        if row["certificates"]:
            meta = f"{stem}.json.certificates.jsonl"
            all_texts = f"{stem}.json.alltexts.jsonl"
            metadata = list(records(verify(specs[meta], folder / "outputs" / meta)))
            stream = verify(specs[all_texts], folder / "outputs" / all_texts)
            saved = {row["rank"]: dict(item, seconds=row["seconds"])
                     for row, item in zip(metadata, records(stream), strict=True)}
        # 1414 saved the native endpoint, which includes the decoder's final
        # certificate flush. Respect its endpoint population and stated cap.
        pool = native_pool("1414 W4", stem, float("inf"), packet, metadata, saved, truth,
                           family="W4", null=null, historical=row)
        pool.cutoff = cap
        assert pool.count == row["certificates"] and pool.retained == pool.count
        yield pool

    truth = witness(pinned("inputs/en0.truth.json"))
    for tag in ("oracle", "wrong_prefix"):
        inp = folder / "inputs" / f"{tag}.txt"
        packet = normalize(legacy_packet(inp), "en")
        reference = normalize(load(pinned("inputs/en0_50.json")))
        assert packet["ciphertext"] == reference["ciphertext"]
        expected_crib = [line.copy() for line in reference["crib"]]
        if tag == "wrong_prefix":
            expected_crib[0][0] = (expected_crib[0][0] + 1) % 27
        assert packet["crib"] == expected_crib and packet["T"] == truth["T"]
        native = load(pinned(f"outputs/{tag}.json"))
        metadata, saved = [], {}
        if native["distinct_texts"]:
            metadata = list(records(pinned(f"outputs/{tag}.json.certificates.jsonl")))
            saved = indexed([pinned(f"outputs/{tag}.json.texts.jsonl")])
        assert len(metadata) == native["distinct_texts"]
        yield native_pool("1414 W4 controls", tag, packet["cap"], packet, metadata, saved,
                          None if tag == "wrong_prefix" else truth, family="W4")

    control_input = normalize(legacy_packet(folder / "inputs/l1249_prefix.txt"), "en")
    truth_spec = next(row for row in load(R / "longbudget_1394_20261117/STAGE1.json")["cases"]
                      if row["case"] == "1389_en0")["answer"]
    l1249_truth = witness(verify(truth_spec, ARCHIVE / truth_spec["path"]))
    for tag in ("prefix_copy", "prefix_frozen"):
        native = load(pinned(f"outputs/{tag}.json"))
        assert native["status"] == "NODE_LIMIT" and native["distinct_texts"] == 0
        yield native_pool("1414 L1249 controls", tag, native["elapsed_seconds"], control_input,
                          [], {}, l1249_truth)


def legacy_packet(path):
    from sf1419_common import legacy_parse
    return dict(legacy_parse(path), cap=float(path.read_text().splitlines()[0].split()[3]))


def pools():
    yield from longbudget()
    yield from wide()
    yield from copyrung()
    yield from panel()
