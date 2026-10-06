"""Independent actual audit for the frozen repeated-reset Aki source screen."""
from __future__ import annotations
import hashlib, json, re, time, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
INPUT_PATH = "scratch/luna_first_eight_input_v1.json"
INPUT_SHA = "f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa"
ROOT_PROTOCOL_PATH = "results/aki_repeated_reset_eye_v1/STARTED.json"
ROOT_PROTOCOL_SHA = "2d174fe1021b65ea5ed5dba502f36638ad3d3f0a8743febe20a9929093f53e92"
ROOT_DRIVER_PATH = "scripts/aki_repeated_reset_source.py"
ROOT_DRIVER_SHA = "1318f3e736b0d80df91b2dd4fcbafbcd8cc68ab966104a2a256fef7c1da6123b"
AKI_PATH = "scripts/aki_25cell_source_screen.py"
AKI_SHA = "cb791c618fc17bc35a1134bfdfac26b8cbe84d2b2529dbebb33d8ddf614fe7c5"
PRIOR_INDEPENDENT_PATH = "results/aki_25cell_independent_screen_v1/screen.py"
PRIOR_INDEPENDENT_SHA = "5b5b72812f86cfa17c518939f060c6c375d4e249d699b10a177aa8d115b11fee"
CONTROL_COMPLETION_PATH = "results/aki_repeated_reset_controls_v1/COMPLETION.json"
CONTROL_COMPLETION_SHA = "ffc10eacf94f737d55f069327e5a55b4c6290694be1901165817aa45cfff7f3e"
BODY_NAMES = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4"]
BODY_LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]
NORMALIZATIONS = ["letters_only", "letters_collapsed_space"]
LANGUAGES = ["english", "finnish"]
SOURCES = {
    "english": ("data/reference_texts/kalevala_english_pg5186.txt", "e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017"),
    "finnish": ("data/reference_texts/kalevala_finnish_pg7000.txt", "23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631"),
}
CAP = 5000
SECONDS = 60

def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()

# Direct old->new permutation application, independently transcribed from the
# pinned operation lists. The initial state tracks identities, not characters.
def operation(state, op):
    old = tuple(state)
    new = list(old)
    if op == 0:
        new[9], new[2], new[11], new[18] = old[2], old[11], old[18], old[9]
    elif op == 1:
        for i in range(1, 10): new[15 + i] = old[i - 1]
        for i in range(2, 9): new[i - 1], new[8 + i - 1] = old[8 + i - 1], old[16 + i - 1]
        new[0], new[8] = old[16], old[24]
    elif op == 2:
        new[0] = old[8]
        for i in range(2, 10): new[i - 1] = old[i - 2]
        new[9] = old[15]
        for i in range(11, 17): new[i - 1] = old[i - 2]
        new[16] = old[24]
        for i in range(18, 26): new[i - 1] = old[i - 2]
    elif op == 3:
        for i in range(1, 10): new[i - 1], new[25 - i] = old[25 - i], old[i - 1]
        for i in range(1, 4): new[8 + i], new[16 - i] = old[16 - i], old[8 + i]
        new[12] = old[12]
    elif op == 4:
        for i in range(1, 9): new[i - 1] = old[i]
        new[8] = old[0]
        for i in range(10, 16): new[i - 1] = old[i]
        new[15] = old[9]
        for i in range(17, 25): new[i - 1] = old[i]
        new[24] = old[16]
    else:
        raise ValueError("orientation outside 0..4")
    return tuple(new)

def triple(v):
    if type(v) is not int or not 0 <= v < 125:
        raise ValueError("input trigram outside 0..124")
    return v // 25, (v // 5) % 5, v % 5

def identity_tape(values, phase):
    if phase not in (0, 1, 2): raise ValueError("bad phase")
    state = tuple(range(25))
    tape = []
    for i, value in enumerate(values):
        for op in triple(value): state = operation(state, op)
        tape.append(state[18 if (i + phase) % 3 == 1 else 2])
    return tape

def normalize_pg(raw_text, policy):
    starts = list(re.finditer(r'^\*\*\* START OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$', raw_text, re.M))
    ends = list(re.finditer(r'^\*\*\* END OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$', raw_text, re.M))
    if len(starts) != 1 or len(ends) != 1 or starts[0].end() >= ends[0].start():
        raise ValueError("expected a single ordered Gutenberg envelope")
    text = raw_text[starts[0].end():ends[0].start()]
    text = unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).upper())
    if policy == "letters_only":
        normalized = "".join(ch for ch in text if ch.isalpha())
    elif policy == "letters_collapsed_space":
        filtered = "".join(ch if ch.isalpha() else " " if ch.isspace() else "" for ch in text)
        normalized = " ".join(filtered.split())
    else:
        raise ValueError("unknown normalization")
    return unicodedata.normalize("NFC", normalized)

