"""Aki 25-cell orientation transducer: exact source-window compatibility screen.

Actual mode consumes only a pre-frozen protocol, the isolated first-eight body
reader JSON, and one named public Kalevala text. --self-test consumes synthetic
traces only. No language score or shared-key inference is implemented.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import sys
import time
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_URL = "https://git.ignore.pl/noita-eyes/commit/?id=2eee005702d1be7e0391399f203cdbd9d7d5a42a"
READING_URL = "https://git.ignore.pl/noita-eyes/tree/reading.lua?id=2eee005702d1be7e0391399f203cdbd9d7d5a42a"
READING_BLOB = "7ab8bc19f9aece71f275e4dfdb1b4e3bab84a367"
MANIFEST_PATH = "data/reference_texts/kalevala_manifest.json"
MANIFEST_SHA = "6b76f4f0c4193b28683bb2e35b9de187d2a81c87df04589acc4fbfaa1b51f9ee"
INPUT_PATH = "scratch/luna_first_eight_input_v1.json"
INPUT_BODY_TOTAL = 914
INPUT_LABELS = 83
INPUT_BODY_COUNT = 8
BODY_ORDER = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4")
MATCH_CAP = 5000
TIME_CAP_SECONDS = 60.0
SEED = 25061006
TRACE_COUNT = 128

# One-based Lua assignments transcribed to new[0..24] = old[index].
def make_permutations():
    out = {}
    p = list(range(25))
    p[9], p[2], p[11], p[18] = 2, 11, 18, 9
    out[0] = tuple(p)
    p = list(range(25))
    for i in range(1, 10): p[15 + i] = i - 1
    for i in range(2, 9):
        p[i - 1] = 8 + i - 1
        p[8 + i - 1] = 16 + i - 1
    p[0], p[8] = 16, 24
    out[1] = tuple(p)
    p = list(range(25))
    p[0] = 8
    for i in range(2, 10): p[i - 1] = i - 2
    p[9] = 15
    for i in range(11, 17): p[i - 1] = i - 2
    p[16] = 24
    for i in range(18, 26): p[i - 1] = i - 2
    out[2] = tuple(p)
    p = list(range(25))
    for i in range(1, 10):
        p[i - 1] = 25 - i
        p[25 - i] = i - 1
    for i in range(1, 4):
        p[8 + i] = 16 - i
        p[16 - i] = 8 + i
    p[12] = 12
    out[3] = tuple(p)
    p = list(range(25))
    for i in range(1, 9): p[i - 1] = i
    p[8] = 0
    for i in range(10, 16): p[i - 1] = i
    p[15] = 9
    for i in range(17, 25): p[i - 1] = i
    p[24] = 16
    out[4] = tuple(p)
    return out

PERMS = make_permutations()

def apply_by_permutation(state, orientation):
    return tuple(state[j] for j in PERMS[orientation])

def apply_literal_lua(state, orientation):
    """Independent direct assignment transcription of automaton/init.lua."""
    old = tuple(state)
    new = list(old)
    if orientation == 0:
        new[9], new[2], new[11], new[18] = old[2], old[11], old[18], old[9]
    elif orientation == 1:
        for i in range(1, 10): new[15 + i] = old[i - 1]
        for i in range(2, 9):
            new[i - 1] = old[8 + i - 1]
            new[8 + i - 1] = old[16 + i - 1]
        new[0], new[8] = old[16], old[24]
    elif orientation == 2:
        new[0] = old[8]
        for i in range(2, 10): new[i - 1] = old[i - 2]
        new[9] = old[15]
        for i in range(11, 17): new[i - 1] = old[i - 2]
        new[16] = old[24]
        for i in range(18, 26): new[i - 1] = old[i - 2]
    elif orientation == 3:
        for i in range(1, 10):
            new[i - 1] = old[25 - i]
            new[25 - i] = old[i - 1]
        for i in range(1, 4):
            new[8 + i] = old[16 - i]
            new[16 - i] = old[8 + i]
        new[12] = old[12]
    elif orientation == 4:
        for i in range(1, 9): new[i - 1] = old[i]
        new[8] = old[0]
        for i in range(10, 16): new[i - 1] = old[i]
        new[15] = old[9]
        for i in range(17, 25): new[i - 1] = old[i]
        new[24] = old[16]
    else:
        raise ValueError("orientation outside 0..4")
    return tuple(new)

def digits_of_value(value):
    if type(value) is not int or not 0 <= value <= 124:
        raise ValueError("trigram value outside 0..124")
    return value // 25, (value // 5) % 5, value % 5

def label_tape(values, phase):
    """Emit reset-register indices for trigrams, with phase 0, 1, or 2."""
    if phase not in (0, 1, 2): raise ValueError("phase outside 0..2")
    state = tuple(range(25))
    output = []
    taps = []
    for i, value in enumerate(values):
        for orientation in digits_of_value(value):
            state = apply_by_permutation(state, orientation)
        tap = 18 if (i + phase) % 3 == 1 else 2
        output.append(state[tap])
        taps.append(tap)
    return tuple(output), tuple(taps)

def simulate(initial, values, phase):
    if phase not in (0, 1, 2): raise ValueError("phase outside 0..2")
    if len(initial) != 25: raise ValueError("initial state must have 25 cells")
    state = tuple(initial)
    output = []
    taps = []
    for i, value in enumerate(values):
        for orientation in digits_of_value(value):
            state = apply_literal_lua(state, orientation)
        tap = 18 if (i + phase) % 3 == 1 else 2
        output.append(state[tap])
        taps.append(tap)
    return tuple(output), tuple(taps)

def pg_inner_text(text):
    starts = list(re.finditer(r'^\*\*\* START OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$', text, re.M))
    ends = list(re.finditer(r'^\*\*\* END OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$', text, re.M))
    if len(starts) != 1 or len(ends) != 1 or starts[0].end() >= ends[0].start():
        raise ValueError("expected exactly one ordered Gutenberg START/END envelope")
    return text[starts[0].end():ends[0].start()]

def normalize_pg(text, policy):
    if policy not in ("letters_only", "letters_collapsed_space"):
        raise ValueError("unknown normalization policy")
    text = pg_inner_text(text)
    text = unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).upper())
    kept = []
    for char in text:
        if char.isalpha():
            kept.append(char)
        elif policy == "letters_collapsed_space" and char.isspace():
            kept.append(" ")
    result = "".join(kept)
    if policy == "letters_collapsed_space":
        result = " ".join(result.split())
    return unicodedata.normalize("NFC", result)

def mapping_for_window(labels, window):
    """Return injective label->character map iff equality patterns agree."""
    if len(labels) != len(window): return None
    forward, reverse = {}, {}
    for label, char in zip(labels, window):
        old_char = forward.get(label)
        if old_char is not None and old_char != char: return None
        old_label = reverse.get(char)
        if old_label is not None and old_label != label: return None
        forward[label] = char
        reverse[char] = label
    return forward

def pairwise_oracle(labels, window):
    if len(labels) != len(window): return False
    for i in range(len(labels)):
        for j in range(i):
            if (labels[i] == labels[j]) != (window[i] == window[j]):
                return False
    return True

def scan_windows(labels, source, *, match_cap=MATCH_CAP, deadline=None):
    """Search every valid start, including N-L; stop UNKNOWN past fixed caps."""
    if not labels: raise ValueError("empty body is not screenable")
    if match_cap < 1: raise ValueError("positive match cap required")
    width = len(labels)
    start_count = max(0, len(source) - width + 1)
    matches = []
    checked = 0
    if deadline is not None and time.monotonic() >= deadline:
        return {"status":"UNKNOWN_TIME_CAP","offsets_total":start_count,"offsets_checked":0,"match_count_at_least":0,"matches":matches}
    for start in range(start_count):
        if deadline is not None and checked % 1024 == 0 and time.monotonic() >= deadline:
            return {"status":"UNKNOWN_TIME_CAP","offsets_total":start_count,"offsets_checked":checked,"match_count_at_least":len(matches),"matches":matches}
        window = source[start:start + width]
        mapping = mapping_for_window(labels, window)
        checked += 1
        if mapping is not None:
            if len(matches) == match_cap:
                return {"status":"UNKNOWN_MATCH_CAP","offsets_total":start_count,"offsets_checked":checked,"match_count_at_least":match_cap+1,"matches":matches}
            matches.append({"offset_normalized_codepoints":start,"mapping":{str(k):v for k,v in sorted(mapping.items())}})
    return {"status":"COMPLETE","offsets_total":start_count,"offsets_checked":checked,"match_count":len(matches),"matches":matches}

def validate_body_rows(rows):
    if not isinstance(rows, list) or len(rows) != INPUT_BODY_COUNT:
        raise ValueError("expected eight body_rows")
    if tuple(name for name, _ in rows) != BODY_ORDER:
        raise ValueError("unexpected first-eight body order or names")
    if sum(len(vals) for _, vals in rows) != INPUT_BODY_TOTAL:
        raise ValueError("expected 914 body labels")
    if any(type(v) is not int or not 0 <= v < INPUT_LABELS for _, vals in rows for v in vals):
        raise ValueError("invalid canonical trigram value")

def run_case(protocol, output_path):
    if protocol.get("mode") != "source_screen": raise ValueError("protocol mode mismatch")
    if protocol.get("match_cap_per_body_phase") != MATCH_CAP or protocol.get("time_cap_seconds_per_case") != TIME_CAP_SECONDS:
        raise RuntimeError("protocol cap mismatch")
    if protocol.get("body_count") != INPUT_BODY_COUNT or protocol.get("phase_menu") != [0,1,2]:
        raise RuntimeError("protocol body/phase menu mismatch")
    started = time.monotonic()
    case_deadline = started + TIME_CAP_SECONDS
    manifest_path = ROOT / MANIFEST_PATH
    manifest_raw = manifest_path.read_bytes()
    if hashlib.sha256(manifest_raw).hexdigest() != MANIFEST_SHA:
        raise RuntimeError("Kalevala manifest hash changed")
    manifest = json.loads(manifest_raw.decode("utf-8-sig"))
    source_info = next((x for x in manifest if x.get("path") == protocol.get("source_path")), None)
    if source_info is None or source_info.get("sha256") != protocol.get("source_sha256"):
        raise RuntimeError("protocol source identity does not match pinned manifest")
    if source_info.get("language") != protocol.get("source_language"):
        raise RuntimeError("source language mismatch")
    if protocol.get("normalization") not in ("letters_only", "letters_collapsed_space"):
        raise RuntimeError("normalization not in frozen menu")
    source_path = ROOT / source_info["path"]
    source_raw = source_path.read_bytes()
    if len(source_raw) != source_info["size_bytes"] or hashlib.sha256(source_raw).hexdigest() != source_info["sha256"]:
        raise RuntimeError("public text snapshot identity mismatch")
    text = source_raw.decode("utf-8")
    normalized = normalize_pg(text, protocol["normalization"])
    input_info = protocol.get("input")
    if not isinstance(input_info, dict) or input_info.get("path") != INPUT_PATH or not input_info.get("sha256"):
        raise RuntimeError("protocol must pin isolated first-eight input path and hash")
    input_raw = (ROOT / INPUT_PATH).read_bytes()
    input_sha = hashlib.sha256(input_raw).hexdigest()
    if input_sha != input_info["sha256"]: raise RuntimeError("first-eight input hash mismatch")
    rows = json.loads(input_raw.decode("utf-8-sig"))["body_rows"]
    validate_body_rows(rows)
    bodies = []
    for name, values in rows:
        phase_records = []
        for phase in (0, 1, 2):
            labels, taps = label_tape(values, phase)
            record = scan_windows(labels, normalized, deadline=case_deadline)
            record.update({"phase":phase,"tap_positions_zero_based":list(taps),"tap_cells_one_based":[x+1 for x in taps],"register_label_tape":list(labels),"label_count":len(labels)})
            phase_records.append(record)
            if time.monotonic() >= case_deadline:
                break
        if len(phase_records) < 3:
            phase_records.extend({"status":"UNKNOWN_TIME_CAP","phase":p,"reason":"case deadline exhausted before this phase"} for p in range(len(phase_records),3))
        bodies.append({"body":name,"phases":phase_records})
        if time.monotonic() >= case_deadline:
            for later in rows[len(bodies):]:
                bodies.append({"body":later[0],"phases":[{"status":"UNKNOWN_TIME_CAP","phase":p,"reason":"case deadline exhausted before body"} for p in (0,1,2)]})
            break
    output = {
        "status":"COMPLETE" if len(bodies)==INPUT_BODY_COUNT and all(len(b["phases"])==3 and all(p["status"]=="COMPLETE" for p in b["phases"]) for b in bodies) else "UNKNOWN",
        "source_url":SOURCE_URL,"reading_url":READING_URL,"reading_blob":READING_BLOB,
        "source_path":source_info["path"],"source_sha256":source_info["sha256"],
        "source_language":source_info["language"],"normalization":protocol["normalization"],
        "normalized_source_codepoints":len(normalized),"input_path":INPUT_PATH,"input_sha256":input_sha,
        "body_count":len(bodies),"body_events":INPUT_BODY_TOTAL,"phase_menu":[0,1,2],"phase_formula":"zero-based body index i taps cell 19 iff (i+phase)%3==1; otherwise cell 3",
        "match_cap_per_body_phase":MATCH_CAP,"time_cap_seconds":TIME_CAP_SECONDS,
        "scope":"Each body and each phase tested independently against every contiguous source window. Exact equality pattern and injective register-label mapping required. No shared key/map across bodies or phase fits.",
        "limits":"A survivor is only source-window compatibility with this transducer. No common initial state/key, plaintext interpretation, author intent, or actual cipher claim is established.",
        "bodies":bodies,"elapsed_seconds":round(time.monotonic()-started,6)
    }
    with output_path.open("x",encoding="utf-8",newline="\n") as stream:
        stream.write(json.dumps(output,ensure_ascii=False,indent=2)+"\n")
    return output

def self_test():
    import random
    rng=random.Random(SEED)
    checks={"generator_bijections":0,"inverse_roundtrips":0,"literal_vs_index_traces":0,"digit_cases":0,"oracle_offsets":0,"normalization_cases":0,"boundary_cases":0,"cap_cases":0}
    for n in range(125):
        a,b,c=digits_of_value(n)
        assert 0<=a<5 and 0<=b<5 and 0<=c<5 and a*25+b*5+c==n
        checks["digit_cases"]+=1
    for op,perm in sorted(PERMS.items()):
        assert sorted(perm)==list(range(25))
        checks["generator_bijections"]+=1
        inv=[None]*25
        for dst,src in enumerate(perm): inv[src]=dst
        for _ in range(8):
            state=tuple(rng.sample(range(25),25))
            got=apply_by_permutation(state,op)
            back=tuple(got[j] for j in inv)
            assert back==state
            assert apply_literal_lua(state,op)==got
            checks["inverse_roundtrips"]+=1
    for _ in range(TRACE_COUNT):
        initial=tuple(rng.sample("ABCDEFGHIJKLMNOPQRSTUVWXY",25))
        values=[rng.randrange(125) for _ in range(18)]
        for phase in (0,1,2):
            indices,taps=label_tape(values,phase)
            emitted,taps2=simulate(initial,values,phase)
            assert taps==taps2 and emitted==tuple(initial[i] for i in indices)
            alternate=tuple(reversed(initial))
            emitted2,_=simulate(alternate,values,phase)
            assert emitted2==tuple(alternate[i] for i in indices)
            checks["literal_vs_index_traces"]+=1
    # Explicit phase boundaries: with six trigrams, each phase gives the expected periodic 3/19 taps.
    fixed_values=list(range(6))
    expected={0:(2,18,2,2,18,2),1:(18,2,2,18,2,2),2:(2,2,18,2,2,18)}
    for phase in range(3):
        _,taps=label_tape(fixed_values,phase)
        assert taps==expected[phase]
        checks["boundary_cases"]+=1
    # Full-size known-answer plants: eight synthetic bodies, 914 events, every phase.
    lengths=(115,115,114,114,114,114,114,114)
    full_bodies=[]
    total_events=0
    alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    for body_index,width in enumerate(lengths):
        values=[rng.randrange(83) for _ in range(width)]
        initial=tuple(rng.sample(alphabet,25))
        phase_records=[]
        for phase in range(3):
            indices,taps=label_tape(values,phase)
            emitted,taps2=simulate(initial,values,phase)
            assert taps==taps2 and emitted==tuple(initial[x] for x in indices)
            prefix="~"*(2+body_index)
            source=prefix+"".join(emitted)
            result=scan_windows(indices,source)
            starts=[x["offset_normalized_codepoints"] for x in result["matches"]]
            expected_starts=[start for start in range(len(source)-len(indices)+1) if pairwise_oracle(indices,source[start:start+len(indices)])]
            assert result["status"]=="COMPLETE" and starts==expected_starts and len(source)-len(indices) in starts
            assert mapping_for_window(indices,source[-len(indices):])=={lab:initial[lab] for lab in set(indices)}
            phase_records.append({"phase":phase,"tap_cells_one_based":sorted(set(x+1 for x in taps)),"final_offset":len(source)-len(indices),"candidate_offsets":starts,"full_state_index_equivalence":True,"oracle_offsets_checked":len(expected_starts)})
        full_bodies.append({"synthetic_body":body_index,"events":width,"phase_results":phase_records,"initial_assignment_independent_from_other_bodies":True})
        total_events+=width
    assert tuple(x["events"] for x in full_bodies)==lengths and total_events==914
    checks["full_size_body_events"]=total_events
    checks["full_size_body_count"]=len(full_bodies)
    checks["full_size_phase_plants"]=sum(len(x["phase_results"]) for x in full_bodies)
    checks["full_size_plants"]=full_bodies
    # Equality-pattern matcher agrees with independent all-pairs oracle at all offsets, including final.
    alphabet="ABCDEFGHIJKLMNOPQRSTUVWXY"
    for width in range(1,13):
        labels=[rng.randrange(25) for _ in range(width)]
        # Build source with false windows then a guaranteed match at the final valid start.
        mapping={lab:alphabet[lab] for lab in set(labels)}
        planted="".join(mapping[x] for x in labels)
        prefix="ZYXWVUTSRQPONMLKJIHGFEDCBA"[:7+width]
        source=prefix+planted
        expected_offsets=[s for s in range(len(source)-width+1) if pairwise_oracle(labels,source[s:s+width])]
        result=scan_windows(labels,source)
        found=[m["offset_normalized_codepoints"] for m in result["matches"]]
        assert result["status"]=="COMPLETE" and found==expected_offsets and len(source)-width in found
        for s in range(len(source)-width+1):
            assert (mapping_for_window(labels,source[s:s+width]) is not None)==pairwise_oracle(labels,source[s:s+width])
            checks["oracle_offsets"]+=1
        checks["boundary_cases"]+=1
    assert normalize_pg("*** START OF THE PROJECT GUTENBERG EBOOK T ***\nÉß—A\tB C\n*** END OF THE PROJECT GUTENBERG EBOOK T ***", "letters_only")=="ÉSSABC"
    assert normalize_pg("*** START OF THE PROJECT GUTENBERG EBOOK T ***\nÉß—A\tB C\n*** END OF THE PROJECT GUTENBERG EBOOK T ***", "letters_collapsed_space")=="ÉSSA B C"
    checks["normalization_cases"]+=2
    assert mapping_for_window([0,0],"AB") is None
    assert mapping_for_window([0,1],"AA") is None
    assert mapping_for_window([0,1],"AB")=={0:"A",1:"B"}
    checks["oracle_offsets"]+=3
    cap=scan_windows([0],"AAAA",match_cap=1)
    assert cap["status"]=="UNKNOWN_MATCH_CAP" and cap["match_count_at_least"]==2
    timeout=scan_windows([0],"A"*5000,deadline=time.monotonic()-1)
    assert timeout["status"]=="UNKNOWN_TIME_CAP"
    checks["cap_cases"]+=2
    return {"status":"PASS_SYNTHETIC_CONTROLS","seed":SEED,"trace_count":TRACE_COUNT,"checks":checks,"tested_actual_input":False,"tested_public_source_text":False,"scope":"Source transcription, equality-pattern decoder, NFC normalization, every-offset/final-offset handling, phase menu, and cap-to-UNKNOWN logic only."}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--self-test",action="store_true")
    parser.add_argument("--protocol",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    raw_protocol=args.protocol.read_bytes()
    protocol=json.loads(raw_protocol.decode("utf-8-sig"))
    source_sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    if protocol.get("script_sha256")!=source_sha: raise RuntimeError("script hash differs from protocol")
    if args.self_test:
        if protocol.get("mode")!="synthetic_controls" or protocol.get("seed")!=SEED: raise RuntimeError("synthetic protocol mismatch")
        result=self_test()
        with args.output.open("x",encoding="utf-8",newline="\n") as stream:
            stream.write(json.dumps(result,indent=2)+"\n")
        print(json.dumps({"status":result["status"],"checks":result["checks"]}))
    else:
        if protocol.get("mode")!="source_screen": raise RuntimeError("source-screen protocol required")
        result=run_case(protocol,args.output)
        print(json.dumps({"status":result["status"],"body_count":result["body_count"],"normalization":result["normalization"],"source_language":result["source_language"],"elapsed_seconds":result["elapsed_seconds"]}))

if __name__=="__main__": main()

