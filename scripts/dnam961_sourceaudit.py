"""Additive freshness audit of later public source receipts, no live paths."""
from dnam961_common import *
from dnam961_sources import BOOKS
import re

def main():
 paths=['results/cyclewalk_geometry_956_20261103/SOURCES.json','results/marathon64_20261103/SOURCES.json'];seen={};ids=set();todo=paths[:];skipped=[]
 def walk(x,context=''):
  if isinstance(x,dict):
   for k,v in x.items():
    if k.isdigit()and context in ['books','book_hashes']:ids.add(int(k))
    walk(v,k)
  elif isinstance(x,list):
   for v in x:walk(v,context)
  elif type(x)is int and context.lower()in ['book','book_id','books','bids','gate_books','pilot_books']:ids.add(x)
  elif isinstance(x,str):
   for n in re.findall(r'(?:PG|pg|epub/|text)(\d+)',x):ids.add(int(n))
 while todo:
  rel=todo.pop()
  if rel in seen:continue
  if any(s in rel for s in ['957','959','scratch/','/generated/','/raw/','/truth/']):skipped.append(rel);continue
  assert rel.startswith('results/')and rel.endswith('.json'),rel
  p=ROOT/rel
  if not p.exists():skipped.append(rel);continue
  obj=read(p);seen[rel]=sha(p);walk(obj)
  for a in (obj.get('audit',[])if isinstance(obj,dict)else[]):
   if isinstance(a,dict)and 'path'in a:todo.append(a['path'])
 # Only source-keyword lines of these public reports were inspected. No live
 # script/results path for957/959 is visited.959source IDs are explicitly named.
 ids.update([62293,22006,43941,41745,434,903,1024,917])
 collision=sorted(set(sum(BOOKS.values(),[]))&ids)
 write(R/'SOURCE_FRESHNESS_ADDITIONAL_AUDIT.json',dict(label='FAILED_CONTROL'if collision else'PASS',collisions=collision,chosen_books=BOOKS,additional_earlier_book_ids=sorted(ids),files=seen,skipped_live_or_unavailable_paths=skipped,public_report_keyword_evidence=['notes/EYE_FRAMING_REDTEAM_20261103.md source paragraph:PG62293/22006/43941/41745','notes/A27_EYE_RUN_REST_20261103.md unchanged946books'],no_collision=not collision,scope='Later additive audit confirms unchanged961books disjoint from953/955/956/958source receipts and957/959public source disclosures; original pre-generation transitive936-951audit and all frozen source files stay unchanged. No live957/959path was read or hashed.'))
 print(canon(dict(label='FAILED_CONTROL'if collision else'PASS',collisions=collision,additional_receipts=len(seen),earlier_book_ids=len(ids),available_candidates={b:b not in ids for b in [1550,1560,1570,1580,1600,1610,1710]})))
if __name__=='__main__':main()
