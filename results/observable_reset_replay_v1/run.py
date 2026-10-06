"""Known-key literal replay of fixed public targets; never reads Eye input."""
from __future__ import annotations
import hashlib, importlib.util, json, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
HERE = Path(__file__).resolve()
AKI_REL = "scripts/aki_25cell_source_screen.py"
HELPER_REL = "scripts/aki_substitution_calibration_v3.py"
OLD_RUN_REL = "results/register_reset_design_v1/attempt_05/run.py"
MANIFEST_REL = "data/reference_texts/kalevala_manifest.json"
AKI_SHA = "cb791c618fc17bc35a1134bfdfac26b8cbe84d2b2529dbebb33d8ddf614fe7c5"
HELPER_SHA = "532ac85c06582cfdf6dc63fe549da4de7517170736c504abbf865ee98ce7ef62"
OLD_RUN_SHA = "561ec8e389c3883336d6b8bc7b1febbe7eef8ffb6114eb9be4a799afd1200e96"
MANIFEST_SHA = "6b76f4f0c4193b28683bb2e35b9de187d2a81c87df04589acc4fbfaa1b51f9ee"
SOURCES = {
 "English": {"path":"data/reference_texts/kalevala_english_pg5186.txt", "sha256":"e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017", "alphabet":"ABCDEFGHIKLMNOPQRSTUVWXYZ", "expected_observed_identities":22},
 "Finnish": {"path":"data/reference_texts/kalevala_finnish_pg7000.txt", "sha256":"23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631", "alphabet":"ABCDEFGHIJKLMNOPQRSTUVÅÄÖ", "expected_observed_identities":19},
}
LENGTHS=(98,102,117,101,136,123,118,119)
PHASES=(0,1,2,0,1,2,0,1)
DOMAIN=tuple(range(83))
BEAM_WIDTH=64
PER_LANGUAGE_CAP=55.0

def sha(raw: bytes) -> str: return hashlib.sha256(raw).hexdigest()
def file_sha(path: Path) -> str: return sha(path.read_bytes())
def write_exclusive(path: Path, obj):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2); f.write("\n")
def load(rel, expected, name):
    p=ROOT/rel
    if file_sha(p)!=expected: raise RuntimeError("source pin mismatch: "+rel)
    spec=importlib.util.spec_from_file_location(name,p)
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

def freeze():
    for rel,digest in ((AKI_REL,AKI_SHA),(HELPER_REL,HELPER_SHA),(OLD_RUN_REL,OLD_RUN_SHA)):
        if file_sha(ROOT/rel)!=digest: raise RuntimeError("source pin mismatch before freeze: "+rel)
    if (ROOT/MANIFEST_REL).exists() and file_sha(ROOT/MANIFEST_REL)!=MANIFEST_SHA:
        raise RuntimeError("manifest metadata pin mismatch before freeze")
    marker={"schema":"observable-reset-known-key-replay-v1","status":"STARTED",
      "driver_sha256":file_sha(HERE),"pinned_sources":{AKI_REL:AKI_SHA,HELPER_REL:HELPER_SHA,OLD_RUN_REL:OLD_RUN_SHA,MANIFEST_REL:MANIFEST_SHA},
      "public_targets":SOURCES,"target_rule":"Pinned normalize_public; split=floor(4*normalized_length/5); take exactly normalized[split:split+914]; partition consecutively by the eight fixed body lengths; no alternate windows or resampling.",
      "key_rule":"one common known key per language: reversed fixed 25-character alphabet, independently reset register state for each body.",
      "phases":list(PHASES),"body_lengths":list(LENGTHS),"domain":list(DOMAIN),"beam_width":BEAM_WIDTH,
      "beam_rule":"For each desired character, expand retained states with values 0..82 ascending; retain transitions emitting the required key identity at the phase tap; preserve first path per next state; sort by (last value,state), retain first 64; choose first sorted final path.",
      "replay_rule":"Replay each saved value stream through pinned literal simulator from identity register state; require exact identity tape, event count, and full target plaintext under the same reversed alphabet.",
      "coverage_rule":"Report observed emitted identities (expected diagnostics English 22, Finnish 19); coverage below 25 is not a failure if exact replay and exact target plaintext pass.",
      "time_cap_seconds_per_language":PER_LANGUAGE_CAP,"scope":"Known-key public-text encoder feasibility only; no Eye input, unknown-key search, or ninth message."}
    write_exclusive(OUT/"STARTED.json",marker)
    print("FROZEN "+marker["driver_sha256"])

