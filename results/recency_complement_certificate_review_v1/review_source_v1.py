#!/usr/bin/env python3
"""Read-only pinned artifact introspection for complement certificate review."""
import hashlib,json
from pathlib import Path
BASE=Path(__file__).resolve().parents[2]
PINS={
 "catalog":("results/recency_complement_root_v1/actual/result.json","047959c26b6c998563300ead4541ad7cd09069505b6936ebf6acd9e3b7623d87"),
 "packing":("results/recency_complement_packing_v1/RESULT.json","9af6279e5322955bb15e5191697f99260ae476ff7dd17f0889cb2b999bfb7be9")}
def shape(v):
 if isinstance(v,dict): return {k:shape(x) for k,x in list(v.items())[:40]}
 if isinstance(v,list): return {"type":"list","len":len(v),"sample":shape(v[0]) if v else None}
 return v if isinstance(v,(str,int,float,bool)) or v is None else type(v).__name__
def main():
 for name,(rel,expected) in PINS.items():
  p=BASE/rel; actual=hashlib.sha256(p.read_bytes()).hexdigest()
  assert actual==expected,(name,actual,expected)
  obj=json.loads(p.read_text(encoding="utf-8"))
  print(name,json.dumps(shape(obj),ensure_ascii=False))
if __name__=="__main__": main()
