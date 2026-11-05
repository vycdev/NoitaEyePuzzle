"""Independent structural-null recount using ciphertext and certificates only."""
from tp1057_common import *
def pattern(row):
 d={};return[d.setdefault(v,len(d))for v in row]
def main():
 assert(R/'PILOT_OUTPUT_SEAL1057.json').exists();clock('null_recount_before');cases=read(R/'PILOT_INPUT_SEAL1057.json')['cases'];rows=[]
 for i in range(4):
  parent=next(c for c in cases if c['case']==i and c['kind']=='plant');child=next(c for c in cases if c['case']==i and c['kind']=='null')
  for c in [parent,child]:assert sha(c['packet']['path'])==c['packet']['sha256']
  assert sha(child['certificate']['path'])==child['certificate']['sha256'];p=read(parent['packet']['path']);q=read(child['packet']['path']);cert=read(child['certificate']['path']);a=p['ct'];b=q['ct'];flat=sum(a,[]);other=sum(b,[]);perm=cert['permutation'];mask=cert['mask'];fixed=cert['fixed']
  assert list(map(len,a))==list(map(len,b))==L and p['cr']==q['cr'];assert sorted(perm)==list(range(83));assert set(flat)==set(other)
  assert all(collections.Counter(x)==collections.Counter(y)for x,y in zip(a,b));assert all(x!=y for row in b for x,y in zip(row,row[1:]))
  assert all(lcp(a[j],a[k])==lcp(b[j],b[k])for j,k in itertools.combinations(range(9),2));assert[a[0][t]==a[1][t]for t in range(98)]==[b[0][t]==b[1][t]for t in range(98)]
  assert all(not f or x==y for f,x,y in zip(fixed,flat,other));assert all(not m or y==perm[x]for m,x,y in zip(mask,flat,other))
  for h in cert['blocks']:
   x=b[h['i']][h['s']:h['t']];y=b[h['j']][h['u']:h['v']];assert pattern(x)==pattern(y);assert len(x)-len(set(x))==h['rich'];assert sum(u==v for u,v in zip(x,y))==h['literal']
  changed=sum(x!=y for x,y in zip(flat,other));free=[t for t in range(1027)if not mask[t]and not fixed[t]];changed_free=sum(flat[t]!=other[t]for t in free);assert changed>=30 and changed_free>=max(1,len(free)//10)
  rows.append(dict(case=i,status='PASS',characters=1027,parent_blocks_preserved=len(cert['blocks']),changed=changed,free_positions=len(free),changed_free=changed_free,all36opening_forks=True,entire_e1_w1_mask=True,histograms=True,protected_permutation=True,fixed_borders=True,no_doubles=True))
 write(R/'NULL_RECOUNT1057.json',dict(status='PASS',rows=rows,characters=4108,plant_answers_read=False));clock('null_recount_checkpoint',cases=4,characters=4108)
if __name__=='__main__':main()
