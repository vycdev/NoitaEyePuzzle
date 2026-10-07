from __future__ import annotations
import hashlib, json, re, subprocess, sys, time, unicodedata
from pathlib import Path
ROOT = Path.cwd()
OUT = ROOT / "results/offset_rotor_source_independent_cal_v2"
BINARY = OUT / "independent_screen_cal_v2.exe"
INPUT = ROOT / "results/offset_rotor_source_native_v2/CALIBRATION_INPUT.json"
BOOKS = {
    "EN": (ROOT / "data/reference_texts/kalevala_english_pg5186.txt", "e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017", "ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
    "FI": (ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt", "23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631", "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"),
}
START = re.compile(r"\*\*\*\s*START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\r\n]*\*\*\*", re.I)
END = re.compile(r"\*\*\*\s*END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\r\n]*\*\*\*", re.I)

def normalize(path, expected_hash, alphabet):
    raw = path.read_bytes()
    got = hashlib.sha256(raw).hexdigest()
    if got != expected_hash:
        raise ValueError(f"book hash mismatch: {path.name} {got}")
    text = raw.decode("utf-8-sig")
    starts = list(START.finditer(text)); ends = list(END.finditer(text))
    if not starts or not ends or ends[-1].start() <= starts[0].end():
        raise ValueError(f"Gutenberg boundaries not found: {path.name}")
    text = text[starts[0].end():ends[-1].start()]
    text = unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).upper())
    filtered = "".join(ch for ch in text if ch in alphabet)
    return filtered, {"raw_sha256": got, "normalized_length": len(filtered), "normalized_utf8_sha256": hashlib.sha256(filtered.encode("utf-8")).hexdigest(), "start_marker": starts[0].group(0), "end_marker": ends[-1].group(0)}

def main():
    cases = json.loads(INPUT.read_text(encoding="utf-8"))["cases"]
    if len(cases) != 2:
        raise ValueError("expected exact two-case menu")
    results = []
    for case in cases:
        lang = case["language"].upper()
        if lang not in BOOKS:
            raise ValueError(f"unexpected language {lang}")
        path, book_hash, alphabet = BOOKS[lang]
        text, meta = normalize(path, book_hash, alphabet)
        if len(text) != case["normalized_length"] or meta["normalized_utf8_sha256"] != case["normalized_utf8_sha256"]:
            raise ValueError(f"normalized book metadata mismatch for {lang}")
        if len(case["cipher"]) != 98:
            raise ValueError("cipher length is not 98")
        payload = "83 98 98\n" + " ".join(map(str, case["cipher"])) + "\n" + str(len(text)) + "\n" + " ".join(str(ord(ch) - ord("A") if ch <= "Z" else {"Å":26,"Ä":27,"Ö":28}[ch]) for ch in text) + "\n"
        t0 = time.perf_counter()
        try:
            proc = subprocess.run([str(BINARY)], input=payload.encode("ascii"), stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60, check=False)
            elapsed = time.perf_counter() - t0
            (OUT / f"{lang}_raw_stdout.bin").write_bytes(proc.stdout)
            (OUT / f"{lang}_raw_stderr.bin").write_bytes(proc.stderr)
            if proc.returncode != 0:
                status = "ERROR"
                offsets = None
            else:
                parsed = json.loads(proc.stdout)
                offsets = parsed["offsets"]
                status = "COMPLETE"
        except subprocess.TimeoutExpired as exc:
            elapsed = time.perf_counter() - t0
            (OUT / f"{lang}_raw_stdout.bin").write_bytes(exc.stdout or b"")
            (OUT / f"{lang}_raw_stderr.bin").write_bytes(exc.stderr or b"")
            offsets = None
            status = "UNKNOWN_CAPPED_60S"
        record = {"language":lang,"book":path.as_posix(),"status":status,"elapsed_seconds":elapsed,"offsets":offsets,"normalized":meta,"expected_normalized_length":case["normalized_length"],"expected_normalized_utf8_sha256":case["normalized_utf8_sha256"],"offset_count":None if offsets is None else len(offsets)}
        (OUT / f"{lang}_SURVIVORS.json").write_text(json.dumps(record,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
        results.append(record)
    (OUT / "EXECUTION.json").write_text(json.dumps({"status":"FROZEN_INDEPENDENT_SURVIVORS","cases":results},indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"status":"FROZEN_INDEPENDENT_SURVIVORS","cases":[{"language":r["language"],"status":r["status"],"elapsed_seconds":r["elapsed_seconds"],"offset_count":r["offset_count"]} for r in results]}))

if __name__ == "__main__": main()

