"""Exact parent-source certificate and unchanged1084 strict block null law."""
from pd1143_drive_models import *
import ctypes,numpy as np
from pd1143_nulls import prepare
from pd1143_nulls import independent_detect

def parent_exclusion(d,pt,child):
    assigned={};witness={};B=bank(d['bank_recipe'])
    for b,(row,cy) in enumerate(zip(pt,child)):
        hist=row if d['source']=='P' else [raw(g,b,t) for t,g in enumerate(cy)]
        for t,(a,g) in enumerate(zip(row,cy)):
            p=driven_phase(d,b,t,hist);z=raw(g,b,t);k=(z-B[a])%83
            atom=dict(body=b,clock=t,glyph=g,source_rank=a,required_offset=k)
            if p in assigned and assigned[p]!=k:return dict(phase=p,conflict=[witness[p],atom],all83Pkeys_excluded=True,proof='Given the complete candidate source (P) or observed earlier normalized glyphs(C/E), both cells demand different values of the same paid dial. No possible key encodes the parent source as this null.')
            assigned[p]=k;witness[p]=atom
    return None

def strict_null(d,parent,seed,truth=None):
    ns=dict(globals(),exclusion=lambda m,pt,ct:parent_exclusion(d,pt,ct))
    defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},ns)
    return ns['make_null'](None,parent,seed,truth=truth)
