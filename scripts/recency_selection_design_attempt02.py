import hashlib, itertools, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "recency_selection_design_v1" / "attempt_02"
SOURCES = [ROOT / "notes" / "HOMOPHONES.md", ROOT / "results" / "recency_selection_design_v1" / "DESIGN.md"]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
started = {"status":"STARTED", "scope":"Proof/control only; synthetic traces, no puzzle corpus access.", "model":"Fixed disjoint per-class pools; each class occurrence emits one pool symbol absent from last r emitted pool symbols; no reset or hidden skipped outputs.", "sources":[{"path":str(p.resolve()),"sha256":sha(p)} for p in SOURCES]}
(OUT / "STARTED.json").write_text(json.dumps(started, indent=2)+"\n", encoding="utf-8")

# Enumerate set partitions by restricted-growth strings.
def rgs(n):
    if n == 0:
        yield ()
        return
    a=[0]*n
    def rec(i,m):
        if i==n:
            yield tuple(a); return
        for x in range(m+2):
            a[i]=x
            yield from rec(i+1,max(m,x))
    yield from rec(1,0)

def pool_projection_ok(word, part, r):
    for c in set(part):
        pool={i for i,x in enumerate(part) if x==c}
        proj=[x for x in word if x in pool]
        for i in range(len(proj)):
            for j in range(i+1, min(len(proj), i+r+1)):
                if proj[i] == proj[j]:
                    return False
    return True

# Fact A: any repeated A at global distance d<r is impossible, across every partition.
checks_gap=0
for n in range(1,7):
  for w in itertools.product(range(3), repeat=n):
    for r in (1,2,3):
      for i in range(n):
       for j in range(i+1,n):
        if w[i]==w[j] and j-i-1<r:
         for p in rgs(3):
          assert not pool_projection_ok(w,p,r)
          checks_gap+=1
# Fact B: for r=1, ABA forces B in A's pool.
checks_aba=0
for a,b in itertools.product(range(3), repeat=2):
 if a==b: continue
 w=(a,b,a)
 for p in rgs(3):
  if pool_projection_ok(w,p,1):
   assert p[a]==p[b]
   checks_aba+=1
# Fact C: any no-adjacent-equal word is legal at r=1 in one pool.
checks_single_pool=0
for n in range(1,8):
 for w in itertools.product(range(3), repeat=n):
  if all(w[i]!=w[i-1] for i in range(1,n)):
   assert pool_projection_ok(w, (0,0,0), 1)
   checks_single_pool+=1
# Synthetic physical sampling: multi-body concatenated traces, no reset. Validate selected class streams.
physical=[]
for r,bodies in [(1,[(0,1,0,1),(2,0,2)]),(2,[(0,1,2,0,1,2),(3,0,1,2,3)]),(3,[(0,1,2,3,0),(4,0,1,2,3,4)])]:
  joined=tuple(x for body in bodies for x in body)
  # One shared pool demonstrates the stated whole-trace controls.
  ok=pool_projection_ok(joined, (0,) * (max(joined)+1), r)
  expected=(r != 3)
  assert ok==expected, (r, joined, ok)
  physical.append({"r":r,"synthetic_bodies":[list(x) for x in bodies],"joined_trace":list(joined),"expected_legal":expected,"observed_legal":ok,"reset_between_bodies":False})
receipt={"status":"complete","exhaustive":{"alphabet_size":3,"word_lengths":"1..6","r_values":[1,2,3],"global_return_gap_partition_checks":checks_gap,"ABA_partition_checks":checks_aba,"one_pool_no_adjacent_word_checks":checks_single_pool},"physical_sampling_controls":physical,"actual_data_used":False,"claims":{"global_return_with_d_intervening_events_impossible_if_d_lt_r":True,"r1_ABA_forces_same_pool":True,"one_pool_r1_accepts_every_no_adjacent_repeat_word":True,"decoder_recovered":False}}
(OUT / "CONTROL_RECEIPT.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
(OUT / "PROOF.md").write_text('''# Attempt 02: return-gap theorem\n\nFor a fixed symbol A, every occurrence belongs to its one fixed pool. Between two global A occurrences with d ciphertext events in between, at most d pool outputs can intervene, since some intervening events may belong to other pools. If d<r, fewer than r prior pool emissions separate the two A outputs, so the second A is still in the forbidden last-r memory. This holds for every pool partition.\n\nFor r=1 and global pattern A B A with A != B, if B is outside A's pool then projection onto A's pool is A A, which violates the rule. Thus B must share A's pool. Conversely, put every symbol in one pool: a word is legal under r=1 exactly when it has no adjacent equal symbols. Therefore this broad encoder accepts every such word and cannot identify plaintext or be rejected by any at-most-K pool bound with K>=1.\n\nThe script exhaustively checked all length-1..6 words over three labels, all set partitions of the three-label alphabet, and r=1,2,3 for the universal gap theorem; it also checked ABA forcing and one-pool r=1 sufficiency. Synthetic multi-body controls concatenate bodies without resetting state. No actual corpus was accessed.\n''',encoding="utf-8")
print(json.dumps({"started":str((OUT/"STARTED.json").resolve()),"receipt":str((OUT/"CONTROL_RECEIPT.json").resolve()),"source_hashes":started["sources"],"counts":receipt["exhaustive"]},indent=2))

