"""Derive the paired-seed layout diagnostic and the new-key practice panel."""
from collections import Counter
from importlib.metadata import version
from itertools import combinations
from shutil import copyfile
import random

from fg1412_sources import audit_null, serialize
from fg1389_run import match_null
from lb1394_common import PREFIXES, READERS, parse_packet
from ld1460_clause import prepare_root
from ld1460_common import (
    ANSWERS, ASSETS, CAP, FG_OUT, LF, LF_OUT, OUT, PACKETS, ROOT, RS, RS_OUT, WORK,
    check_child, guard, load, pin, setup, verify_pin, write,
)
from lf1458_family import SEEDS, family, make_context
from rv1454_grade import verify

OPENED = ("en0", "en1", "fi0", "fi1")
DIAG = ("en0", "fi0")
NULL = "panel_null"
LAYOUT_SEED = 146020261119
PANEL_KEY = 11460003000000
PANEL_SEARCH = 1460004000
NULL_SEED = 1460005000
ROOT_BIN = WORK / "root_export"
FAMILY_FILE = LF_OUT / "FAMILY.json"
SCRIPTS = ("ld1460_common", "ld1460_replay", "ld1460_build", "ld1460_clause",
           "ld1460_grade", "ld1460_run")


def asset_paths(packet, target):
    parsed = parse_packet(packet)
    lines = packet.read_text().splitlines()
    language = parsed["language"]
    lines[-6] = str((ASSETS / f"lm_{language}.bin").relative_to(ROOT))
    lines[-3] = str((ASSETS / f"S_{language}.bin").relative_to(ROOT))
    target.write_text("\n".join(lines) + "\n")


def build_root():
    archived = load(RS_OUT / "STAGE1.json")["clamped"]["build"]
    source = RS / "root_export.cpp"
    verify_pin(archived["source"], source)
    verify_pin(archived["binary"])
    original = source.read_text()
    replacements = (
        ("void read(string path){", "void read(string path, const char* reader_path){"),
        ("  int edges,obs;", """  if(reader_path){
   ifstream layout(reader_path);
   set<int> sites;
   for(int& site:readers)
    if(!(layout>>site)||site<0||site>=n||!sites.insert(site).second)
     throw runtime_error("invalid supplied reader sites");
   string extra;
   if(readers[0]!=0||sites.count(n-1)||(layout>>extra))
    throw runtime_error("invalid normalized reader layout");
  }
  int edges,obs;"""),
        ("if(argc==4){", "if(argc>=4){"),
        ("s.read(argv[1]);", "s.read(argv[1], argc==5 ? argv[4] : nullptr);"),
        ("if(argc!=3&&argc!=4)return 2;", "if(argc<3||argc>5)return 2;"),
    )
    for old, new in replacements:
        assert original.count(old) == 1
        original = original.replace(old, new)
    modified = WORK / "root_export.cpp"
    modified.write_text(original)
    build = check_child(guard.child(["clang++", "-O3", "-std=c++17",
                                     "-Wno-deprecated-declarations", "-I", ROOT / "scripts",
                                     modified, "-o", ROOT_BIN], WORK / "build_root", 90))
    replay = WORK / "root_parity"
    replay.mkdir(exist_ok=True)
    packet, sites, result = [replay / f for f in ("input.txt", "readers.txt", "root.json")]
    prepare_root(RS / "runtime/en0.txt", READERS, packet)
    assert packet.read_bytes() == (RS / "en0.root-input.txt").read_bytes()
    sites.write_text(" ".join(map(str, READERS)) + "\n")
    outcome = check_child(guard.child([ROOT_BIN, packet, result, "root", sites], replay, 35))
    expected, actual = load(RS / "en0.root.json"), load(result)
    assert actual["status"] == expected["status"] == "ROOT_COMPLETE"
    assert actual["root_domains"] == expected["root_domains"]
    return dict(source=pin(modified), input_source=pin(source), binary=pin(ROOT_BIN),
                build=build, floor_root_parity=dict(child=outcome, output=pin(result)))


