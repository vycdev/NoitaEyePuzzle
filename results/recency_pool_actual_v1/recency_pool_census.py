import hashlib
import json
import random
import re
import sys
from pathlib import Path

if sys.flags.optimize != 0:
    raise RuntimeError("Run with assertions enabled / optimize=0")
ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
BRIEF = ROOT / "scratch" / "luna_breadth_brief_v3.md"
INPUT = ROOT / "scratch" / "luna_first_eight_input_v1.json"
PROOF = ROOT / "results" / "recency_selection_design_v1" / "attempt_02" / "PROOF.md"
CONTROL = ROOT / "results" / "recency_selection_design_v1" / "attempt_02" / "CONTROL_RECEIPT.json"
ROOT_REVIEW = ROOT / "results" / "decision_tree_checkpoint_v1" / "REVIEW_RESULT.json"
SCRIPT = Path(__file__).resolve()

# Parse the expected input digest from the literal brief line, without touching the input.
brief_text = BRIEF.read_text(encoding="utf-8")
hash_matches = re.findall(r"(?m)^SHA256:\s*([0-9a-f]{64})\s*$", brief_text)
if len(hash_matches) != 1:
    raise RuntimeError(f"Expected exactly one literal SHA256 line in brief, found {len(hash_matches)}")
expected_input_sha256 = hash_matches[0]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def check(ok, message):
    if not ok:
        raise RuntimeError(message)

def pairs_all(word):
    return [(i, j, word[i], j-i-1)
            for i in range(len(word)) for j in range(i+1, len(word))
            if word[i] == word[j]]

def pairs_consecutive(word):
    positions = {}
    for i, label in enumerate(word):
        positions.setdefault(label, []).append(i)
    return [(left, right, label, right-left-1)
            for label, locs in positions.items()
            for left, right in zip(locs, locs[1:])]

def census(word):
    consecutive = pairs_consecutive(word)
    minimum = min((row[3] for row in consecutive), default=None)
    minimum_witnesses = [row for row in consecutive if row[3] == minimum]
    adjacent = [row for row in consecutive if row[3] == 0]
    aba = [(i, i+1, i+2, word[i], word[i+1])
           for i in range(len(word)-2)
           if word[i] == word[i+2] and word[i] != word[i+1]]
    return {"minimum_gap": minimum, "minimum_witnesses": minimum_witnesses,
            "adjacent_repeat_witnesses": adjacent, "aba_witnesses": aba,
            "consecutive_returns": consecutive,
            "consecutive_return_count": len(consecutive)}

def union_census(labels, edges):
    parent = {x:x for x in labels}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a,b in edges:
        ra,rb=find(a),find(b)
        if ra != rb:
            parent[rb]=ra
    groups={}
    for x in labels:
        groups.setdefault(find(x),[]).append(x)
    comps=sorted((sorted(v) for v in groups.values()), key=lambda x:(x[0],len(x)))
    return comps

# Freeze and write STARTED before synthetic controls and before reading or hashing INPUT.
source_paths=[BRIEF, SCRIPT, PROOF, CONTROL, ROOT_REVIEW]
started={
 "status":"STARTED",
 "hypothesis":"Fixed disjoint pools; one uniform r>=1 for every class; each occurrence emits a member absent from the last r outputs of that class; no within-body reset or skipped outputs. Arbitrary interbody resets are allowed.",
 "menu":{"r_scope":"all integers r>=1","input":"only scratch/luna_first_eight_input_v1.json after controls; first eight body_rows only","coordinates":"zero-based positions within each body after omitted marker","checks":["consecutive same-label return gaps d=right-left-1","minimum d and every minimum witness","d=0 adjacent-repeat witnesses","all d=1 A-B-A witnesses with A!=B","necessary same-pool A-B edges for r=1","transitive components over all 83 labels"]},
 "decision_criterion":"Any d=0 return excludes every r>=1. Any d=1 return excludes uniform r>=2. For r=1, each A-B-A with A!=B forces A and B into one pool; components are necessary unions, and their count is an upper bound on possible pool count, not a lower bound. No adjacent-repeat sequence has a legal one-pool r=1 emission rule, without a plaintext/content claim.",
 "expected_input_sha256_parsed_from_brief":expected_input_sha256,
 "optimize":sys.flags.optimize,
 "sources":[{"path":str(p.resolve()),"sha256":sha(p)} for p in source_paths]
}
started_path=OUT/"STARTED.json"
if started_path.exists():
    raise RuntimeError("Refusing to overwrite an existing STARTED marker")
