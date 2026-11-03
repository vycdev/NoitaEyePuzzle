"""Independently recount every Eye search and each conditional null invariant."""
from b2e964_own import *
setup()
from b2e964_recount import search_audit
from a27_speed946_common import L,OFF,TREE,digest,alphabet
from collections import Counter

def main():
 checkpoint('B2_final_recount_before');tic=time.monotonic();base=G/'eye_B2';res=read(base/'RESULT.json');parent=read(G/'EYE_INPUT.json')['ciphertext'];rows=[]
 if not(base/'NULL_CERTIFICATES.json').exists():
  assert not res.get('parent_fit');save(R/'EYE_NULL_CERTIFICATES_B2.json',dict(passed=False,label=res['label'],details=res));save(R/'EYE_RESULT_B2.json',dict(**res,reading_verdict='Parent search blocked before fitting',independent_recount=False));charge('B2_blocked_null_recount',time.monotonic()-tic);return
 certs=read(base/'NULL_CERTIFICATES.json')
 assert certs['all_before_fitting']and certs['parent_sha256']==digest(parent)
 for i,c in enumerate(certs['rows']):
  child=read(base/f'NULL{i}.json')['ciphertext'];flat=sum(parent,[]);out=sum(child,[]);mask=[0]*1027;fixed=[0]*1027
  assert c['seed']==964900000+i and c['parent_sha256']==digest(parent)and c['null_sha256']==digest(child)
  for b,n in enumerate([24,24,24,5,9,5,20,20,20]):
   for t in range(n+1):fixed[OFF[b]+t]=1
  assert len(c['blocks'])==c['detected_parent_blocks']==18
  for h in c['blocks']:
   for b,t in [(h['i'],h['s']-1),(h['i'],h['t']),(h['j'],h['u']-1),(h['j'],h['v'])]:
    if 0<=t<L[b]:fixed[OFF[b]+t]=1
   for t in range(h['n']):mask[OFF[h['i']]+h['s']+t]=mask[OFF[h['j']]+h['u']+t]=1
   x=child[h['i']][h['s']:h['t']];y=child[h['j']][h['u']:h['v']];f={};back={}
   for a,b in zip(x,y):assert f.setdefault(a,b)==b and back.setdefault(b,a)==a
   assert len(x)==h['n']and len(x)-len(f)==h['rich']and sum(a==b for a,b in zip(x,y))==h['literal']
  assert digest(mask)==c['mask_sha256']and digest(fixed)==c['fixed_sha256']and sorted(c['permutation'])==list(range(83))
  assert all(not fixed[j]or out[j]==v for j,v in enumerate(flat));assert all(not mask[j]or out[j]==c['permutation'][v]for j,v in enumerate(flat))
  assert all(Counter(a)==Counter(b)for a,b in zip(parent,child));assert all(a!=b for body in child for a,b in zip(body,body[1:]));assert all(child[a][:n]==child[b][:n]and child[a][n]!=child[b][n]for a,b,n in TREE)
  rows.append(dict(seed=c['seed'],passed=True,changed_positions=sum(a!=b for a,b in zip(flat,out)),blocks=18,opening_forks=36,histograms=True,fixed_boundaries=True,common_injective_permutation=True,no_doubles=True))
 save(R/'EYE_NULL_CERTIFICATES_B2.json',dict(passed=True,rows=rows,all_certified_before_fitting=True,original_certificate_sha256=sha(base/'NULL_CERTIFICATES.json')))
 audits={}
 for name in ['NULL0','NULL1','NULL2','NULL3','PARENT']:
  p=base/f'{name}_SEARCH'
  if(p/'OUTPUT.json').exists():audits[name]=search_audit(p,'B2')
 if res['label']=='EYE_EMPTY':assert len(audits)==5 and all(v['complete']and not v['accepted_keys']for v in audits.values())
 if res.get('parent_fit'):
  out=read(base/'PARENT_SEARCH/OUTPUT.json');accepted=[]
  for h in out['hits']:
   accepted.append(dict(key=h['key'],text=[''.join(alphabet(27)[x]for x in b)for b in h['plaintext']],features=h['features'],score=h['score'],independent_reencryption=True,reading_verdict='REQUIRES_READING_AND_TIER2'))
 else:accepted=[]
 save(R/'EYE_RESULT_B2.json',dict(**res,searches=audits,accepted=accepted,reading_verdict='No accepted plaintext; no readable Eye text appeared.'if not accepted else'REQUIRES_READING_AND_TIER2',per_body_depth='UNAVAILABLE_FROM_FROZEN_COUNTERS',aggregate_depths=audits.get('PARENT',{}).get('depths'),independent_recount=True))
 charge('B2_Eye_independent_recount',time.monotonic()-tic);checkpoint('B2_final_recount_complete',label=res['label']);print(json.dumps(dict(result=res,counts={n:dict(legal=v['legal_keys'],v3=v['accepted_keys'])for n,v in audits.items()})))
if __name__=='__main__':main()