def endpoint_counts(layouts):
    """Exact class counts for every unforced row under uniform legal endpoints."""
    counts = Counter()
    n = 29
    for u, v, w in combinations(range(n), 3):
        for values in ((v, w, u), (w, u, v)):
            m = dict(zip((u, v, w), values, strict=True))
            for readers in layouts:
                key = tuple(readers)
                counts[key, "3_cycle"] += sum((m.get(r, r) + 1) % n not in readers for r in readers)
    # Count legal rows by how many preceding sites land in the holes. The
    # same count applies to all letters pooled, then row zero is removed.
    for u, v, w, z in combinations(range(n), 4):
        for pairs in (((u, v), (w, z)), ((u, w), (v, z)), ((u, z), (v, w))):
            m = {a: b for a, b in (*pairs, *((b, a) for a, b in pairs))}
            for readers in layouts:
                key = tuple(readers)
                counts[key, "double_swap"] += sum((m.get(r, r) + 1) % n not in readers for r in readers)
    # For any one unforced letter its source r_x-1 is either a hole or a
    # reader. Legality is determined only by that slot's inverse image.
    # For each class, endpoint-count symmetry gives identical totals for all
    # pairs of distinct sites. If the source is a hole, count endpoints fixing
    # it as well; if the source is a reader, only endpoints moving it count.
    result = {}
    for readers in layouts:
        by_source = Counter("hole" if (r - 1) % n not in readers else "reader" for r in readers[1:])
        table = {}
        for category in ("hole", "reader"):
            options = {"identity": int(category == "hole")}
            for name, support, total in (("3_cycle", 3, 2 * 3654), ("double_swap", 4, 3 * 23751)):
                moved_to_one = total * support // (n * (n - 1))
                fixed = total * (n - support) // n
                options[name] = (fixed + moved_to_one if category == "hole" else 2 * moved_to_one)
            table[category] = dict(letters=by_source[category], legal_endpoints=options,
                                   probability={k: v / sum(options.values()) for k, v in options.items()})
        direct = {name: counts[tuple(readers), name] for name in ("3_cycle", "double_swap")}
        for name, support, total in (("3_cycle", 3, 7308), ("double_swap", 4, 71253)):
            and_row_zero = total * (n - support) // n + total * support // (n * (n - 1))
            assert direct[name] == and_row_zero + sum(row["letters"] * row["legal_endpoints"][name]
                                                       for row in table.values())
        result[tuple(readers)] = table
    return result


def setup_cases():
    historical = load(FG_OUT / "GENERATION_FREEZE.json")
    lf_stage = load(LF_OUT / "STAGE1.json")["replants"]
    source_fn = "scripts/tq1283_common.py"
    gate_pin = next(item for item in historical["source_model_pins"] if item["path"] == source_fn)
    vote = load(ROOT / "results/readvote_1454_20261119/PROTOCOL.json")
    replant_pin = next(item for item in vote["pins"] if item["path"] == source_fn)
    assert gate_pin == replant_pin
    verify_pin(gate_pin)
    layouts = load(FAMILY_FILE)["29"]
    assert layouts == [dict(row, readers=list(row["readers"])) for row in family(29, 27)]
    choices = [row for row in layouts if row["row_zero_legal"] and row["id"] != "floor-00"]
    assert len(choices) == 5
    by_id = {row["id"]: row["readers"] for row in layouts}
    panel_rng = random.Random(LAYOUT_SEED)
    panel_layouts = panel_rng.choices(choices, k=4)
    cases = {}
    seeds = {row["case"]: row for row in historical["cases"] if row["case"] in OPENED}
    lf_pins = load(LF_OUT / "STAGE0_PINS.json")["inputs"]

    def file_pair(case, opened, layout, key_seed, search_seed, kind, reused=None):
        readers = by_id[layout]
        scope = make_context(readers)
        packet_path, answer_path = PACKETS / f"{case}.txt", ANSWERS / f"{case}.json"
        key, tries = scope["keygen"](key_seed, 29)
        plaintext = load(LF / "answers" / f"{opened}.json")["plaintext"]
        ct = scope["encrypt"](plaintext, key, 29)
        assert scope["decrypt"](ct, key, 29) == plaintext
        old = parse_packet(LF / "packets" / f"{opened}.txt")
        if reused:
            old_packet, old_answer = (verify_pin(item) for item in reused)
            copyfile(ROOT / old_packet["path"], packet_path)
            copyfile(ROOT / old_answer["path"], answer_path)
            answer, packed = load(answer_path), parse_packet(packet_path)
            assert all(answer[k] == key[k] for k in ("q", "T"))
            assert answer["row_rejections"] == tries and answer["plaintext"] == plaintext
            assert packed["ciphertext"] == [tuple(row) for row in ct]
            assert packed["seed"] == search_seed
        else:
            packed = serialize(packet_path, dict(old, ciphertext=ct), search_seed)
            answer = dict(key, plaintext=plaintext, readers=readers, row_rejections=tries,
                          key_seed=key_seed, source=opened)
            write(answer_path, answer)
        assert len(verify(dict(answer, readers=readers), packed, "clamped")) == 1027
        realized = Counter({0: "identity", 3: "3_cycle", 4: "double_swap"}[
            sum(i != x for i, x in enumerate(row))] for row in key["T"][1:])
        runtime = WORK / "runtime" / f"{case}.txt"
        asset_paths(packet_path, runtime)
        cases[case] = dict(kind=kind, source=opened, layout=layout, key_seed=key_seed,
                           search_seed=search_seed, input=pin(packet_path), runtime=pin(runtime),
                           answer=pin(answer_path), verified_messages=9,
                           realized={k: realized[k] for k in ("identity", "3_cycle", "double_swap")},
                           row_rejections=sum(tries) - len(tries))

    for index, opened in enumerate(DIAG):
        gate = seeds[opened]
        other = lf_stage[f"family_{opened}"]
        for column, key_seed, search_seed in (
            ("gate", gate["key_seed"], gate["search_seed"]),
            ("replant", SEEDS["key"][index], SEEDS["search"][index]),
        ):
            for placement, layout in (("floor", "floor-00"), ("family", other["layout"])):
                reuse = None
                if (placement, column) == ("floor", "gate"):
                    reuse = (lf_pins[opened]["packet"], lf_pins[opened]["answer"])
                if (placement, column) == ("family", "replant"):
                    reuse = other["files"]
                file_pair(f"{opened}_{placement}_{column}", opened, layout,
                          key_seed, search_seed, "factorial", reuse)
    for index, (opened, layout) in enumerate(zip(OPENED, panel_layouts, strict=True)):
        file_pair(f"panel_{opened}", opened, layout["id"], PANEL_KEY + index,
                  PANEL_SEARCH + index, "panel")
    parent_label = "panel_en0"
    parent = parse_packet(PACKETS / f"{parent_label}.txt")
    editable = dict(parent, ciphertext=[list(row) for row in parent["ciphertext"]],
                    crib=[[None if x < 0 else x for x in row] for row in parent["crib"]])
    shuffled, attempts = match_null(editable, NULL_SEED)
    packet_path = PACKETS / f"{NULL}.txt"
    runtime = WORK / "runtime" / f"{NULL}.txt"
    audit_null(parent, serialize(packet_path, shuffled, PANEL_SEARCH + 4), NULL_SEED)
    asset_paths(packet_path, runtime)
    cases[NULL] = dict(kind="null", matched_to=parent_label, shuffle_seed=NULL_SEED,
                       attempts=attempts, input=pin(packet_path), runtime=pin(runtime))
    return cases, by_id, gate_pin


