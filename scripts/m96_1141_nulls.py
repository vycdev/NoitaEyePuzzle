"""Unchanged1084strict null kernel; exact phase-parent exclusion adapter."""
from m96_1141_models import *
import ctypes,numpy as np
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals())
def prepare():
    import shutil
    shutil.copyfile(G/'metrics.dylib',G/'independent.dylib')
def parent_exclusion(d,pt,child):
    assigned={};witness={};B=bank(d['bank_recipe'])
    for b,(row,cy) in enumerate(zip(pt,child)):
        inv={v:i for i,v in enumerate(chart(b))}
        for t,(a,g) in enumerate(zip(row,cy)):
            z=g if t<49 else inv[g];p=phase(d,b,t);k=(z-B[a])%83
            atom=dict(body=b,clock=t,glyph=g,source_rank=a,required_offset=k)
            if p in assigned and assigned[p]!=k:return dict(phase=p,conflict=[witness[p],atom],all83Pkeys_excluded=True,proof='The same paid dial must equal two distinct residues; no other dials or naming remain.')
            assigned[p]=k;witness[p]=atom
    return None
def strict_null(d,parent,seed,truth=None):
    ns=dict(globals(),exclusion=lambda m,pt,ct:parent_exclusion(d,pt,ct))
    defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},ns)
    return ns['make_null'](None,parent,seed,truth=truth)
