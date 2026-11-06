"""Synthetic/committed-fact applicability refinement; never imports Eye data."""
from m94_1131_language import *
def main():
 clock('core_applicability_refinement_before');facts=read(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json')['union_facts'];model='SINGLETON_CLOCK';rows=[];survivors=[]
 # Old ring equations do not transfer. The two chart-context indices DO
 # restrict which physical neighbouring-clock pairs could have supplied an
 # edge. Preserve that information in a necessary existential-edge screen.
 for k in range(4):
  maps={};banks=site_banks(model,k,L)
  for b,l in enumerate(L):
   for t in range(l-1):
    ctx=(0 if t<49 else b,0 if t+1<49 else b)
    mat=maps.setdefault(ctx,np.zeros((83,83),dtype=np.bool_))
    mat[np.ix_(banks[b][t],banks[b][t+1])]=True
  keys=[(u,v) for u in range(1,83) for v in range(83)];pos=np.array([[(pow(u,-1,83)*(g-v))%83 for g in range(83)] for u,v in keys],dtype=np.int16);ok=np.ones(len(keys),dtype=np.bool_);ret=[]
  for fact in facts:
   g,h,c,d=fact['edge'];assert 0<=g<83 and 0<=h<83
   mat=maps.get((c,d),np.zeros((83,83),dtype=np.bool_));ok&=mat[pos[:,g],pos[:,h]];ret.append(int(ok.sum()))
  found=[(k,*keys[i]) for i in np.flatnonzero(ok)];survivors.extend(found);rows.append(dict(k=k,retained=len(found),after_each_fact=ret))
  # Every surviving key, if any, has an independent literal two-emission
  # witness for every edge. No common source sequence is inferred.
  for key in found:
   u,v=key[1:]
   for fact in facts:
    g,h,c,d=fact['edge'];witness=False
    for b,l in enumerate(L):
     for t in range(l-1):
      if (0 if t<49 else b,0 if t+1<49 else b)!=(c,d):continue
      left=[a for a in range(27) if literal2(model,key,[[] for _ in range(b)]+[[0]*t+[a]])[b][-1]==g]
      if not left:continue
      right=[a for a in range(27) if literal2(model,key,[[] for _ in range(b)]+[[0]*(t+1)+[a]])[b][-1]==h]
      if right:witness=True;break
     if witness:break
    assert witness
 write(R/'CORE_APPLICABILITY_REFINEMENT1131.json',dict(model=model,status='EXISTENTIAL_EDGES_OPEN' if survivors else 'EXISTENTIAL_EDGES_EMPTY',facts=241,key_domain=27224,surviving_keys=len(survivors),rows=rows,scope='Necessary per-edge existence over all physical clocks consistent with old chart-context tags; no old ring equation, inferred copied plaintext or raw packet used. Different facts may use different source histories. OPEN is not joint whole-packet feasibility.',ordering_disclosure='The initial applicability receipt correctly refused old ring UNSAT transfers but did not apply the retained chart-context tags as existential physical-edge constraints to this stateless design. This refinement is computed after the frozen Eye census and is labelled posthoc; it is not retrospectively credited to admission or power.',read_paths=['results/derive_1125_20261106/CORE_INPUTS1125.json'],Eye_packet_reads=0))
 clock('core_applicability_refinement_complete',survivors=len(survivors));checkpoint('posthoc committed core applicability refinement without Eye reread')
if __name__=='__main__':main()
