"""Re-plant opened synthetic texts with the pinned 1412 sampler and supplied readers."""
from collections import defaultdict, deque
from dataclasses import asdict, replace
from pathlib import Path
from random import Random

from cl1466_engine import LayoutCase
from cl1466_watch import WORK, Job, solo
from fg1389_run import match_null
from lb1394_common import PREFIXES
from lf1458_family import family, make_context
from nm1399_run import physical
from sc1409_replay_io import native_input, pin, read, verify, write

PLANTS = ("en0", "en1", "fi0", "fi1")
NULL = "null_en0"
CF = Path("results/clausefresh_1453_20261119")
GEN = Path("results/freshgate716c_1412_20261118/GENERATION_FREEZE.json")
STOCK_ROOT = Path("generated/cn1420/stock/root_export.cpp")
CLAMPED_ROOT = WORK / "root_export"


def seed_table():
    return {tag: dict(layout=14662026119 + i, key=11466003000000 + i,
                      search=1466004000 + i) for i, tag in enumerate(PLANTS)}


def bank():
    choices = [r for r in family(29, 27)
               if r["row_zero_legal"] and "floor-00" not in r["aliases"]]
    assert len({r["readers"] for r in choices}) == len(choices)
    return choices


def original_answer_pin(tag):
    return read(CF / "STAGE0.json")["packets"][tag]["answer_copy"]


def build_root():
    """Use the original root propagator with clamped coordinates at its parser."""
    path = WORK / "root_export.cpp"
    source = STOCK_ROOT.read_text()
    original_line = "readers.resize(a);for(int x=0;x<a;++x)readers[x]=(n==83&&a==27)?3*x:n*x/a;"
    adapter = """
  if(!reader_path.empty()){
   ifstream layout(reader_path);
   set<int> sites;
   for(int& site:readers){
    if(!(layout>>site)||site<0||site>=n||!sites.insert(site).second)
     throw runtime_error("invalid supplied reader layout");
   }
   string extra;
   if(readers[0]!=0||(layout>>extra))
    throw runtime_error("invalid normalized reader layout");
  }"""
    replacements = (
        (" vector<int> readers;", " vector<int> readers;\n string reader_path;"),
        (original_line, original_line + adapter),
        (" if(argc==4){", " if(argc==5)s.reader_path=argv[4];\n if(argc>=4){"),
        ("if(argc!=3&&argc!=4)return 2;", "if(argc<3||argc>5)return 2;"),
    )
    for old, new in replacements:
        assert source.count(old) == 1, old
        source = source.replace(old, new)
    path.write_text(source)
    obj = path.with_suffix(".o")
    compile_timing = solo(Job("compile_clamped_root", 90, lambda _: [
        "clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations",
        "-I", "scripts", "-c", path, "-o", obj,
    ]))
    link_timing = solo(Job("link_clamped_root", 30, lambda _: [
        "clang++", obj, "-o", CLAMPED_ROOT,
    ]))
    assert compile_timing["returncode"] == link_timing["returncode"] == 0
    return dict(source=pin(path), binary=pin(CLAMPED_ROOT), compile=compile_timing, link=link_timing)


def root_job(label, case, cap=90):
    known = [row[:next((i for i, x in enumerate(row) if x is None), len(row))]
             for row in case.crib]
    prefix = replace(case, crib=known,
                     ciphertext=[row[:len(k)] for row, k in zip(case.ciphertext, known, strict=True)])
    target, layout = (WORK / "inputs" / f"{label}.{ext}" for ext in ("root.txt", "readers.txt"))
    native_input(prefix, target, cap)
    layout.write_text(" ".join(map(str, case.readers)) + "\n")
    return Job(f"root_{label}", cap, lambda _: [
        CLAMPED_ROOT, target, root_path(label), "root", layout
    ])


def root_path(label):
    return WORK / "inputs" / f"{label}.root.json"


def packet_path(label):
    return WORK / "inputs" / f"{label}.json"


def generate(freeze):
    from cf1453_data import opened_case

    model = read(GEN)
    sampler = next(spec for spec in model["source_model_pins"]
                   if spec["path"] == "scripts/tq1283_common.py")
    verify(sampler)
    assert tuple(model["framing"]["known_prefixes"]) == PREFIXES and sum(PREFIXES) == 449
    layouts = bank()
    assert [r["id"] for r in layouts] == freeze["eligible_layouts"]
    result = {}
    for tag, seeds in freeze["seeds"].items():
        original = opened_case(tag)
        source = verify(freeze["source_answers"][tag])
        text = read(source["path"])["plaintext"]
        assert tuple(map(len, text)) == tuple(model["framing"]["lengths"])
        layout = Random(seeds["layout"]).choice(layouts)
        scope = make_context(layout["readers"])
        key, rejections = scope["keygen"](seeds["key"], 29)
        cipher = scope["encrypt"](text, key, 29)
        assert scope["decrypt"](cipher, key, 29) == text
        assert all(a != b for row in cipher for a, b in zip(row, row[1:]))
        crib = [row[:count] + [None] * (len(row) - count)
                for row, count in zip(text, PREFIXES, strict=True)]
        case = LayoutCase(29, 27, {}, {0: list(range(29))}, cipher, crib, original.lm,
                          original.source_model, list(layout["readers"]))
        answer = dict(key, plaintext=text)
        physical(case.packet(), answer, text, case.names, case.moves)
        path = WORK / "answers" / f"{tag}.json"
        write(path, answer)
        path.chmod(0o600)
        # JSON supplies the clamped readers. The native root serializer only
        # consumes known, reset-anchored text and the same reader coordinates.
        write(packet_path(tag), encode_case(case))
        result[tag] = dict(layout=layout["id"], seeds=seeds, row_rejections=rejections,
                           packet=pin(packet_path(tag)), answer=pin(path),
                           known_key_roundtrip_messages=9)
        if tag == "en0":
            null_packet, attempts = match_null(case.packet(), freeze["null_seed"])
            null = replace(case, ciphertext=null_packet["ciphertext"])
            replay, repeat_attempts = match_null(case.packet(), freeze["null_seed"])
            assert replay["ciphertext"] == null.ciphertext and attempts == repeat_attempts
            # Prove the null matches the legal source's prefixes and is an
            # invertible shuffle of each hidden glyph multiset.
            for before, after, length in zip(case.ciphertext, null.ciphertext, PREFIXES, strict=True):
                assert before[:length] == after[:length] and before[length:] != after[length:]
                positions = defaultdict(deque)
                for i, glyph in enumerate(before[length:]):
                    positions[glyph].append(i)
                order = [positions[glyph].popleft() for glyph in after[length:]]
                assert sorted(order) == list(range(len(before) - length))
                recovered = [None] * len(order)
                for i, original_i in enumerate(order):
                    recovered[original_i] = after[length + i]
                assert recovered == before[length:]
                assert all(x != y for x, y in zip(after, after[1:]))
            write(packet_path(NULL), encode_case(null))
            result[NULL] = dict(layout=layout["id"], packet=pin(packet_path(NULL)),
                                attempts=attempts, shuffle_replay_messages=9,
                                parent_known_key_roundtrip_messages=9)
    return result


def encode_case(case):
    return asdict(case) | {"moves": [[x, row] for x, row in case.moves.items()],
                          "names": list(case.names.items())}