class EqualityIndex:
    """Bitset for all starts where characters d positions apart are equal."""
    def __init__(self, text, deadline):
        self.text = text
        self.deadline = deadline
        self.nbytes = (len(text) + 7) // 8
        masks = {}
        for i, ch in enumerate(text):
            if i % 16384 == 0 and time.monotonic() >= deadline:
                raise TimeoutError("index construction exceeded case cap")
            arr = masks.get(ch)
            if arr is None:
                arr = bytearray(self.nbytes)
                masks[ch] = arr
            arr[i >> 3] |= 1 << (i & 7)
        self.masks = [int.from_bytes(v, "little") for v in masks.values()]
        self.cache = {}

    def equal_gap(self, gap):
        if gap in self.cache:
            return self.cache[gap]
        if time.monotonic() >= self.deadline:
            raise TimeoutError("gap mask exceeded case cap")
        result = 0
        for mask in self.masks:
            result |= mask & (mask >> gap)
        self.cache[gap] = result
        return result

def equality_edges(tape):
    first = {}
    edges = []
    for i, ident in enumerate(tape):
        if ident in first:
            edges.append((first[ident], i))
        else:
            first[ident] = i
    return edges, first

def find_windows(tape, index, deadline, cap=CAP):
    text = index.text
    width = len(tape)
    count = max(0, len(text) - width + 1)
    if width == 0:
        return {"status": "INVALID_EMPTY", "matches": [], "offsets_total": 0}
    candidates = (1 << count) - 1
    edges, first = equality_edges(tape)
    applied = 0
    for left, right in edges:
        candidates &= index.equal_gap(right - left) >> left
        applied += 1
        if not candidates: break
    matches = []
    while candidates:
        if time.monotonic() >= deadline:
            return {"status": "UNKNOWN_TIME_CAP", "matches": matches,
                    "offsets_total": count, "constraints_applied": applied}
        bit = candidates & -candidates
        offset = bit.bit_length() - 1
        candidates ^= bit
        mapping = {str(ident): text[offset + pos] for ident, pos in first.items()}
        matches.append({"offset": offset, "mapping": mapping})
        if len(matches) > cap:
            return {"status": "UNKNOWN_MATCH_CAP", "matches": matches[:cap],
                    "match_count_at_least": cap + 1, "offsets_total": count,
                    "constraints_applied": applied}
    return {"status": "COMPLETE", "matches": matches, "offsets_total": count,
            "offsets_checked": count, "constraints_applied": applied,
            "match_count": len(matches)}

def exact_protocol_check():
    own_start = json.loads((HERE / "STARTED.json").read_text(encoding="utf-8"))
    own_source = Path(__file__).read_bytes()
    assert own_start["audit_source"]["sha256"] == sha(own_source)
    assert own_start["input"]["expected_sha256_parsed_from_brief"] == INPUT_SHA
    assert own_start["per_case_menu"] == {"body_count": 8, "phases_per_body": [0, 1, 2],
                                            "match_cap_per_body_phase": CAP, "wall_cap_seconds": SECONDS}
    assert own_start["fixed_cases_order"] == [[lang, pol] for lang in LANGUAGES for pol in NORMALIZATIONS]
    raw = (ROOT / ROOT_PROTOCOL_PATH).read_bytes()
    assert sha(raw) == ROOT_PROTOCOL_SHA
    protocol = json.loads(raw.decode("utf-8"))
    assert protocol["driver_sha256"] == ROOT_DRIVER_SHA
    assert protocol["input_path"] == INPUT_PATH and protocol["input_sha256_from_brief"] == INPUT_SHA
    assert protocol["normalizations"] == NORMALIZATIONS
    assert protocol["body_names"] == BODY_NAMES and protocol["body_lengths"] == BODY_LENGTHS
    assert protocol["phase_menu"] == [0, 1, 2]
    assert protocol["match_cap"] == CAP and protocol["seconds_per_case"] == SECONDS
    assert protocol["sources"] == {k: {"path": v[0], "sha256": v[1]} for k, v in SOURCES.items()}
    ctrl = json.loads((ROOT / CONTROL_COMPLETION_PATH).read_text(encoding="utf-8"))
    assert ctrl["status"] == "PASS"
    assert sha((ROOT / CONTROL_COMPLETION_PATH).read_bytes()) == CONTROL_COMPLETION_SHA
    return protocol

