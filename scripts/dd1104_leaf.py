"""Complete plaintext classes per two-letter hypothesis, frozen English selection."""
from dd1104_circuit import *
import numpy as np

def selector_prepare():
 meta=read(OLD/'SELECTOR1076.json');p=ROOT/meta['table']['path']
 if not p.exists():p=ROOT.with_name('NoitaEyePuzzle')/meta['table']['path']
 assert sha(p)==meta['table']['sha256']
 dest=G/'selector27.bin'
 if not dest.exists():dest.write_bytes(p.read_bytes())
 assert sha(dest)==meta['table']['sha256']
 write(R/'SELECTOR_BINDING1104.json',dict(rule=pin(OLD/'SELECTOR1076.json'),table=pin(dest),copied_from=str(p),frozen_training=True,order=5,A27_report_only=True))

_TABLE=None
def score(text):
 global _TABLE
 if _TABLE is None:_TABLE=np.memmap(G/'selector27.bin',dtype='<f8',mode='r')
 offsets={};off=0
 for n in range(1,6):offsets[n]=off;off+=27**n
 total=0.0
 for row in text:
  context=0
  for t,a in enumerate(row):
   n=min(5,t+1);context=(context*27+a)%(27**n);total+=float(_TABLE[offsets[n]+context])
 return total

def rank(witnesses):
 return sorted([dict(index=i,score=score(w['text']),tie=sum(w['text'],[]),key=canon([w['naming'],w['classmap']]))for i,w in enumerate(witnesses)],key=lambda z:(-z['score'],z['tie'],z['key']))

def finalize(o):
 # Production selector1076 never promotes a capped class census.
 ranked=rank(o['witnesses']);complete=o['status']=='COMPLETE'
 return dict(status='EMPTY'if complete and not ranked else'SELECTED'if complete else'UNRESOLVED',classes=len(ranked),ranked=ranked,selected=ranked[0]if complete and ranked else None,observed_top=ranked[0]if ranked else None,capped_classes_lower_bound=not complete)

def leaf(m,ct,pair,label,cap,limit,supplied=None,crib=None,given_classmap=None):
 o,c=solve(m,ct,label,cap=cap,limit=limit,supplied=supplied,given_classmap=given_classmap,crib=[list(pair)for _ in ct]if crib is None else crib,first=False)
 f=finalize(o);p=G/f'outputs/final_{label}.json';write(p,f)
 return dict(pair=list(pair),call=c,final=pin(p),status=f['status'],classes=f['classes'],selected=f['selected'],observed_top=f['observed_top'])

def global_top(rows):
 ranked=[];leaf_ranks=[]
 for r in rows:
  if r['status']=='SELECTED':
   f=read(ROOT/r['final']['path'])
   for z in f['ranked']:ranked.append(dict(**z,pair=r['pair'],output=r['call']['output']))
   leaf_ranks.append(dict(**r['selected'],pair=r['pair']))
 ranked.sort(key=lambda z:(-z['score'],z['tie'],z['key']));leaf_ranks.sort(key=lambda z:(-z['score'],z['tie'],z['key']))
 return dict(complete=all(r['status']!='UNRESOLVED'for r in rows)and len(rows)==729,top=ranked[0]if ranked else None,runner_up=ranked[1]if len(ranked)>1 else None,gap=ranked[0]['score']-ranked[1]['score']if len(ranked)>1 else None,leaf_ranks=leaf_ranks,selected_complete_leaves=len(leaf_ranks),missing_leaf_census=729-len(rows)+sum(r['status']=='UNRESOLVED'for r in rows))
if __name__=='__main__':selector_prepare()
