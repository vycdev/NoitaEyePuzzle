#!/usr/bin/env python3
"""Independent pinned certificate audit; reads saved JSON artifacts only."""
import hashlib,json
from pathlib import Path
BASE=Path(__file__).resolve().parents[3]
PINS={
 "catalog":("results/recency_complement_root_v1/actual/result.json","047959c26b6c998563300ead4541ad7cd09069505b6936ebf6acd9e3b7623d87"),
 "packing":("results/recency_complement_packing_v1/RESULT.json","9af6279e5322955bb15e5191697f99260ae476ff7dd17f0889cb2b999bfb7be9")}
def load_pinned(name):
 rel,expected=PINS[name]; p=BASE/rel
 got=hashlib.sha256(p.read_bytes()).hexdigest()
 assert got==expected,(name,got,expected)
 return json.loads(p.read_text(encoding="utf-8"))
def canonical(p): return tuple(sorted(map(int,p)))
def main():
 cat=load_pinned("catalog"); lp=load_pinned("packing")
 assert cat["status"]=="COMPLETE" and cat["tested"]==95367
 eligible=cat["eligible_pools"]
 expected_counts={"1":2,"2":7,"3":52}
 assert {k:len(v) for k,v in eligible.items()}==expected_counts
 candidates=[canonical(p) for k in ("1","2","3") for p in eligible[k]]
 assert len(candidates)==61 and len(set(candidates))==61
 order=[canonical(p) for p in lp["pool_order"]]
 assert lp["candidate_count"]==61 and len(order)==61 and len(set(order))==61
 assert set(order)==set(candidates),"LP order does not cover exactly the full eligible catalog"
 dual=[int(x) for x in lp["dual"]]
 assert len(dual)==83 and all(x>=0 for x in dual)
 dual_sum=sum(dual); assert dual_sum==15
 slacks=[]
 for p in candidates:
  weight=sum(dual[x] for x in p); threshold=4-len(p)
  assert weight>=threshold,(p,weight,threshold)
  slacks.append(weight-threshold)
 primal=[int(x) for x in lp["primal"]]
 assert len(primal)==61 and all(x in (0,1) for x in primal)
 selected=[order[i] for i,x in enumerate(primal) if x==1]
 witness=[canonical(p) for p in lp["packing_witness"]]
 assert len(selected)==len(witness)==8 and set(selected)==set(witness)
 used=set()
 for p in selected:
  assert set(used).isdisjoint(p),(p,used)
  used.update(p)
 primal_weight=sum(4-len(p) for p in selected)
 assert primal_weight==15
 assert lp["integer_optimum_certified"] is True
 assert lp["certified_packing_upper_bound"]=="15"
 assert lp["observed_class_upper_bound"]==24
 derived=(83+15)//4
 assert derived==24
 result={
  "status":"COMPLETE_INDEPENDENT_SAVED_CERTIFICATE_AUDIT",
  "input_pins":{name:{"path":rel,"sha256":expected} for name,(rel,expected) in PINS.items()},
  "catalog":{"status":cat["status"],"tested":cat["tested"],"eligible_counts":expected_counts,
             "eligible_candidate_count":len(candidates)},
  "lp":{"status":lp["status"],"candidate_count":lp["candidate_count"],
        "pool_order_matches_full_eligible_family":True,"candidate_coverage":"all 61 eligible pools checked",
        "dual":{"length":len(dual),"all_nonnegative_integers":True,"sum":dual_sum,
                "candidate_inequalities_checked":len(candidates),"minimum_slack":min(slacks)},
        "primal":{"entries":len(primal),"integral_binary":True,"selected_sets":len(selected),
                  "selected_subsets_catalog_eligible":True,"selected_subsets_pairwise_disjoint":True,
                  "packing_weight":primal_weight},
        "exact_integer_W":15},
  "bound":{"formula":"floor((83 + W)/4)","W":15,"result":derived},
  "limits":["Audit covers saved certificate consistency only; the eligible-catalog result's own correctness is assumed/pinned, not independently recounted from raw data here.",
            "The bound does not establish a full 24-class partition or attainability.",
            "No raw ciphertext, actual Eye input, private fixture, or ninth message was read."]}
 out=Path(__file__).resolve().parent/"AUDIT_RESULT.json"
 with out.open("x",encoding="utf-8",newline="\n") as f: json.dump(result,f,indent=2); f.write("\n")
 print(json.dumps(result,indent=2))
if __name__=="__main__": main()
