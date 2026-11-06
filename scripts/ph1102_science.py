"""Pinned synthetic source, observable screen and strict1084 puzzle nulls."""
from ph1102_models import *
import ctypes, urllib.request, unicodedata
import numpy as np
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect','frozen_detect','closure','merged','getmaps','commutation'},globals())
defs(ROOT/'scripts/m87_1091_source.py',{'base_source','source_join','structural','measures','facts','build_detectors'},globals())
transport_facts=facts
defs(ROOT/'scripts/m81_1054_model.py',{'facts'},globals())
invariant_facts=facts
target_lcp=fork
ns=dict(globals());tree=ast.parse((ROOT/'scripts/m81_1054_model.py').read_text());nodes=[n for n in tree.body if (isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='COPIES' for t in n.targets) or isinstance(n,ast.AugAssign) and isinstance(n.target,ast.Name) and n.target.id=='COPIES')];exec(compile(ast.Module(body=nodes,type_ignores=[]),'copies1054','exec'),ns);COPIES=ns['COPIES']
defs(ROOT/'scripts/ct1085_sources.py',{'fetch'},globals())
defs(ROOT/'scripts/m87_1091_campaign.py',{'exclusion'},globals())
defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},globals())
_kernel=make_null
def make_null(m,parent,seed,truth=None):
 child,cert=_kernel(m,parent,seed,truth);cert.pop('all83parent_resets_excluded',None);cert['parent_plaintext_all_namings_excluded']=truth is not None and cert['parent_plaintext_exclusion'] is not None;return child,cert
def motif(ct):
 out=[]
 for b in range(len(ct)):
  for c in range(len(ct)):
   if b==c:continue
   for t in range(min(48,len(ct[b]),len(ct[c])-1)):
    if ct[b][t]==ct[c][t+1]:out.append([b,t,c,t+1,ct[b][t]])
 return out