def run(language):
    started_path=OUT/"STARTED.json"
    started_raw=started_path.read_bytes(); started=json.loads(started_raw)
    if started.get("status")!="STARTED" or started.get("driver_sha256")!=file_sha(HERE): raise RuntimeError("STARTED/driver mismatch")
    for rel,digest in started["pinned_sources"].items():
        if file_sha(ROOT/rel)!=digest: raise RuntimeError("pinned source changed: "+rel)
    exec_path=OUT/"EXECUTION_STARTED.json"
    if not exec_path.exists():
        write_exclusive(exec_path,{"status":"EXECUTION_STARTED","started_sha256":sha(started_raw),"driver_sha256":file_sha(HERE),"utc":"written before public target text access"})
    aki=load(AKI_REL,AKI_SHA,"aki_replay")
    helper=load(HELPER_REL,HELPER_SHA,"helper_replay")
    spec=SOURCES[language]
    # First public corpus access occurs only after immutable EXECUTION_STARTED exists.
    raw=(ROOT/spec["path"]).read_bytes()
    observed_source_sha=sha(raw)
    if observed_source_sha!=spec["sha256"]: raise RuntimeError("public source pin mismatch: "+language)
    normalized=helper.normalize_public(raw,spec["alphabet"],aki)
    split=(len(normalized)*4)//5
    target=normalized[split:split+sum(LENGTHS)]
    if len(target)!=sum(LENGTHS): raise RuntimeError("fixed target has wrong event count")
    plaintexts=[]; pos=0
    for n in LENGTHS: plaintexts.append(target[pos:pos+n]); pos+=n
    alphabet=spec["alphabet"]
    if len(alphabet)!=25 or len(set(alphabet))!=25: raise RuntimeError("alphabet not distinct 25-symbol bijection")
    key=tuple(reversed(alphabet)); inverse={c:i for i,c in enumerate(key)}
    deadline=time.monotonic()+PER_LANGUAGE_CAP
    all_values=[]; body_results=[]; all_ids=set(); timeout=False
    for bi,(plain,phase) in enumerate(zip(plaintexts,PHASES)):
        beam={tuple(range(25)):()}
        for event,want_char in enumerate(plain):
            if time.monotonic()>=deadline: timeout=True; break
            wanted=inverse[want_char]
            tap=18 if (event+phase)%3==1 else 2
            next_states={}
            for state,path in beam.items():
                for value in DOMAIN:
                    a,b,c=aki.digits_of_value(value)
                    nxt=aki.apply_by_permutation(aki.apply_by_permutation(aki.apply_by_permutation(state,a),b),c)
                    if nxt[tap]==wanted and nxt not in next_states: next_states[nxt]=path+(value,)
                if time.monotonic()>=deadline: timeout=True; break
            if timeout: break
            if not next_states: raise RuntimeError(f"no transition body={bi} event={event}")
            beam=dict(sorted(next_states.items(),key=lambda item:(item[1][-1],item[0]))[:BEAM_WIDTH])
        if timeout: break
        values=list(next(iter(sorted(beam.items(),key=lambda item:(item[1][-1],item[0]))))[1])
        ids,taps=aki.label_tape(values,phase); ids=tuple(ids)
        replay,_=aki.simulate(tuple(range(25)),values,phase)
        decoded="".join(key[x] for x in replay)
        exact=(tuple(replay)==ids and len(values)==len(plain)==len(ids) and decoded==plain)
        if not exact: raise RuntimeError(f"literal replay failed body={bi}")
        all_values.append(values); all_ids.update(ids)
        body_results.append({"body_index":bi,"phase":phase,"events":len(plain),"literal_replay":"PASS","exact_target_plaintext":"PASS","observed_identities":len(set(ids)),"target_sha256":sha(plain.encode("utf-8")),"decoded_sha256":sha(decoded.encode("utf-8")),"values":values})
    elapsed=round(time.monotonic()-(deadline-PER_LANGUAGE_CAP),6)
    if timeout:
        case={"language":language,"status":"UNKNOWN_TIME_CAP","elapsed_seconds":elapsed,"completed_bodies":len(body_results),"body_results":body_results,"source_sha256":observed_source_sha}
    else:
        coverage=len(all_ids)
        expected=spec["expected_observed_identities"]
        exact_all=len(body_results)==8 and all(b["exact_target_plaintext"]=="PASS" for b in body_results)
        status="PASS_EXACT_REPLAY" if exact_all and coverage==expected else "FAIL_REPRODUCIBILITY_OR_REPLAY"
        case={"language":language,"status":status,"elapsed_seconds":elapsed,"source_sha256":observed_source_sha,"normalized_length":len(normalized),"training_prefix_length":split,"target_start":split,"target_end":split+len(target),"target_events":len(target),"body_lengths":list(LENGTHS),"phases":list(PHASES),"key_characters":list(key),"observed_identity_count":coverage,"expected_observed_identity_diagnostic":expected,"unused_identities":25-coverage,"full_25_coverage_required":False,"all_bodies_literal_replay":"PASS" if exact_all else "FAIL","all_target_plaintext_exact":"PASS" if exact_all else "FAIL","values_by_body":all_values,"body_results":body_results}
    dest=OUT/(language.lower()+"_result.json")
    write_exclusive(dest,case)
    print(json.dumps({"language":language,"status":case["status"],"observed_identities":case.get("observed_identity_count"),"elapsed_seconds":elapsed}))

def complete():
    paths=[OUT/"english_result.json",OUT/"finnish_result.json"]
    cases=[json.loads(p.read_text(encoding="utf-8")) for p in paths]
    status="COMPLETED" if all(x.get("status")=="PASS_EXACT_REPLAY" for x in cases) else "INCOMPLETE_OR_FAILED"
    receipt={"status":status,"driver_sha256":file_sha(HERE),"started_sha256":file_sha(OUT/"STARTED.json"),"execution_started_sha256":file_sha(OUT/"EXECUTION_STARTED.json"),"result_hashes":{p.name:file_sha(p) for p in paths},"languages":{x["language"]:x["status"] for x in cases}}
    write_exclusive(OUT/"COMPLETION.json",receipt)
    print(json.dumps(receipt))

if __name__=="__main__":
    if sys.argv[1:]==["freeze"]: freeze()
    elif len(sys.argv)==2 and sys.argv[1] in SOURCES: run(sys.argv[1])
    elif sys.argv[1:]==["complete"]: complete()
    else: raise SystemExit("use freeze, English, Finnish, or complete")
