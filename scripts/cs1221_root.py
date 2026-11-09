"""Clean-room necessary puzzle filter, with explicit finite-memory tie history."""
from cs1221_engine import *
defs(ROOT/'scripts/ic1219_root.py',{'host_states','occupied','hall','keyroot'},globals())
def copy_arcs(d,ct):
 arcs=[]
 for a,b,offsets in copy_offsets(d):
  mapping={};inv={}
  for off in offsets:
   g,h=ct[a][ALIGN[a]+off],ct[b][ALIGN[b]+off]
   if(g in mapping and mapping[g]!=h)or(h in inv and inv[h]!=g):return None,dict(constraint='S2c_COPY_NOT_ISOMORPHIC',bodies=[a,b],offset=off)
   mapping[g]=h;inv[h]=g
  ta=chart(d.get('chart','IDENTITY'),a);tb=chart(d.get('chart','IDENTITY'),b);ia=[0]*83
  for z,v in enumerate(ta):ia[v]=z
  perm=tuple(tb[ia[v]]for v in range(83));ip=[0]*83
  for z,v in enumerate(perm):ip[v]=z
  for g,h in mapping.items():arcs.append((g,h,perm,tuple(ip),a,b))
 return arcs,None

def root(d,ct,all_keys=False):
 tick=time.monotonic();cert=copy_certificate(dict(host=d,ct=ct,ties=ties()))
 if cert:return dict(status='REJECTS',seconds=time.monotonic()-tick,keys_tested=0,rows=[cert|dict(status='REJECTS')],complete_exclusion=True)
 arcs,error=copy_arcs(d,ct)
 if error:return dict(status='REJECTS',seconds=time.monotonic()-tick,keys_tested=0,rows=[error|dict(status='REJECTS')],complete_exclusion=True)
 rows=[]
 for k in d['orientation_keys']:
  r,_=keyroot(d,k,ct,arcs);rows.append(r)
  if r['status']=='SURVIVES'and not all_keys:break
 ok=any(x['status']=='SURVIVES'for x in rows);return dict(status='SURVIVES'if ok else'REJECTS',seconds=time.monotonic()-tick,keys_tested=len(rows),rows=rows,complete_exclusion=not ok)
