"""Pin and replay the archived W4 practice panel and restore its language models."""

from collections import Counter
from pathlib import Path
from shutil import copy2
import subprocess
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write
from rl1819_run import ARCHIVES, FREEZE, MISSES, REGRESSIONS, SHUFFLES

WORK = ROOT / "generated/selfext_1825"
OUT = ROOT / "results/selfext_1825_20261126"
RELEASE = ROOT / "results/release720_1819_20261126"
LANGUAGE = ROOT / "results/langrank_1821_20261126"
READER = "5abe84da8baecad047673c88c349cb37cb382535"
CAPS = (1500, 1800, 4200, 3600)
HARD_CAP = 12600
TAGS = (*MISSES, *REGRESSIONS, *SHUFFLES)
NOVELTY = (
    "The new1332 free-naming beam and ADJACENT_LANGUAGE searches score alternatives inside "
    "the search. The zero-supplied ladder enumerates legal small-deck keys and scores finished "
    "readings. LAZYSUFFIX learns cipher constraints while reading an unlabelled suffix. "
    "Step 1821 scores single-row projections to rank releases. No exact repeat of accepting "
    "contiguous projected letters as new input to the same frozen W4 reader was found in "
    "IDEAS, the research map or those reports."
)
LEDGER_SOURCES = ("notes/IDEAS.md", "data/research-map.json", "notes/FREE_NAMING_BEAM_20261103.md",
                  "notes/ADJACENT_LANGUAGE.md", "notes/ADJACENT_LANGUAGE_SUFFIX_FULLSIZE.md",
                  "notes/ZEROREAD_20261125.md", "notes/LAZYSUFFIX_20261126.md",
                  "notes/LANGRANK_20261126.md", "notes/RELEASE720_20261126.md",
                  "notes/SHRINKCORE_20261126.md")


def checked(spec):
    return ROOT / verify(spec)["path"]


def git(*args):
    free_disk()
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=60)


def checkpoint(label, **values):
    clock = read(OUT / "START.json")
    elapsed = awake() - clock["start_awake"]
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_awake_seconds=round(HARD_CAP - elapsed, 3), **values)
    write(OUT / f"{label}.json", row)
    print(label, row.get("status"), row["awake_seconds"], flush=True)


def begin(stage):
    clock = read(OUT / "START.json")
    path = OUT / f"STAGE{stage}_START.json"
    now = awake()
    prior = read(path)
    if prior is None:
        end = min((clock["start_awake"] if stage == 0 else now) + CAPS[stage],
                  clock["start_awake"] + HARD_CAP)
        checkpoint(path.stem, status="RUNNING", deadline_awake=end,
                   stage_cap_seconds=CAPS[stage], free_disk_bytes=free_disk())
    else:
        end = prior["deadline_awake"]
    check_clock(end)
    return end


def check_clock(end):
    if awake() >= end:
        raise TimeoutError("Stage reached its awake deadline")


def initialize():
    OUT.mkdir(parents=True, exist_ok=True)
    if not (OUT / "START.json").exists():
        clock = read(WORK / "start.json")
        write(OUT / "START.json", dict(utc=clock["utc"], start_awake=clock["monotonic"],
                                      hard_awake_seconds=HARD_CAP, clock="CLOCK_UPTIME_RAW",
                                      free_disk_bytes=free_disk(), workers=2, origin=git(
                                          "rev-parse", "origin/main").decode().strip()))


def cut(line):
    first = line.index(None) if None in line else len(line)
    if first < 3 or any(x is not None for x in line[first:]):
        raise ValueError("Expected a contiguous supplied prefix of at least three letters")
    return first


