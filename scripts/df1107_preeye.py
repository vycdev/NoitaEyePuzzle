"""Additional cross-implementation audit, still entirely synthetic."""
from df1107_family import *
def main():
 clock('preeye_crosscheck_before');native=Native();records=[];members=allmembers();parent=read(G/'control0.json')['ciphertext']
 for idx in random.Random(1107208000).sample(range(len(members)),96):
  m,s,k=members[idx]
  for arm in ['P','U']:
   mm=member(m,s,k,arm);a=native.check(mm,parent,1);b=native.check(mm,parent,2);ai=tier_a(mm,parent);bi=Domains(mm,parent).solve()
   assert(a['tier']!=0)==(ai['status']=='EMPTY');assert(b['tier']!=0)==(bi['status']=='EMPTY'),(mm,b,bi)
   records.append(dict(id=idx,arm=arm,tierA=a['tier'],tierB=b['tier'],independent=bi['status']))
 graphs=[]
 for case in range(128):
  rng=random.Random(1107208100+case);n=7 if case%2==0 else 8;domains=[sum(1<<s for s in range(n)if rng.random()<.5)for _ in range(n)];expected=[0]*n;count=0
  for p in itertools.permutations(range(n)):
   if all(domains[g]&(1<<p[g])for g in range(n)):
    count+=1
    for g in range(n):expected[g]|=1<<p[g]
  actual=matching(domains,n);assert actual==(expected if count else None)
  graphs.append(dict(seed=1107208100+case,n=n,perfect_matchings=count,all_supported_edges_equal=True))
 full=[]
 for r in read(ROOT/'results/deckdomain_1104_20261106/DOMAIN_CONTROLS1104.json')['full']:
  x=read(ROOT/r['artifact']['path']);mm=recipe(r['recipe']);assert physical_encrypt(mm,x['plaintext'],x['naming'],x['classmap'])==x['ciphertext'];d=Domains(mm,x['ciphertext']);z=d.solve();assert z['status']=='OPEN';assert all(d.names[g]&(1<<x['naming'].index(g))for g in range(83))
  for b,row in enumerate(x['plaintext']):
   for t,a in enumerate(row):assert d.obs[d.trie[b,t]]['letters']&(1<<a)
  full.append(dict(recipe=r['recipe'],characters=sum(map(len,x['plaintext'])),independent_reencryption=True,all_true_names_and_letters_survive=True))
 write(R/'PRE_EYE_CROSSCHECK1107.json',dict(status='PASS',random_member_packet_comparisons=records,matching_graphs=graphs,full=full,pre_Eye=True,ABI_correction='Initial ctypes declaration counted7integer arguments; corrected to6before first native call. Initialattempt failedbefore any check. Samefrozen synthetic seeds rerun; no Eye read.'))
 clock('preeye_crosscheck_complete');checkpoint('pre-Eye independent matching and native crosschecks')
if __name__=='__main__':main()
