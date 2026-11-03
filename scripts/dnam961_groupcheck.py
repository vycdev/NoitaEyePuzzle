"""Output compression catalogue equality; no search behavior changes."""
from dnam961_native import *
from dnam961_groups import verify_groups,legal_count

def main():
 clock('stage2_groupcheck_before');start=time.monotonic();ph=Physical();rows=[]
 for A in [30,27]:
  for ri,rule in enumerate(RULES):
   plain=split([random.Random(961020000+A*10000+ri*2000+j).randrange(A)for j in range(1027)]);k=[0,1,0,1,0,1,11,39]
   for name in IDS:
    q=parameters(name)[-1];ct=ph.encrypt(A,rule,plain,k,name,q);e=LayoutEngine(A);g=LayoutEngine(A,grouped=True);ls,st=e.labels(ct,rule,name,q);raw=e.one(ct,ls,rule,name,q,domain=2,cap=15);packed=g.one(ct,ls,rule,name,q,domain=2,cap=15);assert not raw['capped']and not packed['capped']
    expanded=[dict(key=kk,q=h['q'],plaintext=h['plaintext'])for h in packed['hits']for kk in h['group_keys']];assert signature(raw['hits'])==signature(expanded);cert=verify_groups(packed,A,rule,name,ct,ph)
    rows.append(dict(A=A,rule=rule,layout=name,keys=legal_count(packed),physical_classes=len(packed['hits']),catalogue_equal=True,certificate=cert))
 write(R/'GROUP_COMPRESSION.json',dict(label='PASS',rows=rows,method='Exact sufficient action residues and complete initial-deck equality. Every key still emitted/counted; only identical physical effects share one1027-character text record. Native pruning/ranks/caps untouched.',proof=dict(T1='word unchanged',B2='word unchanged',H2='a+w[a%6] modulo12 fixes interleave count',H3='first3 w modulo3, last3 w modulo4 fix every marker move',B3='w modulo13 fixes14/13 circle pairings',L1='(w[j]+w[0]) modulo16 fixes all bit-reversed orderings')))
 x=read(R/'ENGINE_EQUIVALENCE.json');x['group_compression_receipt_sha256']=sha(R/'GROUP_COMPRESSION.json');write(R/'ENGINE_EQUIVALENCE.json',x);charge('stage2_group_compression_control',time.monotonic()-start);clock('stage2_groupcheck_checkpoint')
if __name__=='__main__':main()