def run_case(case_index):
    protocol = exact_protocol_check()
    menu = [(lang, policy) for lang in LANGUAGES for policy in NORMALIZATIONS]
    language, policy = menu[case_index]
    case_dir = HERE / f"case_{case_index}_{language}_{policy}"
    case_dir.mkdir(exist_ok=False)
    started = {
        "status": "STARTED_BEFORE_INPUT_READ",
        "case_index": case_index,
        "language": language,
        "normalization": policy,
        "protocol_sha256": ROOT_PROTOCOL_SHA,
        "independent_source_sha256": sha(Path(__file__).read_bytes()),
        "input_path": INPUT_PATH,
        "input_sha256_literal_from_brief": INPUT_SHA,
        "source_path": SOURCES[language][0],
        "source_sha256_expected": SOURCES[language][1],
        "body_names": BODY_NAMES,
        "body_lengths": BODY_LENGTHS,
        "phases": [0, 1, 2],
        "match_cap": CAP,
        "seconds_case_cap": SECONDS,
        "model": "Independent Aki forward triples; arbitrary reset identities-to-characters, equality-only condition; each body and each phase tested separately; complete contiguous windows.",
    }
    with (case_dir / "STARTED.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(started, f, indent=2, ensure_ascii=False); f.write("\n")

    begin = time.monotonic()
    deadline = begin + SECONDS
    source_path, expected_source_sha = SOURCES[language]
    source_bytes = (ROOT / source_path).read_bytes()
    assert sha(source_bytes) == expected_source_sha
    source = normalize_pg(source_bytes.decode("utf-8-sig"), policy)
    # Read and verify the isolated numerical input only after the exclusive case marker exists.
    input_bytes = (ROOT / INPUT_PATH).read_bytes()
    assert sha(input_bytes) == INPUT_SHA
    input_doc = json.loads(input_bytes.decode("utf-8-sig"))
    rows = input_doc["body_rows"]
    assert len(rows) == 8
    assert [row[0] for row in rows] == BODY_NAMES
    assert [len(row[1]) for row in rows] == BODY_LENGTHS
    assert sum(len(row[1]) for row in rows) == 914
    assert all(type(v) is int and 0 <= v <= 82 for _, values in rows for v in values)

    index = EqualityIndex(source, deadline)
    body_results = []
    all_complete = True
    for name, values in rows:
        phases = []
        for phase in (0, 1, 2):
            tape = identity_tape(values, phase)
            result = find_windows(tape, index, deadline)
            if result["status"] != "COMPLETE": all_complete = False
            phases.append({"phase": phase, "identity_tape": tape, **result})
        body_results.append({"name": name, "length": len(values), "phases": phases})
    normalized_bytes = source.encode("utf-8")
    result = {
        "status": "COMPLETE" if all_complete else "INCONCLUSIVE_CAP",
        "case_index": case_index,
        "language": language,
        "normalization": policy,
        "source_path": source_path,
        "source_raw_sha256": sha(source_bytes),
        "source_normalized_sha256": sha(normalized_bytes),
        "source_normalized_codepoints": len(source),
        "input_path": INPUT_PATH,
        "input_sha256": sha(input_bytes),
        "body_names": BODY_NAMES,
        "body_lengths": BODY_LENGTHS,
        "total_body_events": sum(BODY_LENGTHS),
        "body_results": body_results,
        "elapsed_seconds": time.monotonic() - begin,
        "scope": protocol["scope"],
    }
    with (case_dir / "result.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2, ensure_ascii=False); f.write("\n")
    completion = {"status": result["status"], "result_sha256": sha((case_dir / "result.json").read_bytes()),
                  "source_sha256": sha(Path(__file__).read_bytes()), "protocol_sha256": ROOT_PROTOCOL_SHA}
    with (case_dir / "COMPLETION.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(completion, f, indent=2, ensure_ascii=False); f.write("\n")
    print(json.dumps({k: result[k] for k in ("status", "language", "normalization", "elapsed_seconds", "total_body_events")}), flush=True)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("case", type=int, choices=range(4))
    args = parser.parse_args()
    run_case(args.case)
