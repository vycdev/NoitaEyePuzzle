#!/usr/bin/env python3
"""Frozen generic comparison adapter: select and normalize JSON/JSONL fields."""
import argparse,json,collections,sys

def read(path):
 with open(path) as f:
  if path.endswith('.jsonl'):return [json.loads(x) for x in f if x.strip()]
  return json.load(f)
def pick(obj,path):
 for part in path.split('.') if path else []:
  if part=='*':return [pick(x,'.'.join(path.split('.')[path.split('.').index(part)+1:])) for x in (obj.values() if isinstance(obj,dict) else obj)]
  obj=obj[int(part)] if isinstance(obj,list) else obj[part]
 return obj
def norm(v):return json.dumps(v,sort_keys=True,separators=(',',':'))
def compare(left,right,lp='',rp='',unordered=False):
 a=pick(left,lp);b=pick(right,rp)
 if unordered:
  aa=collections.Counter(norm(x) for x in a);bb=collections.Counter(norm(x) for x in b)
  return {'equal':aa==bb,'left_count':sum(aa.values()),'right_count':sum(bb.values()),'only_left':list((aa-bb).elements())[:3],'only_right':list((bb-aa).elements())[:3]}
 return {'equal':a==b,'left':a if a!=b else None,'right':b if a!=b else None}
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('left');ap.add_argument('right');ap.add_argument('--lp',default='');ap.add_argument('--rp',default='');ap.add_argument('--unordered',action='store_true');z=ap.parse_args()
 out=compare(read(z.left),read(z.right),z.lp,z.rp,z.unordered);print(json.dumps(out,indent=2));sys.exit(0 if out['equal'] else 1)
