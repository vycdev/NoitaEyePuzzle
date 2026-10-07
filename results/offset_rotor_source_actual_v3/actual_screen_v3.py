from __future__ import annotations
import hashlib, json, re, subprocess, time, unicodedata
from pathlib import Path
ROOT = Path.cwd()
OUT = ROOT / "scratch/offset_rotor_source_actual_v3"
BINARY = OUT / "independent_screen_actual_v3.exe"
INPUT = ROOT / "scratch/luna_first_eight_input_v1.json"
EXPECTED_INPUT_SHA256 = "f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa"
BOOKS = {
    "EN": (ROOT / "data/reference_texts/kalevala_english_pg5186.txt", "e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017", "ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
    "FI": (ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt", "23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631", "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"),
}
START = re.compile(r"\*\*\*\s*START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\r\n]*\*\*\*", re.I)
END = re.compile(r"\*\*\*\s*END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\r\n]*\*\*\*", re.I)
FI_INDEX = {"Å":26, "Ä":27, "Ö":28}

def normalize(path, expected_hash, alphabet):
    raw = path.read_bytes()
    got = hashlib.sha256(raw).hexdigest()
    if got != expected_hash:
        raise ValueError(f"pinned book hash mismatch: {path.name} {got}")
    text = raw.decode("utf-8-sig")
    starts = list(START.finditer(text)); ends = list(END.finditer(text))
    if not starts or not ends or ends[-1].start() <= starts[0].end():
        raise ValueError(f"Gutenberg boundaries not found: {path.name}")
    body = text[starts[0].end():ends[-1].start()]
    normalized = unicodedata.normalize("NFC", unicodedata.normalize("NFC", body).upper())
    letters = "".join(ch for ch in normalized if ch in alphabet)
    return letters, {"raw_sha256":got,"normalized_length":len(letters),"normalized_utf8_sha256":hashlib.sha256(letters.encode("utf-8")).hexdigest(),"start_marker":starts[0].group(0),"end_marker":ends[-1].group(0)}

def read_east1():
    raw = INPUT.read_bytes()
    got = hashlib.sha256(raw).hexdigest()
    if got != EXPECTED_INPUT_SHA256:
        raise ValueError(f"input hash mismatch: {got}")
    data = json.loads(raw.decode("utf-8"))
    expected_top = {"schema", "source_result_sha256", "body_rows", "initial_markers_omitted", "ninth_present", "earlier_research_used_these_bodies"}
    if not isinstance(data, dict) or set(data) != expected_top:
        raise ValueError(f"unexpected top-level schema keys: {sorted(data) if isinstance(data,dict) else type(data)}")
    if data["schema"] != "luna-first-eight-input-v1":
        raise ValueError(f"unexpected schema name: {data['schema']}")
    rows = data["body_rows"]
    expected_names = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4"]
    if not isinstance(rows, list) or len(rows) != len(expected_names):
        raise ValueError(f"body_rows must contain eight named bodies; got {len(rows) if isinstance(rows,list) else type(rows)}")
    parsed = {}
    for row in rows:
        if not isinstance(row, list) or len(row) != 2 or not isinstance(row[0],str) or not isinstance(row[1],list):
            raise ValueError("each body_rows entry must be [name, integer-array]")
        name, values = row
        if name in parsed:
            raise ValueError(f"duplicate body name {name}")
        parsed[name] = values
    if list(parsed) != expected_names:
        raise ValueError(f"body names/order mismatch: {list(parsed)}")
    for name, values in parsed.items():
        expected_lengths = {"east1":98,"west1":102,"east2":117,"west2":101,"east3":136,"west3":123,"east4":118,"west4":119}
        if len(values) != expected_lengths[name]:
            raise ValueError(f"{name} length must be {expected_lengths[name]}, got {len(values)}")
        if any(type(v) is not int or not 0 <= v <= 82 for v in values):
            raise ValueError(f"{name} must contain integer labels in [0,82]")
    cipher = parsed["east1"]
    return cipher, {"input_sha256":got,"schema":data["schema"],"schema_top_level_keys":sorted(data.keys()),"body_names":list(parsed),"body_lengths":{k:len(v) for k,v in parsed.items()},"body_lengths":{k:len(v) for k,v in parsed.items()},"east1_length":len(cipher),"east1_min":min(cipher),"east1_max":max(cipher),"east1_compact_json_sha256":hashlib.sha256(json.dumps(cipher,separators=(",",":" )).encode("ascii")).hexdigest()}

def main():
    cipher, input_meta = read_east1()
    runs=[]
    for lang in ("EN","FI"):
        path, expected_book_hash, alphabet = BOOKS[lang]
        source, norm = normalize(path, expected_book_hash, alphabet)
        for direction, candidate in (("forward",source),("reverse",source[::-1])):
            vals = [ord(ch)-65 if ch <= "Z" else FI_INDEX[ch] for ch in candidate]
            payload = "83 98 98\n"+" ".join(map(str,cipher))+"\n"+str(len(vals))+"\n"+" ".join(map(str,vals))+"\n"
            label = f"{lang}_{direction}"
            started=time.perf_counter()
            try:
                proc=subprocess.run([str(BINARY)],input=payload.encode("ascii"),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60,check=False)
                elapsed=time.perf_counter()-started
                (OUT/f"{label}_raw_stdout.bin").write_bytes(proc.stdout)
                (OUT/f"{label}_raw_stderr.bin").write_bytes(proc.stderr)
                if proc.returncode != 0:
                    status="ERROR"; offsets=None; observed_count=None
                else:
                    parsed=json.loads(proc.stdout)
                    offsets=parsed["offsets"]; observed_count=parsed["window_count"]
                    if observed_count != len(offsets): raise ValueError("binary window_count does not equal survivor offset count")
                    status="COMPLETE"
            except subprocess.TimeoutExpired as exc:
                elapsed=time.perf_counter()-started
                (OUT/f"{label}_raw_stdout.bin").write_bytes(exc.stdout or b"")
                (OUT/f"{label}_raw_stderr.bin").write_bytes(exc.stderr or b"")
                status="UNKNOWN_CAPPED_60S"; offsets=None; observed_count=None
            record={"case":label,"language":lang,"direction":direction,"status":status,"elapsed_seconds":elapsed,"eligible_windows":max(0,len(vals)-98+1),"window_count":observed_count,"offsets":offsets,"normalized":norm,"input":input_meta,"cipher_length":len(cipher)}
            (OUT/f"{label}_SURVIVORS.json").write_text(json.dumps(record,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
            runs.append(record)
    result={"status":"FOUR_CASE_SCREEN_COMPLETE","cases":runs,"scope":"necessary-condition source-window screen for the four pinned language/direction cases only"}
    (OUT/"RESULT.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"status":result["status"],"cases":[{"case":r["case"],"status":r["status"],"eligible_windows":r["eligible_windows"],"window_count":r["window_count"],"elapsed_seconds":r["elapsed_seconds"]} for r in runs]}))

if __name__ == "__main__": main()
