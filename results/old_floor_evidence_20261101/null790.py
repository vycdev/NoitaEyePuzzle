print('790_NULL_AUDIT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from observe790 import *
OPEN=[24,24,24,5,9,5,20,20,20]
def main():
 clock('saved_null_validation_before');out={};hist=collections.Counter();counts=collections.Counter()
 for study,paths in PATHS.items():
  retained={};wanted={(a,i)for a in NULL[study]for i in range(16)}
  for folder in paths:
   for q in rows(folder/'packets.jsonl'):
    a=q['id'];i=q['index']
    if i>=16:continue
    if a+'_NULL'in NULL[study]:retained[q['trial'],a]=q
    if(a,i)not in wanted:continue
    parent=retained.pop((q['trial'],a.removesuffix('_NULL')));assert q['parent_hash']==parent['packet_hash'];assert q['source_hash']==parent['source_hash']
    assert q['packet_hash']==digest([q['trial'],q['id'],q['stage'],q['parent_hash'],q['S']]);assert parent['key_hash']==digest(parent['key']);assert parent['packet_hash']==digest([parent['trial'],parent['id'],parent['stage'],parent['key_hash'],parent['source_hash'],parent['S']])
    P=q['null_receipt']['P'];assert sorted(P)==list(range(83));_,hh,n=detect(parent['S'],True);mask=set()
    for h in hh[:n]:
     mask.update((h.i,p)for p in range(h.s,h.t));mask.update((h.j,p)for p in range(h.u,h.v))
    for b,(old,new)in enumerate(zip(parent['S'],q['S'])):
     assert collections.Counter(old)==collections.Counter(new);assert old[:OPEN[b]+1]==new[:OPEN[b]+1];assert all(x!=y for x,y in zip(new,new[1:]))
    for b,p in mask:assert q['S'][b][p]==P[parent['S'][b][p]]
    # Pairwise parent agreements in the protected positions survive the common
    # bijection; openings are fixed. This is not a claim that all accidental
    # equality outside protected positions survives.
    fixed_agree=sum(parent['S'][b][p]==q['S'][b][p]for b in range(9)for p in range(L[b]));hist[study+'/'+a+'/'+str(fixed_agree)]+=1;counts[study+'/'+a]+=1;wanted.remove((a,i))
  assert not wanted
 out=dict(status='PASS',packets=sum(counts.values()),coverage=counts,common_label_mask_and_histograms=True,fixed_opening_plus_one=True,parent_hashes=True,no_double=True,parent_unchanged_position_agreement_histogram=hist,scope='First16 balanced null packets per authorized own-null cell. All saved null row parent links checked in census; historical all-null channel replays are manifest-bound 782/787 VALIDATION. No null resampled. Common P on every parent detector endpoint preserves all protected isomorph/repeat blocks; outside protected blocks is not fixed.',source_plaintext='UNAVAILABLE: nulls are parent-matched ciphertext controls and are not asserted to have a model plaintext')
 save('NULL_VALIDATION.json',out);clock('saved_null_validation_checkpoint',packets=out['packets'])
if __name__=='__main__':main()