def main():
    setup()
    assert load(OUT / "STAGE0.json")["status"] == "PASS"
    guard.checkpoint("STAGE1_START")
    (WORK / "runtime").mkdir(exist_ok=True)
    root = build_root()
    cases, layouts, model_pin = setup_cases()
    distributions = endpoint_counts([layouts[name] for name in ("floor-00", "stride-01", "stride-15")])
    protocol = dict(scope="Opened synthetic practice; no Eye input and no fresh owner-gate credit.",
                    cases=cases, family=pin(FAMILY_FILE), root=root, sampler=model_pin,
                    sampler_rule="Both generators use the pinned endpoint sampler. Layout substitution changes only readers. Each seed is paired across layouts, with layout-specific rejection and resulting deck draws.",
                    sampler_distribution={name: distributions[tuple(layouts[name])]
                                          for name in ("floor-00", "stride-01", "stride-15")},
                    layout_seed=LAYOUT_SEED, layout_draw="Four uniform draws with replacement in FAMILY.json order, excluding floor-00 and identity-illegal layouts.",
                    known_prefixes=PREFIXES, native_seconds=CAP, max_children=2,
                    watchdog=dict(min_free_bytes=6<<30, rss_bytes=4<<30),
                    scoring=dict(rule="Frozen C1 from lf1458_grade.select", floor=-2.46, minimum_correct=1007,
                                 union_order="fg1412 then clause, encounter order within each; one record per distinct text",
                                 replay="Every retained candidate on all nine messages, and the planted key independently; differences certified by exact re-encryption.",
                                 success="At least three of four union selections reach 1007, and both engines plus union abstain on null with zero floor-clearing certificates."),
                    panel_priority=["panel_en0", "panel_en1", "panel_fi0", NULL,
                                    "panel_fi1 clause", "panel_fi1 fg"],
                    dependencies={name: version(name) for name in ("numpy", "python-sat")},
                    pins=[pin(ROOT/f"scripts/{name}.py") for name in (*SCRIPTS, "fg1412_sources",
                          "fg1389_run", "lf1458_run", "lf1458_family", "lf1458_refute", "cg1426_pool",
                          "sc1409_replay_io", "sc1409_replay_sat", "nm1399_run", "rv1454_common")])
    prop = load(LF_OUT / "STAGE0.json")["adapters"]["builds"][0]
    for key in ("source", "binary"):
        verify_pin(prop[key])
        protocol["pins"].append(prop[key])
    guard.checkpoint("STAGE1", status="FROZEN", cases=len(cases), cross_seed_pairing=True)
    write(OUT / "PROTOCOL.json", protocol)


if __name__ == "__main__":
    main()
