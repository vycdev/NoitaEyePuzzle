"""Compare saved independent and root repeated-reset screen artifacts."""
import hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
ROOT_DIR = ROOT / "results/aki_repeated_reset_eye_v1"
CASES = [
    "english_letters_only",
    "english_letters_collapsed_space",
    "finnish_letters_only",
    "finnish_letters_collapsed_space",
]

def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def fail(check, detail): return {"check": check, "detail": detail}

def main():
    findings = []
    own_completed = json.loads((HERE / "ACTUAL_COMPLETION.json").read_text(encoding="utf-8"))
    root_protocol_path = ROOT_DIR / "STARTED.json"
    root_completion_path = ROOT_DIR / "COMPLETION.json"
    root_protocol = json.loads(root_protocol_path.read_text(encoding="utf-8"))
    root_completion = json.loads(root_completion_path.read_text(encoding="utf-8"))
    own_start = json.loads((HERE / "ACTUAL_STARTED.json").read_text(encoding="utf-8"))
    expected_protocol_sha = own_start["root_protocol"]["sha256"]
    if digest(root_protocol_path) != expected_protocol_sha:
        findings.append(fail("root_protocol_hash", digest(root_protocol_path)))
    if root_protocol.get("driver_sha256") != own_start["root_source"]["sha256"]:
        findings.append(fail("root_driver_identity", root_protocol.get("driver_sha256")))
    if root_protocol.get("input_sha256_from_brief") != own_completed["input_sha256"]:
        findings.append(fail("root_input_identity", root_protocol.get("input_sha256_from_brief")))
    if root_completion.get("status") not in ("COMPLETE", "COMPLETE_NO_WITNESS", "PASS", "PASS_ALL_4_CASES"):
        findings.append(fail("root_completion_status", root_completion.get("status")))

    case_summaries = []
    scans_compared = 0
    total_offsets = 0
    for i, tag in enumerate(CASES):
        own_path = HERE / f"case_{i}_{tag}" / "result.json"
        root_path = ROOT_DIR / f"{tag}_result.json"
        own = json.loads(own_path.read_text(encoding="utf-8"))
        root = json.loads(root_path.read_text(encoding="utf-8"))
        own_comp = json.loads((own_path.parent / "COMPLETION.json").read_text(encoding="utf-8"))
        if digest(own_path) != own_comp["result_sha256"]:
            findings.append(fail(f"{tag}.independent_result_hash", digest(own_path)))
        root_sha = digest(root_path)
        if root_sha not in root_completion_path.read_text(encoding="utf-8"):
            findings.append(fail(f"{tag}.root_result_hash_not_in_completion", root_sha))
        if own["language"] != root["language"] or own["normalization"] != root["normalization"]:
            findings.append(fail(f"{tag}.menu", [own["language"], own["normalization"], root["language"], root["normalization"]]))
        for field, root_field in (("input_sha256", "input_sha256"), ("source_raw_sha256", "source_sha256"),
                                  ("source_normalized_sha256", "normalized_sha256")):
            if own[field] != root[root_field]:
                findings.append(fail(f"{tag}.{field}", [own[field], root.get(root_field)]))
        if own["source_normalized_codepoints"] != root["normalized_length"]:
            findings.append(fail(f"{tag}.normalized_length", [own["source_normalized_codepoints"], root["normalized_length"]]))
        own_bodies = own["body_results"]
        root_bodies = root["bodies"]
        if [b["name"] for b in own_bodies] != [b["name"] for b in root_bodies]:
            findings.append(fail(f"{tag}.body_names", "order/value mismatch"))
        for ob, rb in zip(own_bodies, root_bodies):
            if ob["length"] != rb["length"]:
                findings.append(fail(f"{tag}.{ob['name']}.length", [ob["length"], rb["length"]]))
            for op, rp in zip(ob["phases"], rb["phases"]):
                scans_compared += 1
                prefix = f"{tag}.{ob['name']}.phase{op['phase']}"
                if op["phase"] != rp["phase"]: findings.append(fail(prefix + ".phase", "mismatch"))
                if op["identity_tape"] != rp["tape"]: findings.append(fail(prefix + ".tape", "mismatch"))
                for field in ("status", "offsets_total", "offsets_checked"):
                    if op.get(field) != rp.get(field):
                        findings.append(fail(prefix + "." + field, [op.get(field), rp.get(field)]))
                own_matches = op["matches"]
                root_matches = rp["matches"]
                if own_matches != root_matches:
                    findings.append(fail(prefix + ".matches_and_mappings", [len(own_matches), len(root_matches)]))
                total_offsets += op["offsets_total"]
        case_summaries.append({"case": tag, "own_sha256": digest(own_path), "root_sha256": root_sha,
                               "normalized_sha256": own["source_normalized_sha256"],
                               "offsets": sum(p["offsets_total"] for b in own_bodies for p in b["phases"]),
                               "matches": sum(len(p["matches"]) for b in own_bodies for p in b["phases"])})

    result = {
        "status": "PASS" if not findings and scans_compared == 96 and total_offsets == 57521904 else "MISMATCH",
        "scans_compared": scans_compared,
        "offsets_compared": total_offsets,
        "findings": findings,
        "cases": case_summaries,
        "root_completion_sha256": digest(root_completion_path),
        "root_protocol_sha256": digest(root_protocol_path),
        "independent_actual_completion_sha256": digest(HERE / "ACTUAL_COMPLETION.json"),
        "comparison_basis": "All four frozen source/normalization cases; eight bodies and three phases each; independent identity tapes, complete offsets/counts, and full source mappings.",
        "scope": "Saved-artifact comparison only. It does not revisit the input or corpus and does not infer a plaintext/key."
    }
    with (HERE / "COMPARISON_v2.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2, ensure_ascii=False); f.write("\n")
    print(json.dumps({k: result[k] for k in ("status", "scans_compared", "offsets_compared", "findings")}, indent=2))

if __name__ == "__main__": main()
