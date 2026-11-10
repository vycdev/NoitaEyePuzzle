"""Concrete sufficient source premises if fixed background blocks every repair."""
from cr1257_sat import *
from cr1257_exact import canonical,abelian_propagate

def run():
 clock('background_certificate_before');ws,q=geometry();ct=eye();rows=[]
 for tag in ('S3','U'):
  fits=[read(G/f'eye_final_{tag}_comm_{drops}.json')for drops in (True,False)]
  if not any(r.get('infinite')for r in fits):continue
  base=q[tag]['background'];kept=list(range(len(base)));beg=time.monotonic();calls=0
  initial=Instance(ct,[],base).oracle(only=set(),mode=4)
  if initial['cores']:
   for k in list(kept):
    if time.monotonic()-beg>120:break
    trial=[i for i in kept if i!=k];r=Instance(ct,[],[base[i]for i in trial]).oracle(only=set(),mode=4);calls+=1
    if r['cores']:kept=trial
   reduced=[base[i]for i in kept];cl=closed_maps(ct,[],reduced);sq=squares(cl['classes'])if cl['survives']else None;prop=abelian_propagate(canonical(cl['classes']),83)if cl['survives']and not sq['failed']else None
   assert not cl['survives']or sq['failed']or prop['status']=='INFEASIBLE','BACKGROUND_KERNEL_NOT_INDEPENDENTLY_VERIFIED'
   cert=dict(tag=tag,source_premise_indices=kept,source_equalities=reduced,original_background_equalities=len(base),reduced_background_equalities=len(kept),greedy_calls=calls,minimum_claim=False,closed_maps=cl,squares=sq,commuting_propagation=prop,scope='These fixed source-equality premises alone have no commuting copy-map extension. No candidate window or split assumption is needed. They remain source hypotheses; this is not an unconditional cipher-family exclusion.')
  else:cert=dict(tag=tag,source_equalities=base,scope='Full fixed background was ruled out by exact global(b); local propagation does not reduce its source premises.',original_exact_results=[r.get('extensions',{})for r in fits])
  p=G/f'background_certificate_{tag}.json';write(p,cert)
  # Keep the entire independently replayed small certificate when compact.
  if p.stat().st_size<900000:write(R/f'BACKGROUND_{tag}.json',cert)
  else:dump('BACKGROUND_'+tag,dict(tag=tag,source_equalities=cert['source_equalities'],bulk=pin(p,False),scope=cert['scope']))
  rows.append(dict(tag=tag,source_equalities=cert['source_equalities'],bulk=pin(p,False)));clock('background_certificate_checkpoint',tag=tag,premises=len(cert['source_equalities']))
 dump('BACKGROUND_CERTIFICATES',dict(rows=rows));clock('background_certificate_complete',layouts=len(rows))
if __name__=='__main__':run()
