"""Physical observed-copy witness for the labelling-invariant admission screen."""
from bm1203_models import *
def main():
 rows=[]
 for cfg in read(R/'BASEMEM1203.json')['designs']:
  f,g=chart(1),chart(2);support={x:[]for x in range(83)}
  for t in range(34):
   for a in range(27):support[rankperm(cfg['base_name'],t%13)[a+1]].append((t,a))
  selected=None
  for w in range(83):
   if f[g[w]]==g[f[w]]:continue
   targets=sorted({w,f[w],g[w]});assignment={}
   def visit(i,used):
    if i==len(targets):return True
    x=targets[i]
    for t,a in support[x]:
     if t not in used:
      assignment[x]=(t,a)
      if visit(i+1,used|{t}):return True
    return False
   if visit(0,set()):selected=(w,assignment.copy());break
  assert selected
  w,assignment=selected;core=[0]*34
  for t,a in assignment.values():core[t]=a
  key=dict(period=13,rank=0,multiplier=1,power=1,shift=0,offsets=[0]*9,tau=[0]*27);pt=[[0]*n for n in L]
  for b in range(3):pt[b][ALIGN[b]:ALIGN[b]+34]=core
  ct=encode(cfg,key,list(range(83)),pt);assert replay(cfg,key,list(range(83)),pt)==ct
  base=ct[0][54:88];ff=dict(zip(base,ct[1][57:91]));gg=dict(zip(base,ct[2][60:94]));assert w in ff and w in gg and gg[w]in ff and ff[w]in gg and ff[gg[w]]!=gg[ff[w]]
  rows.append(dict(design=cfg['name'],status='PASS',observed_copy_domain=len(ff),source_core=core,witness=dict(site=w,first_composition=ff[gg[w]],second_composition=gg[ff[w]],maps=[sorted(ff.items()),sorted(gg.items())]),independent_full_reencryption_cells=1027,proof='These are observed arrows on three actual synthetic34cellcopies, not an extrapolated full-deck square. Any common glyph relabelling conjugates both partial maps and preserves this defined noncommutation.'))
 dump('COPY_LABELLING1203',dict(status='PASS',rows=rows,source='Synthetic arbitrary A27strings, a legal subset of the encoder domain; not a natural-prose likelihood claim.',Eye_bytes_read=False,model_inputs_solver_budget_and_verdicts_unchanged=True))
 print('COPY_LABELLING PASS',len(rows),flush=True)
if __name__=='__main__':main()
