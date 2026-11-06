"""Conditional fallback: sound opening-local feasibility, never a full decode."""
from op1099_local_solver import *
SHAPE9=[2,2,2,5,9,5,9,9,9]
SHAPE5=[min(5,n)for n in SHAPE9]

def crib_of(values,shape):return [list(values[:min(n,len(values))])for n in shape]

def prefix_conflict(m,ct,crib):
 # Known source prefixes determine physical origin sites without any naming key.
 bysite={};byglyph={};h=classes(m)
 for b,row in enumerate(crib):
  origins=list(range(m['n']))
  for t,a in enumerate(row):
   site=origins[m['bank'][a]];g=ct[b][t];here=dict(body=b,offset=t,letter=a,site=site,glyph=g)
   if site in bysite and bysite[site]['glyph']!=g:return dict(kind='one_site_two_glyphs',first=bysite[site],second=here)
   if g in byglyph and byglyph[g]['site']!=site:return dict(kind='one_glyph_two_sites',first=byglyph[g],second=here)
   bysite[site]=here;byglyph[g]=here;old=origins[:];origins=[old[x]for x in m['actions'][h[a]]]
 return None

def local(m,ct,values,shape,label,cap=1.0,lookahead=8):
 crib=crib_of(values,shape);window=max(shape)+lookahead;packet=[r[:window]for r in ct];tick=time.monotonic();proof=prefix_conflict(m,packet,crib)
 if proof is not None:
  row=dict(label=label,values=list(values),shape=shape,window=window,status='EMPTY',mechanism='literal_known_prefix_origin_collision',proof=proof,seconds=time.monotonic()-tick,call=None)
 else:
  o,c=local_solve(m,packet,label,cap=cap,limit=1,crib=crib,first=True)
  row=dict(label=label,values=list(values),shape=shape,window=window,status='EMPTY'if o['status']=='COMPLETE'and not o['witnesses']else'LOCAL_SAT'if o['witnesses']else'UNRESOLVED',mechanism='exact_truncated_circuit_parity_first',proof=None,seconds=time.monotonic()-tick,call=c)
 with(G/'local_checks.jsonl').open('a')as f:f.write(canon(row)+'\n')
 return row

def assert_fallback():assert read(R/'PILOT1099.json')['status']=='PAIR_WALL','Fallback only after sealed Stage2wall'

if __name__=='__main__':raise SystemExit('Use the conditional local-control and pilot drivers.')
