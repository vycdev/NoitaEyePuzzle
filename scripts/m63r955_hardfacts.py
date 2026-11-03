from m63r955_common import *
from m63r955_models import *
from m63r955_source import packet
def facts(ct,pairs):
 opening=all(ct[i][:f]==ct[j][:f]and ct[i][f]!=ct[j][f]for i,j,f in TREE)
 return dict(no_adjacent_doubles=all(a!=b for row in ct for a,b in zip(row,row[1:])),symbol_range=all(type(x)is int and 0<=x<83 for row in ct for x in row),nine_exact_lengths=list(map(len,ct))==L,known_opening_forks=opening,shifted_isomorphs=all(pattern(ct[b][s:s+n])==pattern(ct[c][t:t+n])for b,s,c,t,n in pairs))
def main():
 freeze=read(R/'PROPOSALS_FREEZE.json');repair=read(R/'PRECHECK_REPAIR.json');assert sha(R/'PROPOSALS.json')==freeze['proposals_sha256']and sha(ROOT/'scripts/m63r955_models.py')==repair['corrected_model_sha256'];rows=[];controls=[]
 for mi,m in enumerate(IDS):
  clock('stage2_before_model',model=m);cases=[]
  for i,bid in enumerate(read(R/'PROPOSALS.json')['sources_hard']):
   seed=953000000+100*mi+i;src=packet(m,bid,seed);key=drawkey(m,953010000+100*mi+i);ct=encode(m,key,src['plaintext']);assert decode(m,key,ct)==src['plaintext'],'FAILED_ROUNDTRIP'
   f=facts(ct,src['pairs']);failed=[k for k,v in f.items()if not v];co=collections.Counter(flatten(ct))
   cases.append(dict(book=bid,seed=seed,key=key,ciphertext_sha256=digest(ct),plaintext_sha256=digest(src['plaintext']),plaintext_lengths=src['plaintext_lengths'],facts=f,failed=failed,labels_seen=len(co),occupancy_min=min(co.get(x,0)for x in range(83)),occupancy_max=max(co.values()),roundtrip=True))
   write(G/'inputs'/f'HARD_{m}_{i}.json',dict(model=m,ciphertext=ct));write(G/'answers'/f'HARD_{m}_{i}.json',src)
   faults={}
   bad=[r[:]for r in ct];bad[0][1]=bad[0][0];faults['no_adjacent_doubles']=not facts(bad,src['pairs'])['no_adjacent_doubles']
   bad=[r[:]for r in ct];bad[0][0]=83;faults['symbol_range']=not facts(bad,src['pairs'])['symbol_range']
   bad=[r[:]for r in ct];bad[0].pop();faults['nine_exact_lengths']=not facts(bad,src['pairs'])['nine_exact_lengths']
   bad=[r[:]for r in ct];bad[1][0]=(bad[1][0]+1)%83;faults['known_opening_forks']=not facts(bad,src['pairs'])['known_opening_forks']
   b,s,c,t,n=src['pairs'][0];w=ct[c][t:t+n];bad=[r[:]for r in ct];j=next((j for j,a in enumerate(w)if w.count(a)>1),0);bad[c][t+j]=next(x for x in range(83)if x not in w);faults['shifted_isomorphs']=not facts(bad,src['pairs'])['shifted_isomorphs']
   # If a34-window was injective, force one collision instead.
   if not faults['shifted_isomorphs']:bad[c][t]=bad[c][t+1];faults['shifted_isomorphs']=not facts(bad,src['pairs'])['shifted_isomorphs']
   assert all(faults.values()),faults;controls.append(dict(model=m,case=i,faults=faults))
  failed=sorted({x for c in cases for x in c['failed']});rows.append(dict(model=m,label='MECH_INCOMPATIBLE'if failed else'HARD_FACTS_PASS',failed=failed,cases=cases));clock('stage2_model_complete',model=m,failed=failed)
 write(R/'HARD_FACTS.json',dict(rows=rows,controls=controls,no_statistical_map_screen=True,range_witness={m:len(set(encode(m,drawkey(m,953099000+IDS.index(m)),['x'*830])[0]))for m in IDS},checks_scope='Exact nine target lengths were reached, within98-136; this is not a proof of every integer length in that interval. All18 planted34-unit pairwise isomorphs checked.'))
if __name__=='__main__':runstage('stage2_hardfacts',main)
