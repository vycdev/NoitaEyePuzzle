"""Unchanged joined-prose and strict null laws, rebound to owned storage."""
from m88_1098_models import *
import urllib.request, unicodedata, ctypes
import numpy as np
defs(ROOT/'scripts/ct1085_sources.py',{'fetch'},globals())
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect','frozen_detect','closure','merged','getmaps','commutation'},globals())
defs(ROOT/'scripts/m87_1091_source.py',{'base_source','source_join','structural','measures','facts','build_detectors'},globals())
defs(ROOT/'scripts/ct1085_measure.py',{'loose_block_null'},globals())
defs(ROOT/'scripts/m87_1091_campaign.py',{'exclusion'},globals())
defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},globals())
_kernel=make_null
def make_null(m,parent,seed,truth=None):
 child,cert=_kernel(m,parent,seed,truth);cert.pop('all83parent_resets_excluded',None)
 cert['parent_plaintext_all_namings_excluded']=truth is not None and cert['parent_plaintext_exclusion'] is not None
 return child,cert
def sources(slot,label):
 path=R/f'{label}_SOURCE1098.json'
 if path.exists():return read(path)['books']
 res=read(R/'RESERVATIONS1098.json');inv=read(G/'freshness_1098_inventory.json');old=set(inv['hashes']);selected=[];rejected=[]
 for bid in res['reserved_ids'][80*slot:80*(slot+1)]:
  assert bid not in inv['ids'] and bid not in res['selector_training_ids']
  try:
   b=fetch(bid);assert not {b['raw']['sha256'],b['normalized']['sha256'],b['collapsed_sha256'],b['normalized_newline_sha256']}&old,'Source hash collision'
   selected.append(b);print('SOURCE',label,bid,b['title'].replace('\n',' '),flush=True)
   if len(selected)==4:break
  except Exception as e:rejected.append(dict(book=bid,error=repr(e)));print('SOURCE_SKIP',bid,repr(e),flush=True)
  write(path,dict(before_plants=True,slot=slot,books=selected,used_ids=[b['book'] for b in selected],rejected=rejected))
 write(path,dict(before_plants=True,slot=slot,books=selected,used_ids=[b['book'] for b in selected],rejected=rejected));assert len(selected)==4,'80 frozen source candidates exhausted'
 res['used_ids']=sorted(set(res['used_ids'])|{b['book'] for b in selected});write(R/'RESERVATIONS1098.json',res)
 checkpoint(label+' reserve four disjoint public prose books before plants');return selected