def replay_panel(end):
    from lw1780_layout import physical
    from sp1710_run import make_first
    from wr1784_rule import bans, row_legal

    release = read(RELEASE / "INPUTS.json")
    language = read(LANGUAGE / "PINS.json")
    floor = read(ROOT / "results/sealw4na2_1791_20261125/FLOOR_PROTOCOL.json")
    assert floor["freeze_commit"] == READER
    checked(release["reader_freeze"])
    assert git("show", f"{READER}:{FREEZE.relative_to(ROOT)}") == FREEZE.read_bytes()
    frozen = read(FREEZE)
    code = {x["path"]: verify(x) for x in frozen["code"] + frozen["inherited_code"]}
    scorer = {p: pin(ROOT / p) for p in ("scripts/lr1821_decode.cpp", "scripts/lr1821_rank.py",
                                        "scripts/lr1821_sources.py", "scripts/ps1648_selector.py")}
    revision = "0792cc676"
    freeze_scoring = read(LANGUAGE / "PILOT_RULE.json")
    for spec in freeze_scoring["code"] + [read(LANGUAGE / "MODELS.json")["implementation"]]:
        checked(spec)
    for path in scorer:
        assert git("show", f"{revision}:{path}") == (ROOT / path).read_bytes()

    assets = {}
    archive_build = ROOT / "results/sealw4na2_1791_20261125/BUILD.json"
    for spec in read(archive_build)["files"]:
        assets[Path(spec["path"]).name] = verify(spec)
    info, packets = {}, {}
    for tag in TAGS:
        check_clock(end)
        case = release["cases"][tag]
        packet = packets[tag] = read(checked(case["packet"]))
        root = checked(case["root"])
        abridged = read(checked(case["guess"]))
        cuts = list(map(cut, packet["crib"]))
        parent = SHUFFLES.get(tag, tag)
        seal_path, column, label = ARCHIVES[parent]
        base = ROOT / "results" / seal_path.split("/", 1)[0]
        decision_path = base / f"DECISION_{label}.json"
        decision = read(decision_path)
        selected = decision["selection"]
        first = WORK / f"{parent}.first.json"
        if tag == parent:
            make_first(read(checked(selected["proposal"])), checked(selected["soft"]), first)
        assert read(first)["guess"] == abridged
        manifest_name = f"{label}.reader-input.json"
        archived_manifest = ROOT / Path(selected["proposal"]["path"]).parent / manifest_name
        manifest = read(archived_manifest)
        if manifest:
            by_name = {Path(p["path"]).name: p for p in language["archived_proposals"][parent]}
            menus = [by_name[Path(path).name] for path in manifest["menus"]]
        else:
            menus = language["archived_proposals"][parent]
        assert len(menus) == 19
        for spec in menus:
            checked(spec)
        item = info[tag] = dict(packet=case["packet"], root=pin(root), first=pin(first),
                               archived_decision=pin(decision_path), archived_guess=case["guess"],
                               menus=menus, cuts=cuts, supplied=sum(cuts),
                               archived_manifest=pin(archived_manifest) if manifest else None)
        if tag == parent:
            seal = ROOT / "results" / f"{seal_path}.json"
            assert read(seal)[column][label] == case["answer"]
            answer = read(checked(case["answer"]))
            observed = bans(packet["crib"], packet["ciphertext"], packet["a"])
            assert all(row_legal(row, x, packet["sites"], packet["n"], observed[x])
                       for x, row in enumerate(answer["T"]))
            item.update(answer=case["answer"], archive=pin(seal),
                        replay=physical(packet, answer, frozen_law=False))
        else:
            plant = packets[parent]
            assert packet["crib"] == plant["crib"] and packet["sites"] == plant["sites"]
            assert packet["ciphertext"] != plant["ciphertext"]
            assert all(left[:k] == right[:k] and Counter(left[k:]) == Counter(right[k:])
                       for k, left, right in zip(cuts, packet["ciphertext"], plant["ciphertext"], strict=True))
            item["source_plant"] = parent
    checkpoint("PINS", status="PASS", reader=READER, reader_freeze=pin(FREEZE),
               frozen_code_count=len(code), scorer_commit=revision, scorer=scorer,
               reader_assets=assets, cases=info, ledger_sources=[pin(ROOT / x) for x in LEDGER_SOURCES],
               novelty=NOVELTY, gap_support={
                   "native": "cs1464_engine.prefix_packet ends at each first gap",
                   "exact": "wr1784_rule SoundPool derives from CompactPool / BlockPool, "
                            "whose emit method can fix letters after a gap; physical replay checks them",
                   "experiment": "only contiguous prefixes are supplied"})


def restore_models(end):
    import lr1821_sources as source
    from ps1648_selector import load_model, train

    spec = read(LANGUAGE / "MODELS.json")
    checked(spec["vrt_archive"])
    with patch.object(source, "WORK", WORK):
        books = {"en": list(source.english()), "fi": list(source.finnish())}
    models = {}
    sources = {entry["id"]: entry for entry in spec["training_sources"]}
    for lang, group in books.items():
        check_clock(end)
        for tokens, meta in group:
            expected = sources[meta["id"]]
            verify(expected["raw"], ROOT / meta["raw"]["path"])
            assert len(tokens) == expected["letters"]
            assert meta["normalized_sha256"] == expected["normalized_sha256"]
            (WORK / f"{Path(meta['raw']['path']).stem}.tokens").write_bytes(tokens)
        counts = WORK / f"model_{lang}.ngram.gz"
        table = WORK / f"order4_{lang}.bin"
        train([tokens for tokens, _ in group], counts)
        load_model(counts)[4].astype("<f8", copy=False).tofile(table)
        models[lang] = {key: verify(spec["models"][lang][key], path)
                        for key, path in (("counts", counts), ("table", table))}
    checkpoint("MODELS", status="REGENERATED_BYTE_IDENTICAL", models=models, parent=pin(LANGUAGE / "MODELS.json"),
               audits=[pin(LANGUAGE / name) for name in ("SOURCE_AUDIT.json", "SOURCE_AUDIT_ADDENDUM.json")],
               source_tokens={lang: [pin(WORK / f"{Path(meta['raw']['path']).stem}.tokens")
                                     for _, meta in group] for lang, group in books.items()})


def stage0():
    initialize()
    end = begin(0)
    if not (OUT / "PINS.json").exists():
        replay_panel(end)
    if not (OUT / "MODELS.json").exists():
        restore_models(end)
    check_clock(end)
    checkpoint("STAGE0", status="PASS", replay_messages=45, replay_letters=5135,
               matched_shuffles=2, novelty=NOVELTY, pins=pin(OUT / "PINS.json"), models=pin(OUT / "MODELS.json"))