started_path.write_text(json.dumps(started,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

# Synthetic controls: direct consecutive returns versus naive all-pairs oracle.
fixtures=[
 [0,1,0,2,0,1,0],
 [2,2,1,2,1,2],
 [0,1,2,3,0,2,1,3,0],
 []
]
rng=random.Random(20261006)
for length in range(1,31):
    fixtures.append([rng.randrange(4) for _ in range(length)])
comparisons=0
for word in fixtures:
    direct=pairs_consecutive(word)
    naive=pairs_all(word)
    dmin=min((row[3] for row in direct),default=None)
    nmin=min((row[3] for row in naive),default=None)
    check(dmin==nmin,"Consecutive-return minimum disagrees with all-pairs oracle")
    direct_min=sorted((a,b,label,gap) for a,b,label,gap in direct if gap==dmin) if dmin is not None else []
    naive_min=sorted((a,b,label,gap) for a,b,label,gap in naive if gap==nmin) if nmin is not None else []
    check(direct_min==naive_min,"Consecutive-return minimum witnesses disagree with all-pairs oracle")
    expected_aba=[(i,i+1,i+2,word[i],word[i+1]) for i in range(len(word)-2)
                  if word[i]==word[i+2] and word[i]!=word[i+1]]
    got=census(word)["aba_witnesses"]
    check(got==expected_aba,"ABA enumerator mismatch")
    comparisons+=1
check(census([0,1,0])["minimum_gap"]==1,"ABA fixture should have d=1")
check(len(census([0,1,0])["aba_witnesses"])==1,"ABA fixture witness missing")
check(census([1,1])["adjacent_repeat_witnesses"]==[(0,1,1,0)],"Adjacent fixture missing")
comps=union_census(range(6),[(0,1),(1,2),(4,5)])
check(comps==[[0,1,2],[3],[4,5]],"Union-find synthetic control failed")
check(len(comps)==3,"Component count control failed")
control_receipt={
 "status":"PASS_BEFORE_INPUT_ACCESS",
 "all_controls_precede_input_read_or_hash":True,
 "synthetic_seed":20261006,
 "synthetic_fixture_count":len(fixtures),
 "direct_vs_naive_all_pairs_comparisons":comparisons,
 "aba_control":"A-B-A with A!=B yields one d=1 witness",
 "adjacent_control":"A-A yields one d=0 consecutive-return witness",
 "union_control":{"edges":[[0,1],[1,2],[4,5]],"components":comps,"component_count_upper_bound":len(comps)},
 "actual_input_accessed":False
}
control_path=OUT/"CONTROL_RECEIPT.json"
control_path.write_text(json.dumps(control_receipt,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

# Only now hash and parse the isolated allowed input.
observed_input_sha256=sha(INPUT)
if observed_input_sha256 != expected_input_sha256:
    execution={"status":"INPUT_HASH_MISMATCH","expected_sha256":expected_input_sha256,"observed_sha256":observed_input_sha256,"input_path":str(INPUT.resolve()),"actual_body_data_read":False}
    (OUT/"EXECUTION.json").write_text(json.dumps(execution,indent=2)+"\n",encoding="utf-8")
    raise RuntimeError("Isolated input hash does not match literal brief SHA256")
data=json.loads(INPUT.read_text(encoding="utf-8"))
rows=data.get("body_rows")
expected_names=["east1","west1","east2","west2","east3","west3","east4","west4"]
expected_lengths=[98,102,117,101,136,123,118,119]
check(isinstance(rows,list) and len(rows)==8,"Input must contain exactly eight body_rows")
check([row[0] for row in rows]==expected_names,"Unexpected body names/order")
check([len(row[1]) for row in rows]==expected_lengths,"Unexpected body lengths")
check(sum(expected_lengths)==914,"Frozen body lengths do not sum to 914")
check(all(type(x) is int and 0<=x<=82 for _,values in rows for x in values),"Labels must be integers 0..82")
all_labels={x for _,values in rows for x in values}
check(all_labels==set(range(83)),"Input must contain all 83 labels")

body_results=[]
all_edges=[]
min_global=None
minimum_witnesses=[]
adjacent_witnesses=[]
aba_witnesses=[]
for name,values in rows:
    result=census(values)
    # Each d=1 ABA creates a necessary same-pool edge for r=1.
    edges=sorted({tuple(sorted((row[3],row[4]))) for row in result["aba_witnesses"]})
    all_edges.extend(edges)
    if result["minimum_gap"] is not None:
        if min_global is None or result["minimum_gap"]<min_global:
            min_global=result["minimum_gap"]
            minimum_witnesses=[]
        if result["minimum_gap"]==min_global:
            minimum_witnesses.extend([[name,*row] for row in result["minimum_witnesses"]])
    adjacent_witnesses.extend([[name,*row] for row in result["adjacent_repeat_witnesses"]])
    aba_witnesses.extend([[name,*row] for row in result["aba_witnesses"]])
    body_results.append({"name":name,"length":len(values),**result,"forced_same_pool_edges":[list(e) for e in edges]})
all_edges=sorted(set(all_edges))
components=union_census(range(83),all_edges)
all_returns=[row for _,values in rows for row in pairs_consecutive(values)]
execution={
 "status":"COMPLETE",
 "input":{"path":str(INPUT.resolve()),"expected_sha256_parsed_from_brief":expected_input_sha256,"observed_sha256":observed_input_sha256,"body_names":expected_names,"body_lengths":expected_lengths,"total_symbols":914,"distinct_labels":len(all_labels)},
 "model_scope":"Fixed disjoint pools, uniform r across classes, one emission per class occurrence, no within-body resets or skipped outputs; arbitrary interbody reset allowed; each body censused separately.",
 "global_census":{"minimum_consecutive_same_label_gap_d":min_global,"all_minimum_witnesses":minimum_witnesses,"adjacent_repeat_count_d0":len(adjacent_witnesses),"adjacent_repeat_witnesses":adjacent_witnesses,"aba_count_d1":len(aba_witnesses),"all_aba_witnesses":aba_witnesses,"unique_forced_same_pool_edges":len(all_edges),"forced_same_pool_edges":[list(e) for e in all_edges],"forced_union_components":components,"forced_union_component_count_and_maximum_pool_count":len(components)},
 "per_body":body_results,
 "implications":{"r_ge_2":"EXCLUDED" if any(gap==1 for _,_,_,gap in all_returns) else "NOT_EXCLUDED_BY_D1_CHECK","r_ge_1":"EXCLUDED" if any(gap==0 for _,_,_,gap in all_returns) else "NOT_EXCLUDED_BY_D0_CHECK","r_1":"Only necessary A-B same-pool unions from A-B-A are reported; the component count is an upper bound on possible pool count, not a lower bound or a complete partition test.","one_pool_r1":"If no d=0 returns exist, the whole observed sequence has a legal one-pool r=1 selection rule; this says nothing about plaintext or language."},
 "decoder_recovered":False,"language_exclusion":False
}
(OUT/"EXECUTION.json").write_text(json.dumps(execution,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
completion={"status":"COMPLETE","started":"STARTED.json","controls":"CONTROL_RECEIPT.json","execution":"EXECUTION.json","source_hashes_recorded_before_input_access":True,"actual_input_hash_matches_brief":observed_input_sha256==expected_input_sha256,"python_optimize":sys.flags.optimize}
(OUT/"COMPLETION.json").write_text(json.dumps(completion,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"status":"COMPLETE","input_sha256":observed_input_sha256,"r_ge_2":execution['implications']['r_ge_2'],"r_ge_1":execution['implications']['r_ge_1'],"min_gap":min_global,"min_witnesses":minimum_witnesses,"d0_count":len(adjacent_witnesses),"aba_count":len(aba_witnesses),"forced_edges":len(all_edges),"components_max_pool_count":len(components),"controls":comparisons,"output":str(OUT.resolve())},ensure_ascii=False,indent=2))
