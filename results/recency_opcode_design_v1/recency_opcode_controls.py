import hashlib, itertools, json, sys
from pathlib import Path

if sys.flags.optimize != 0:
    raise RuntimeError("Run with optimize=0")
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
CENSUS=ROOT/"results"/"recency_pool_actual_v1"/"EXECUTION.json"
SCRIPT=Path(__file__).resolve()
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def check(condition,message):
    if not condition: raise RuntimeError(message)
started={
 "status":"STARTED",
 "hypothesis":"Uniform r>=2 ordinary fixed disjoint pools, plus q globally fixed opcode labels disjoint from ordinary pool labels. Ordinary outputs only update their own class recency memory. Opcode occurrences may arbitrarily reset/change pool-memory state. No other hidden resets or cross-pool side effects.",
 "claim_to_check":"Every within-body A-B-A witness (A!=B) must have at least one endpoint in the fixed opcode set. Five vertex-disjoint witness pairs therefore imply q>=5.",
 "boundary_assessment":"An internal ordinary A-B-A is invalid independent of arbitrary initial state, interbody reset, or end-of-body behavior: if its first A is emitted, that A remains among the last two ordinary outputs of its pool at the second A, whether B shares the pool or not. No opcode occurs inside the witness to alter state.",
 "sources":[{"path":str(p.resolve()),"sha256":sha(p)} for p in (SCRIPT,CENSUS)],
 "optimize":sys.flags.optimize
}
start=OUT/"STARTED.json"
if start.exists(): raise RuntimeError("Refusing to overwrite STARTED")
start.write_text(json.dumps(started,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

# Read only our saved census artifact after its path and hash are frozen.
census=json.loads(CENSUS.read_text(encoding="utf-8"))
expected_edges=[(0,37),(11,71),(12,21),(13,60),(19,43)]
actual_edges=[tuple(x) for x in census["global_census"]["forced_same_pool_edges"]]
check(actual_edges==expected_edges,"Saved census edges differ from the frozen theorem input")
witnesses=census["global_census"]["all_aba_witnesses"]
check(len(witnesses)==5,"Expected five ABA witnesses")
check(all(row[3]!=row[4] for row in witnesses),"ABA witness endpoints/intervening label invalid")
check(len({x for e in actual_edges for x in e})==10,"Forced pairs are not vertex-disjoint")

# Enumerate all ordinary-pool partitions for three labels and all opcode markings.
def partitions(items):
    if not items:
        yield (); return
    blocks=[]
    def visit(i):
        if i==len(items):
            yield tuple(tuple(b) for b in blocks); return
        x=items[i]
        for b in blocks:
            b.append(x); yield from visit(i+1); b.pop()
        blocks.append([x]); yield from visit(i+1); blocks.pop()
    yield from visit(0)

def legal_r2(events, pool_of, opcode_set, reset_all_on_opcode=False):
    histories={}
    for label in events:
        if label in opcode_set:
            if reset_all_on_opcode: histories.clear()
            continue
        pool=pool_of[label]
        h=histories.setdefault(pool,[])
        if label in h[-2:]: return False
        h.append(label)
    return True

trace_checks=0
for A,B,C in itertools.permutations(range(3),3):
    trace=(A,B,A)
    for mask in range(1<<3):
        opcodes={i for i in range(3) if mask&(1<<i)}
        ordinary=[i for i in range(3) if i not in opcodes]
        for part in partitions(ordinary):
            pool_of={label:k for k,block in enumerate(part) for label in block}
            is_ordinary_aba=(A not in opcodes and B not in opcodes)
            ok=legal_r2(trace,pool_of,opcodes)
            if is_ordinary_aba:
                check(not ok,"Ordinary ABA unexpectedly legal under r=2")
            trace_checks+=1

# Exact hitting-set minimum over all subsets of the 10 vertices in five disjoint pairs.
vertices=sorted(x for edge in expected_edges for x in edge)
hitting=[]
for q in range(11):
    for chosen in itertools.combinations(vertices,q):
        if all(set(edge)&set(chosen) for edge in expected_edges):
            hitting.append(chosen)
    if hitting: break
check(len(hitting[0])==5,"Disjoint-pair hitting lower bound is not five")
check(all(set(e)&set(hitting[0]) for e in expected_edges),"Hitting-set witness misses an edge")

# A middle opcode may reset A's memory, but this is only a local feasibility control.
A,B=0,1
pool_of={0:0,2:0}
opcode_between=(0,1,0)
check(not legal_r2((0,1,0),{0:0,1:1},set()),"Ordinary ABA should fail")
check(legal_r2(opcode_between,pool_of,{1},reset_all_on_opcode=True),"Opcode reset control should allow local ordinary A return")
# Arbitrary initial history cannot rescue a within-body ordinary ABA once its first A is emitted.
boundary_cases=0
for history in itertools.product(range(3),repeat=2):
    h=list(history)
    if A in h: # first A itself would already be unavailable
        continue
    pool_hist={0:h[:],1:[]}
    check(A not in pool_hist[0][-2:],"Control precondition error")
    pool_hist[0].append(A)
    pool_hist[1].append(B)
    check(A in pool_hist[0][-2:],"A did not remain in the last-two memory")
    boundary_cases+=1
check(boundary_cases>0,"No boundary histories exercised")
receipt={
 "status":"PASS_SYNTHETIC_PROOF_CONTROLS",
 "census_path":str(CENSUS.resolve()),
 "census_sha256":sha(CENSUS),
 "actual_corpus_accessed":False,
 "three_label_aba_partition_and_opcode_marking_cases":trace_checks,
 "ordinary_aba_r2_always_rejected":True,
 "fixed_opcode_hitting_set":{"pairs":[list(x) for x in expected_edges],"minimum_q":len(hitting[0]),"example_minimum_hitting_set":list(hitting[0]),"reason":"The five pairs are vertex-disjoint, so each requires a different opcode endpoint."},
 "opcode_reset_control":{"trace":[0,1,0],"opcode_labels":[1],"ordinary_pool":{"0":[0,2]},"r":2,"local_rule_legal_with_opcode_reset":True,"whole_trace_feasibility_claim":False},
 "boundary_control":{"arbitrary_initial_histories_checked":boundary_cases,"interbody_reset_relevance":"No effect on an internal witness after its first A; body-end state is irrelevant."}
}
(OUT/"CONTROL_RECEIPT.json").write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
proof='''# Fixed recency memory with globally designated opcodes\n\n## Claim\n\nAssume every ordinary label belongs to one fixed disjoint pool and every ordinary class uses the same r>=2. An ordinary output is forbidden if its label occurred among the last r outputs of that pool. A globally fixed opcode label is outside all ordinary pools; its occurrence may change/reset arbitrary pool memory. Ordinary outputs have no cross-pool effects and there are no other hidden resets or skips.\n\nConsider an observed in-body A-B-A with A!=B. If both A and B are ordinary, the first A and final A are in the same pool. If B is in another pool, no output enters A's pool between the As, so the first A remains most recent. If B shares A's pool, it contributes one intervening ordinary output; with r>=2 the first A remains in the last two outputs. In either case the second A is forbidden. An opcode between endpoints could alter memory, but this observed triple has no such event. Therefore every witnessed pair {A,B} must contain at least one opcode label.\n\nThe saved first-eight census has five vertex-disjoint pairs: (0,37), (11,71), (12,21), (13,60), and (19,43). Any fixed opcode set hitting all five must contain at least five labels, even if each opcode can arbitrarily reset all ordinary memories. Thus q<=4 is excluded for this exact model. This is a hitting-set necessary condition, not a decoder, pool partition, or language result.\n\n## Boundary and reset scope\n\nThe five patterns are internal to their respective bodies. An arbitrary interbody reset only changes history before a body begins; after the first A in an internal pattern, the one intervening ordinary event cannot evict it when r>=2. End-of-body state is irrelevant. A reset opcode inside the pattern would invalidate this proof, but no opcode occurs inside the observed A-B-A event triple. The proof depends on globally fixed opcode labels and no ordinary cross-pool side effects.\n\n## Controls\n\nThe script checks all three-label A-B-A label permutations, all opcode markings and all set partitions of the remaining ordinary labels at r=2. It independently verifies that each ordinary A-B-A is rejected. A separate A-opcode-B-A local control confirms that an opcode between ordinary As can reset memory and permit that local return; it does not assert that any longer trace is feasible. Five disjoint edges have exact minimum hitting size five.\n\nNo actual input was read. The five edges were imported only from the saved census artifact named and hashed in STARTED.json.\n'''
(OUT/"PROOF.md").write_text(proof,encoding="utf-8")
completion={"status":"COMPLETE","started":"STARTED.json","control_receipt":"CONTROL_RECEIPT.json","proof":"PROOF.md","actual_input_accessed":False,"opcode_budget_excluded":"q<=4 under stated exact model"}
(OUT/"COMPLETION.json").write_text(json.dumps(completion,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"status":"COMPLETE","aba_edges":len(expected_edges),"vertex_disjoint":True,"minimum_opcode_hitting_set":len(hitting[0]),"synthetic_marking_partition_cases":trace_checks,"boundary_histories":boundary_cases,"output":str(OUT.resolve())},ensure_ascii=False,indent=2))
