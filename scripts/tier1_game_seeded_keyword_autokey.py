"""Literal CRC-seeded game-sampler alphabet trials for ciphertext-autokey83.

Python stdlib only. No statistical screen, unknown-key solver, corpus score or
downloaded-source execution. The October sampler identity and CRC seed recipe
are unverified experimental assumptions. Complete82 validity is not evidence.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter, defaultdict
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import re
import time
import unicodedata
import zlib

ROOT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
WORK = Path(__file__).resolve().parents[1]
OUT = WORK / "results/tier1_game_seeded_keyword_autokey_20261010"
PACKET = ROOT / "results/tier1_keyword_autokey_20261010/generated/KEYS.json"
PACKET_SHA = "40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835"
PACKET_BYTES = 765762
P, A, SCALE = 2147483647, 16807, 4.656612875e-10
ALPHABET30 = "ABCDEFGHIJKLMNOPQRSTUVWXYZ ÅÄÖ"
PALETTE30 = tuple(range(1, 16)) + tuple(range(68, 83))
INVENTORY82 = " ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789ÅÄÖåäö.,:;!?'-\"()/="
CANON82 = "".join(sorted(INVENTORY82))
RECIPES = tuple(itertools.product(("ISO-HDLC", "BZIP2"), ("literal_NFC", "normalized_uppercase")))
MENU = tuple(itertools.product(range(4), (1, -1), ("full", "body16"), ("signed30", "complete82"), ("base", "keyword_mixed")))
EN_WORDS = ("THE", "AND", "THAT", "THIS", "WITH", "FROM", "HAVE", "YOU", "NOT", "FOR")
FI_WORDS = ("JA", "ON", "EI", "SE", "ETTÄ", "OLI", "OLE", "KUN", "NIIN", "MITÄ")
EN_BIGRAMS = ("TH", "HE", "IN", "ER", "AN", "RE", "ON", "AT", "EN", "ND")
FI_BIGRAMS = ("EN", "IN", "TA", "TI", "ST", "AA", "EE", "SS", "LL", "TT")
WORDS = set(EN_WORDS + FI_WORDS)
BIGRAMS = set(EN_BIGRAMS + FI_BIGRAMS)
WORD_RE = re.compile(r"[A-ZÅÄÖ]+")
FAMILY = "one-key CRC-seeded game-FY conjugated ciphertext-autokey83"
READ_ALLOWLIST = (
    "AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "notes/DEV_STATEMENTS.md", "data/research-map.json",
    "data/derived/messages.json", "scripts/tier1_engine_rng.py", "scripts/tier1_rng_rejection.py",
    "results/tier1_engine_rng_20261010/INPUTS.json", "results/tier1_engine_rng_20261010/RESULT.json",
    "results/tier1_rng_rejection_20261010/INPUTS.json", "results/tier1_rng_rejection_20261010/RESULT.json",
    "scripts/tier1_signed_keyword_autokey.py", "scripts/tier1_keyword_autokey.py",
    "results/tier1_hash_dictionary_20261010/INPUTS.json", "scripts/tier1_hash_dictionary.py",
    "results/tier1_keyword_autokey_20261010/generated/KEYS.json",
)
REGENERATE = f'python scripts/tier1_game_seeded_keyword_autokey.py --run --keys "{PACKET}"'


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def receipt(path: Path) -> dict:
    data = path.read_bytes()
    return {"path": str(path), "bytes": len(data), "sha256": sha(data)}


def write(path: Path, obj) -> None:
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def guarded_defs(relative: str, names: tuple[str, ...], namespace: dict | None = None) -> dict:
    """Compile only exact project helper definitions; no module mains/imports."""
    tree = ast.parse((ROOT / relative).read_text(encoding="utf-8"))
    selected = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    assert {node.name for node in selected} == set(names)
    ns = dict(namespace or {})
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(ROOT / relative), "exec"), ns)
    return ns


def crc_bzip2(data: bytes) -> int:
    c = 0xFFFFFFFF
    for b in data:
        c ^= b << 24
        for _ in range(8):
            c = ((c << 1) ^ (0x04C11DB7 if c & 0x80000000 else 0)) & 0xFFFFFFFF
    return c ^ 0xFFFFFFFF


def seed_recipe(entry: dict, recipe_index: int) -> dict:
    variant, spelling = RECIPES[recipe_index]
    text = unicodedata.normalize("NFC", entry["literal"]) if spelling == "literal_NFC" else entry["normalized"]
    value = (zlib.crc32(text.encode("utf-8")) & 0xFFFFFFFF) if variant == "ISO-HDLC" else crc_bzip2(text.encode("utf-8"))
    return {"recipe_index": recipe_index, "crc_variant": variant, "spelling": spelling,
            "crc_unsigned": value, "seed": 1 + value % (P - 1)}


def draw(state: int, bins: int) -> int:
    # Preserve pinned source association and binary64 arithmetic exactly.
    return -int(float(bins) * (float(state) * -SCALE))


def shuffled_alphabet(seed: int) -> tuple[int, ...]:
    assert 1 <= seed < P
    sigma = list(range(83))
    state = seed
    for i in range(82, 0, -1):
        state = (A * state) % P
        j = draw(state, i + 1)
        assert 0 <= j <= i
        sigma[i], sigma[j] = sigma[j], sigma[i]
    assert len(set(sigma)) == 83 and sorted(sigma) == list(range(83))
    return tuple(sigma)


def invert(sigma) -> list[int]:
    ranks = [0] * 83
    for index, value in enumerate(sigma):
        ranks[value] = index
    return ranks


def decrypt(ciphertext, ranks, sign: int) -> list[int]:
    last = 0
    out = []
    for c in ciphertext:
        now = ranks[c]
        out.append((sign * (now - last)) % 83)
        last = now
    return out


def encrypt(plaintext, sigma, sign: int) -> list[int]:
    last = 0
    out = []
    for value in plaintext:
        last = (last + sign * value) % 83
        out.append(sigma[last])
    return out


def literal_order(normalized: str, inventory: str, kind: str) -> str:
    base = ALPHABET30 if inventory == "signed30" else CANON82
    if kind == "base":
        return base
    assert kind == "keyword_mixed"
    front = "".join(dict.fromkeys(ch for ch in normalized if ch in base))
    return front + "".join(ch for ch in base if ch not in front)


def display_table(normalized: str, inventory: str, kind: str) -> tuple[str, ...]:
    order = literal_order(normalized, inventory, kind)
    palette = PALETTE30 if inventory == "signed30" else range(1, 83)
    table = ["\uFFFD"] * 83
    for value, character in zip(palette, order):
        table[value] = character
    return tuple(table)


def inspect_probe(text: str) -> dict:
    """Fixed display selection only; never a language/significance verdict."""
    upper = text.upper()
    tokens = WORD_RE.findall(upper)
    word_hits = Counter(token for token in tokens if token in WORDS)
    bigram_hits = Counter(upper[i:i + 2] for i in range(len(upper) - 1) if upper[i:i + 2] in BIGRAMS)
    return {"whole_common_word_hits": sum(word_hits.values()), "adjacent_bigram_hits": sum(bigram_hits.values()),
            "matched_words": dict(sorted(word_hits.items()))}


def describe_output(plaintext, table) -> tuple[str, dict]:
    text = "".join(table[v] for v in plaintext)
    invalid = text.count("\uFFFD")
    runs = text.split("\uFFFD")
    longest = max(map(len, runs))
    return text, {"slots": len(plaintext), "invalid_UNKNOWN": invalid, "zero_residues": plaintext.count(0),
                  "all_valid": invalid == 0, "longest_valid_run": longest, **inspect_probe(text)}


def verify_packet(path: Path) -> tuple[dict, bytes]:
    if str(path.resolve()).casefold() not in {str(p.resolve()).casefold() for p in (PACKET, OUT / "generated/KEYS.json")}:
        raise ValueError("Only the exact authorized root packet or owned identical cache may be read")
    data = path.read_bytes()
    assert len(data) == PACKET_BYTES and sha(data) == PACKET_SHA
    packet = json.loads(data)
    assert packet["unique_normalized_keys"] == len(packet["keys"]) == 1176
    assert len({key["normalized"] for key in packet["keys"]}) == 1176
    for key in packet["keys"]:
        assert sha(key["normalized"].encode("utf-8")) == key["normalization_sha256"]
    return packet, data


def fixtures(packet: dict) -> dict:
    assert len(ALPHABET30) == len(set(ALPHABET30)) == len(PALETTE30) == 30
    assert len(INVENTORY82) == len(set(INVENTORY82)) == len(CANON82) == 82
    assert zlib.crc32(b"123456789") == 0xCBF43926
    assert crc_bzip2(b"123456789") == 0xFC891918
    assert crc_bzip2(b"") == zlib.crc32(b"") == 0
    engine = guarded_defs("scripts/tier1_engine_rng.py", ("game_draw",), {"SCALE": SCALE})
    rejection = guarded_defs("scripts/tier1_rng_rejection.py", ("draw",), {"P": P, "SCALE": SCALE})
    original = guarded_defs("scripts/tier1_keyword_autokey.py", ("invert", "decrypt", "encrypt"))
    signed = guarded_defs("scripts/tier1_signed_keyword_autokey.py", ("letter_order",), {"INVENTORY": ALPHABET30})
    existing_crc = guarded_defs("scripts/tier1_hash_dictionary.py", ("table", "crc"), {"MASK": 0xFFFFFFFF, "zlib": zlib})
    existing_crc["TABLES"] = {(0x04C11DB7, False): existing_crc["table"](0x04C11DB7, False)}
    param = ("BZIP2", 0x04C11DB7, 0xFFFFFFFF, False, 0xFFFFFFFF, 0xFC891918)
    crc_checks = 0
    for entry in packet["keys"]:
        for spelling in (unicodedata.normalize("NFC", entry["literal"]), entry["normalized"]):
            data = spelling.encode("utf-8")
            assert crc_bzip2(data) == existing_crc["crc"](data, param)
            crc_checks += 1
    states = [1, 2, 16807, P // 2, P - 2, P - 1]
    s = 1
    for _ in range(512):
        s = (A * s) % P
        states.append(s)
    draw_checks = 0
    for s in states:
        assert draw(s, 83) == engine["game_draw"](s)
        for bins in range(1, 84):
            assert draw(s, bins) == rejection["draw"](s, bins)
            assert 0 <= draw(s, bins) < bins
            draw_checks += 1
    roundtrip_checks = bijections = 0
    for entry in packet["keys"][:8]:
        normalized = entry["normalized"]
        assert literal_order(normalized, "signed30", "base") == signed["letter_order"](normalized, "alphabetic")
        assert literal_order(normalized, "signed30", "keyword_mixed") == signed["letter_order"](normalized, "keyword_mixed")
        for recipe_index in range(4):
            seeded = seed_recipe(entry, recipe_index)
            sigma = shuffled_alphabet(seeded["seed"])
            ranks = invert(sigma)
            assert ranks == original["invert"](sigma)
            assert shuffled_alphabet(seeded["seed"]) == sigma
            # Independent literal FY trace checks advance-before-draw order.
            oracle = list(range(83)); state = seeded["seed"]
            for i in reversed(range(1, 83)):
                state = (16807 * state) % 2147483647
                j = rejection["draw"](state, i + 1)
                oracle[i], oracle[j] = oracle[j], oracle[i]
            assert tuple(oracle) == sigma
            bijections += 1
            for inventory, order_kind, sign in itertools.product(("signed30", "complete82"), ("base", "keyword_mixed"), (1, -1)):
                table = display_table(normalized, inventory, order_kind)
                encode_map = {ch: i for i, ch in enumerate(table) if ch != "\uFFFD"}
                text = "THE AND THIS ON EI OLE TÄMÄ" if inventory == "signed30" else "The and this: on ei ole tämä! ÅÄÖ åäö 0123456789?"
                plain = [encode_map[ch] for ch in text]
                cipher = encrypt(plain, sigma, sign)
                assert decrypt(cipher, ranks, sign) == plain
                assert original["encrypt"](plain, sigma, 0, sign) == cipher
                assert original["decrypt"](cipher, ranks, 0, sign) == plain
                assert describe_output(plain, table)[0] == text
                assert all(x != y for x, y in zip(cipher, cipher[1:]))
                assert encrypt(plain, sigma, sign) == cipher
                assert [decrypt(cipher, ranks, sign) for _ in range(2)] == [plain, plain]
                for raw in ([0, 16, 67, 82], [1] * 83, [1, 1, 82]):
                    test = encrypt(raw, sigma, sign)
                    assert decrypt(test, ranks, sign) == raw
                    assert encrypt(decrypt(test, ranks, sign), sigma, sign) == test
                aba = encrypt([1, 1, 82], sigma, sign)
                assert aba[0] == aba[2] and aba[0] != aba[1]
                assert set(encrypt([1] * 83, sigma, sign)) == set(range(83))
                assert decrypt([], ranks, sign) == encrypt([], sigma, sign) == []
                assert len(decrypt(cipher[16:], ranks, sign)) == len(cipher) - 16
                roundtrip_checks += 1
    assert inspect_probe("The, and! EI on; ETTÄ.") == {"whole_common_word_hits": 5, "adjacent_bigram_hits": 6,
                                                         "matched_words": {"AND": 1, "EI": 1, "ETTÄ": 1, "ON": 1, "THE": 1}}
    assert inspect_probe("T\uFFFDHE") == {"whole_common_word_hits": 0, "adjacent_bigram_hits": 1, "matched_words": {}}
    return {"status": "PASS", "performed_before_Eye_read": True, "ISO_HDLC_BZIP2_known_vectors": True,
            "independent_existing_CRC_agreements": crc_checks, "pinned_sampler_range_agreements": draw_checks,
            "FY_bijection_advance_then_draw_oracles": bijections, "inventory_roundtrip_reset_checks": roundtrip_checks,
            "existing_signed_letter_and_autokey_helper_agreements": True, "nonzero_no_adjacent_repeats_and_ABA": True,
            "all83_numeric_reach_and_reserved_ID_updates": True, "probe_unknown_boundary_checks": True,
            "not_unknown_key_recovery_or_blinding": True}


def duplicate_check() -> dict:
    terms = ("game-seeded", "seeded keyword", "sampler-derived", "crc-seeded", "keyword alphabets")
    matches = {}
    for rel in ("notes/IDEAS.md", "data/research-map.json", "notes/DEV_STATEMENTS.md"):
        matches[rel] = [{"line": i, "text": line[:1200]} for i, line in enumerate((ROOT / rel).read_text(encoding="utf-8").splitlines(), 1)
                        if any(term in line.lower() for term in terms)]
    return {"matches": matches, "conclusion": "New sampler-derived literal-key alphabet menu; prior signed keyword orders and literal RNG output/rejection tests use different models."}


def bound_keep(items: list, record: dict, cap: int) -> None:
    items.append(record)
    items.sort(key=lambda rec: (rec["probe_words"], rec["probe_bigrams"], -rec["case_id"]), reverse=True)
    del items[cap:]


def key_row_coverage(text: str, assessment: dict | None = None) -> dict:
    """Map saved inspected case IDs to keys without evaluating new transcripts."""
    inspected = {f"K{case_id // 64 + 1:04d}" for case_id in (assessment or {}).get("case_ids", [])}
    rows = {}
    for line in text.splitlines():
        if not line.startswith("| GAME-FY-CRC-AUTOKEY83 |"):
            continue
        cells = line.split("|")
        key_id = re.search(r"\((K\d{4})\)$", cells[2].strip()).group(1)
        counts = [int(re.match(r"\s*(\d+)/288;", cells[column]).group(1)) for column in (5, 6)]
        assert key_id not in rows
        rows[key_id] = counts
    assert inspected <= rows.keys()
    # Use the stricter condition: no all-valid message in any setting. A key
    # with merely no all-valid nine-message setting is still not excluded.
    invalid = {key_id for key_id, counts in rows.items() if not any(counts)}
    return {"total_distinct_keys": len(rows), "inspected_distinct_keys": len(inspected),
            "uninspected_distinct_keys": len(rows) - len(inspected),
            "inspected_key_ids": sorted(inspected), "all_settings_invalid_key_ids": sorted(invalid),
            "NOTHING_key_rows": len(inspected | invalid),
            "UNCLEAR_computed_uninspected_key_rows": len(rows.keys() - inspected - invalid),
            "policy": "NOTHING only for a key with at least one recorded inspected transcript, or no all-valid message in any setting; otherwise UNCLEAR: computed, not selected for full inspection. No exclusion of an uninspected key."}


def finalized_table(text: str, assessment: dict | None = None) -> str:
    """Presentation of recorded inspection coverage, never an automatic score."""
    coverage = key_row_coverage(text, assessment)
    inspected = set(coverage["inspected_key_ids"])
    invalid = set(coverage["all_settings_invalid_key_ids"])
    lines = []
    for line in text.splitlines():
        if line.startswith("| GAME-FY-CRC-AUTOKEY83 |"):
            cells = line.split("|")
            key_id = re.search(r"\((K\d{4})\)$", cells[2].strip()).group(1)
            if key_id in inspected:
                status = "NOTHING (bounded inspection)"
            elif key_id in invalid:
                status = "NOTHING (all settings invalid)"
            else:
                status = "UNCLEAR: computed, not selected for full inspection"
            cells[8] = f" {status} "
            line = "|".join(cells)
        lines.append(line)
    paragraphs = "\n".join(lines).split("\n\n")
    title = paragraphs[0]
    rest = "\n\n".join(p for p in paragraphs[1:] if not p.startswith(
        ("Final recorded manual assessment:", "Distinct-key inspection coverage:")))
    heading = (f"Distinct-key inspection coverage: **{coverage['inspected_distinct_keys']} inspected**, "
               f"**{coverage['uninspected_distinct_keys']} uninspected** of {coverage['total_distinct_keys']}. "
               f"Per-key rows: {coverage['NOTHING_key_rows']} NOTHING, "
               f"{coverage['UNCLEAR_computed_uninspected_key_rows']} UNCLEAR. "
               "An uninspected key is not excluded.")
    manual = ("Final recorded manual assessment: **NOTHING**. " + assessment["summary"] + "\n\n") if assessment else ""
    return title + "\n\n" + manual + heading + "\n\n" + rest


def run(packet_path: Path) -> None:
    start = time.perf_counter()
    previous_assessment = None
    if (OUT / "RESULT.json").exists():
        previous_assessment = json.loads((OUT / "RESULT.json").read_bytes()).get("manual_inspection")
    dupe = duplicate_check()
    packet, packet_bytes = verify_packet(packet_path)
    checks = fixtures(packet)
    OUT.mkdir(parents=True, exist_ok=True)
    gen = OUT / "generated"; gen.mkdir(exist_ok=True)
    (gen / "KEYS.json").write_bytes(packet_bytes)
    seed_rows = []
    collision_buckets = defaultdict(list)
    for entry in packet["keys"]:
        entries = []
        for recipe_index in range(4):
            spec = seed_recipe(entry, recipe_index)
            entries.append(spec)
            collision_buckets[spec["seed"]].append({"key_id": entry["id"], "recipe_index": recipe_index})
        seed_rows.append({"key_id": entry["id"], "literal": entry["literal"], "recipes": entries})
    collisions = [{"seed": seed, "entries": entries, "distinct_literal_keys": len({item["key_id"] for item in entries})}
                  for seed, entries in sorted(collision_buckets.items()) if len(entries) > 1]
    write(gen / "SEEDS_AND_COLLISIONS.json", {"seed_rows": seed_rows, "collision_groups": collisions,
                                               "no_rows_or_settings_deduplicated": True})
    inputs = {
        "date": "2026-10-10", "schema": "Eye_game_seeded_keyword_autokey_inputs_v1",
        "owned_paths": ["scripts/tier1_game_seeded_keyword_autokey.py", "results/tier1_game_seeded_keyword_autokey_20261010/**"],
        "read_allowlist": [str(ROOT / rel) for rel in READ_ALLOWLIST], "keyword_packet": receipt(packet_path),
        "source_receipts": [receipt(ROOT / rel) for rel in READ_ALLOWLIST if rel != "data/derived/messages.json"],
        "duplicate_check": dupe, "implementation_checks": checks,
        "method_declared_before_Eyes": {
            "family": FAMILY, "keys": 1176, "recipes": RECIPES,
            "seed": "1+(unsignedCRC mod2147483646), literal_NFC preserves case/whitespace; normalized_uppercase is unchanged packet spelling. UTF8, no CRC byte swap.",
            "alphabet": "Fisher-Yates initial labels0..82, descending i82..1. Advance state=(16807*state)%2147483647, then j=-trunc(binary64(i+1)*(binary64(state)*-4.656612875e-10)); swap positions i,j.",
            "October_sampler_identity": "UNVERIFIED; pinned community convention reused, not an October-author assertion.",
            "CRC_to_seed_author_constraint": "UNVERIFIED experimental key recipe.",
            "autokey": "r_i=rank_sigma(c_i); d_i=sign*(r_i-r_(i-1)) mod83; r_-1=0. Re-encrypt r_i=r_(i-1)+sign*d_i mod83, c_i=sigma[r_i].",
            "signed30": {"palette": PALETTE30, "base_order": ALPHABET30, "other_order": "unique allowed normalized-key characters then remaining base characters"},
            "complete82": {"palette": "1..82;0UNKNOWN", "inventory": INVENTORY82, "base_order": CANON82,
                           "other_order": "unique allowed normalized-key characters then remaining Unicode-sorted base characters"},
            "signs": [1, -1], "frames": ["full", "body16"], "directions": ["forward"], "primer_rank": 0,
            "reset": "Independent per message and frame; no joining, reversal or omitted invalid positions.",
            "settings_per_key": 64, "menu_order": "recipe,sign,frame,inventory,letter_order", "expected_cases": 75264,
            "success": "Substantive coherent English/Finnish under one supplied key/shared rule, preserving all positions and verified exact re-encryption.",
            "diagnostic_probe": {"EN_words": EN_WORDS, "FI_words": FI_WORDS, "EN_bigrams": EN_BIGRAMS, "FI_bigrams": FI_BIGRAMS,
                                 "whole_word_tokenization": "Uppercase copy for probe only, maximal runs of A-Z/ÅÄÖ; original transcript case/punctuation/UNKNOWN unchanged.",
                                 "ranking": "combined exact whole-common-word count, then adjacent-bigram count, then lowest case ID",
                                 "bounded_transcripts": "Global top12 + top2 per each of eight starter keys, deduplicated only by case ID; all nine full outputs retained.",
                                 "warning": "Display selection only; no null/p-value/corpus model. All-valid complete82 outputs, chance words and bigrams do not supply SIGNAL."},
        },
        "packet_source_scope": packet["source_scope"], "packet_source_archive_provenance_not_read": packet["source_archive"],
        "sampler_source_pin_from_existing_receipts": {"commit": "5fc3513393dea45efabf33e57b1a61d03e6a02b8", "rng_rs_sha256": "e2893000357634a069b09d9f03489193e6910ff2d0fbdf739072189dc3fe03c5"},
        "regenerate": REGENERATE, "dependencies": "Python3 standard library only; pinned root-input files listed above", "random_seeds": [],
    }
    write(OUT / "INPUTS.json", inputs)
    # First access to actual Eye values in this task, after fixtures/declaration.
    eye_bytes = (ROOT / "data/derived/messages.json").read_bytes()
    eye = json.loads(eye_bytes)["messages"]
    names = list(eye)
    assert names == ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
    full = [msg["values"] for msg in eye.values()]
    assert all(len(seq) > 16 and all(isinstance(v, int) and 0 <= v < 83 for v in seq) for seq in full)
    frames = {"full": full, "body16": [seq[16:] for seq in full]}
    inputs["Eye_receipt"] = {"path": str(ROOT / "data/derived/messages.json"), "bytes": len(eye_bytes), "sha256": sha(eye_bytes),
                             "names": names, "full_lengths": list(map(len, full)), "body16_lengths": list(map(len, frames["body16"]))}
    write(OUT / "INPUTS.json", inputs)
    cases = message_cases = core_reencryptions = 0
    totals = {inventory: Counter() for inventory in ("signed30", "complete82")}
    by_setting = [Counter() for _ in MENU]
    top = []
    starter_top = {entry["id"]: [] for entry in packet["keys"][:8]}
    md = ["# Literal game-seeded keyword autokey Tier 1 rows\n\n",
          "One literal family/key row; one independently supplied keyword. All64 cases per key are retained as counts in ignored [CASES.jsonl.gz](generated/CASES.jsonl.gz). Bounded complete nine-message transcripts are in [TRANSCRIPTS.json](generated/TRANSCRIPTS.json), selected by the predeclared diagnostic probe only. Seed collisions are retained without deduplicating rows. Complete82 validity is imposed by the inventory and no-adjacent-repeat constraint, and supplies no SIGNAL.\n\n",
          "Case order: four recipes (ISO literal,ISO normalized,BZIP2 literal,BZIP2 normalized) × sign(+1,-1) × full/body16 × signed30/complete82 × base/mixed. Primer rank0; forward reset per message.\n\n",
          "| FAMILY | literal KEY (ID) | independent keys | case IDs | signed30 all-valid message/nine cases | complete82 all-valid message/nine cases | best diagnostic word/bigram hits; case | result |\n",
          "|---|---|---:|---|---|---|---|---|\n"]
    case_path = gen / "CASES.jsonl.gz"
    with case_path.open("wb") as raw_out, gzip.GzipFile(filename="", mode="wb", fileobj=raw_out, mtime=0, compresslevel=6) as stream:
        for key_index, entry in enumerate(packet["keys"]):
            key_id = entry["id"]; normalized = entry["normalized"]
            sigma_cache = {r: shuffled_alphabet(seed_rows[key_index]["recipes"][r]["seed"]) for r in range(4)}
            rank_cache = {r: invert(sigma_cache[r]) for r in range(4)}
            plain_cache = {}
            for recipe_index, sign, frame in itertools.product(range(4), (1, -1), ("full", "body16")):
                plain_cache[recipe_index, sign, frame] = []
                for seq in frames[frame]:
                    plain = decrypt(seq, rank_cache[recipe_index], sign)
                    assert encrypt(plain, sigma_cache[recipe_index], sign) == seq
                    plain_cache[recipe_index, sign, frame].append(plain)
                    core_reencryptions += 1
            table_cache = {(inventory, order): display_table(normalized, inventory, order)
                           for inventory, order in itertools.product(("signed30", "complete82"), ("base", "keyword_mixed"))}
            pair_start = cases
            pair = {inventory: Counter() for inventory in totals}
            pair_best = None
            for setting_index, (recipe_index, sign, frame, inventory, order) in enumerate(MENU):
                spec = seed_rows[key_index]["recipes"][recipe_index]
                displayed = []
                stats_only = []
                total_slots = total_bad = word_hits = bigram_hits = valid_messages = 0
                max_run = 0
                for name, plain in zip(names, plain_cache[recipe_index, sign, frame]):
                    text, stats = describe_output(plain, table_cache[inventory, order])
                    msg = {"message": name, **stats, "exact_reencryption": True}
                    stats_only.append(msg)
                    displayed.append({**msg, "text_UNKNOWN_UFFFD": text})
                    total_slots += stats["slots"]; total_bad += stats["invalid_UNKNOWN"]
                    word_hits += stats["whole_common_word_hits"]; bigram_hits += stats["adjacent_bigram_hits"]
                    valid_messages += stats["all_valid"]; max_run = max(max_run, stats["longest_valid_run"])
                record = {"case_id": cases, "key_id": key_id, "setting_index": setting_index, **spec,
                          "sign": sign, "frame": frame, "inventory": inventory, "letter_order": order,
                          "primer_rank": 0, "slots": total_slots, "invalid_UNKNOWN": total_bad,
                          "all_valid_messages": valid_messages, "all_valid_nine": valid_messages == 9,
                          "longest_valid_run": max_run, "probe_words": word_hits, "probe_bigrams": bigram_hits,
                          "messages": stats_only}
                stream.write((json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8"))
                selection = {**record, "literal": entry["literal"], "normalized": normalized, "messages": displayed}
                bound_keep(top, selection, 12)
                if key_id in starter_top:
                    bound_keep(starter_top[key_id], selection, 2)
                if pair_best is None or (word_hits, bigram_hits, -cases) > (pair_best["probe_words"], pair_best["probe_bigrams"], -pair_best["case_id"]):
                    pair_best = record
                for bucket in (totals[inventory], pair[inventory], by_setting[setting_index]):
                    bucket["cases"] += 1; bucket["message_cases"] += 9; bucket["slots"] += total_slots
                    bucket["invalid_UNKNOWN"] += total_bad; bucket["all_valid_message_cases"] += valid_messages
                    bucket["all_valid_nine_cases"] += valid_messages == 9
                    bucket["max_valid_run"] = max(bucket["max_valid_run"], max_run)
                    bucket["max_probe_words"] = max(bucket["max_probe_words"], word_hits)
                cases += 1; message_cases += 9
            literal = json.dumps(entry["literal"], ensure_ascii=False).replace("|", "&#124;").replace("`", "&#96;")
            a, b = pair["signed30"], pair["complete82"]
            md.append(f"| GAME-FY-CRC-AUTOKEY83 | {literal} ({key_id}) | 1 | {pair_start}–{cases-1} | {a['all_valid_message_cases']}/288; {a['all_valid_nine_cases']}/32 | {b['all_valid_message_cases']}/288; {b['all_valid_nine_cases']}/32 | {pair_best['probe_words']}/{pair_best['probe_bigrams']}; {pair_best['case_id']} | UNCLEAR: computed, not selected for full inspection |\n")
            if (key_index + 1) % 294 == 0:
                print(json.dumps({"completed_keys": key_index + 1, "cases": cases, "seconds": time.perf_counter() - start}), flush=True)
    assert cases == 75264 and message_cases == 677376 and core_reencryptions == 169344
    selected = {rec["case_id"]: rec for rec in top}
    for values in starter_top.values():
        selected.update({rec["case_id"]: rec for rec in values})
    transcript_obj = {"selection_only_not_a_readability_claim": True, "global_top12_case_ids": [rec["case_id"] for rec in top],
                      "starter_top2_case_ids": {k: [rec["case_id"] for rec in values] for k, values in starter_top.items()},
                      "cases": sorted(selected.values(), key=lambda rec: rec["case_id"])}
    assert len(selected) <= 28
    write(gen / "TRANSCRIPTS.json", transcript_obj)
    (OUT / "KEY_TRIAL_ROWS.md").write_text(finalized_table("".join(md)), encoding="utf-8", newline="\n")
    setting_counts = [{"index": index, "recipe_index": spec[0], "sign": spec[1], "frame": spec[2],
                       "inventory": spec[3], "letter_order": spec[4], **dict(counts)}
                      for index, (spec, counts) in enumerate(zip(MENU, by_setting))]
    result = {
        "date": "2026-10-10", "schema": "Eye_game_seeded_keyword_autokey_result_v1",
        "status": "UNCLEAR_PENDING_MANUAL_TRANSCRIPT_INSPECTION",
        "numeric_line": f"1176 literal keys ×64 settings={cases} cases/{message_cases} message cases; signed30 all-valid messages {totals['signed30']['all_valid_message_cases']}, complete82 all-valid nine cases {totals['complete82']['all_valid_nine_cases']} (construction, not SIGNAL); {core_reencryptions} independent numerical-frame re-encryptions; {len(selected)} bounded nine-message transcripts.",
        "cases": cases, "literal_key_rows": 1176, "message_cases": message_cases,
        "inspected_distinct_keys": 0, "uninspected_distinct_keys": 1176,
        "key_row_coverage": key_row_coverage("".join(md)),
        "numerical_message_frame_reencryptions": core_reencryptions,
        "all_display_message_cases_covered_by_exact_reencryption": message_cases,
        "inventory_totals": {k: dict(v) for k, v in totals.items()}, "setting_counts": setting_counts,
        "seed_recipe_records": 4704, "seed_collision_groups": len(collisions),
        "seed_collision_groups_across_distinct_keys": sum(rec["distinct_literal_keys"] > 1 for rec in collisions),
        "unique_seeds": len(collision_buckets), "no_key_rows_or_cases_deduplicated": True,
        "diagnostic_selection_case_ids": sorted(selected), "implementation_checks": checks,
        "limitations": ["Sampler October identity and CRC-to-seed key derivation are unverified assumptions.",
                        "Only four seed recipes, primer0, two signs, canonical forward full/body16 and fixed inventories/orders are tested.",
                        "Complete82 maps every nonzero difference to a glyph; no adjacent ciphertext repeats forces nonzero internal differences. Therefore its validity is largely imposed, not language evidence.",
                        "All outputs retain every slot, including UNKNOWN; no case/punctuation filtering changes the transcripts.",
                        "The small generic word/bigram probe selects bounded inspection transcripts only. Short words/bigrams and all-valid output cannot establish a decryption.",
                        "No statistical null, p-value, language corpus, unknown-key optimizer or family exclusion claim.",
                        "All nine messages were already exposed; synthetic fixtures test implementation, not fresh blinded recovery."],
        "artifacts": {"script": receipt(Path(__file__)), "inputs": receipt(OUT / "INPUTS.json"),
                      "key_trial_rows": receipt(OUT / "KEY_TRIAL_ROWS.md"),
                      "generated": [receipt(path) for path in (gen / "KEYS.json", gen / "SEEDS_AND_COLLISIONS.json", case_path, gen / "TRANSCRIPTS.json")]},
        "regenerate": REGENERATE, "dependencies": "Python3 stdlib only; exact pinned root inputs in INPUTS.json", "random_seeds": [],
        "elapsed_seconds": time.perf_counter() - start,
    }
    # Regeneration may retain an already recorded human assessment only when
    # both deterministic bundles match its exact hashes. This performs no
    # new language judgment and leaves changed outputs pending inspection.
    if previous_assessment and previous_assessment.get("status") == "NOTHING":
        if (previous_assessment.get("transcript_sha256") == receipt(gen / "TRANSCRIPTS.json")["sha256"]
                and previous_assessment.get("case_counts_sha256") == receipt(case_path)["sha256"]):
            result["status"] = "NOTHING"
            result["numeric_line"] = "NOTHING: " + result["numeric_line"]
            result["manual_inspection"] = previous_assessment
            table_path = OUT / "KEY_TRIAL_ROWS.md"
            table_path.write_text(finalized_table(table_path.read_text(encoding="utf-8"), previous_assessment), encoding="utf-8", newline="\n")
            result["key_row_coverage"] = key_row_coverage(table_path.read_text(encoding="utf-8"), previous_assessment)
            result["inspected_distinct_keys"] = result["key_row_coverage"]["inspected_distinct_keys"]
            result["uninspected_distinct_keys"] = result["key_row_coverage"]["uninspected_distinct_keys"]
            result["artifacts"]["key_trial_rows"] = receipt(table_path)
    write(OUT / "RESULT.json", result)
    print(json.dumps({"status": result["status"], "numeric_line": result["numeric_line"], "seconds": result["elapsed_seconds"],
                      "RESULT": receipt(OUT / "RESULT.json"), "script": receipt(Path(__file__))}), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keys", type=Path, default=PACKET)
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--fixtures-only", action="store_true")
    args = parser.parse_args()
    if args.fixtures_only:
        packet, _ = verify_packet(args.keys)
        print(json.dumps(fixtures(packet), ensure_ascii=True))
    elif args.run:
        run(args.keys)
    else:
        parser.error("Choose --run or --fixtures-only")
