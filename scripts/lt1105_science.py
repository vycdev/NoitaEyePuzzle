"""Pinned synthetic invariants, copied transport, and strict1084 null kernel."""
from lt1105_model import *
import ctypes,urllib.request,unicodedata
import numpy as np
CAP=30;LIMIT=65536;target_lcp=fork
# Only requested pure definitions, never import another task's directory globals.
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect','frozen_detect','closure','merged','getmaps','commutation'},globals())
defs(ROOT/'scripts/m87_1091_source.py',{'structural','measures','facts','build_detectors'},globals());transport_facts=facts
defs(ROOT/'scripts/m81_1054_model.py',{'facts'},globals());invariant_facts=facts
ns=dict(globals());nodes=[n for n in ast.parse((ROOT/'scripts/m81_1054_model.py').read_text()).body if (isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='COPIES' for t in n.targets)) or (isinstance(n,ast.AugAssign) and isinstance(n.target,ast.Name) and n.target.id=='COPIES')];exec(compile(ast.Module(body=nodes,type_ignores=[]),'all18copies1105','exec'),ns);COPIES=ns['COPIES'];assert len(COPIES)==18
# Truth-free strict null construction has no dependency on exclusion.
defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},globals())
def locate(relative):
 p=ROOT/relative
 if p.exists():return p
 for lane in range(1,16):
  root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}');p=root/relative
  if p.exists():return p
 raise FileNotFoundError(relative)
def exposed():
 old=read(ROOT/'results/banksweep_1094_20261106/FAMILY_INPUT_SEAL1094.json');out=[]
 for c in old['cases'][:2]:
  p=locate(c['answer']['path']);assert sha(p)==c['answer']['sha256'];a=read(p);out.append(dict(text=a['plaintext'],naming=a['naming'],book=c['book'],answer=pin(p),already_exposed=True))
 return out
