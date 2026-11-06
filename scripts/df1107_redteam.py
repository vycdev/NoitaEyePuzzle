from df1107_independent import *
def main():
 clock('stage1_before')
 reduced=[];witness_count=0
 for case,(n,name,rep)in enumerate(itertools.product([7,8],['TOPDECK','PORT10','BANK2'],range(2))):
  seed=1107100000+case;rng=random.Random(seed);m=recipe(name,n,3);deck=list(range(n));rng.shuffle(deck)
  texts=[[rng.randrange(3)for _ in range(8)]for _ in range(3)];packet=physical_encrypt(m,texts,deck)
  d=Domains(m,packet);z=d.solve();count,witnesses=physical_census(m,packet)
  assert (z['status']=='EMPTY')==(count==0);assert z['status']=='OPEN'
  for initial,txt in witnesses:
   assert all(d.names[g]&(1<<initial.index(g))for g in range(n))
   for b,row in enumerate(txt):
    for t,a in enumerate(row):assert d.obs[d.trie[b,t]]['letters']&(1<<a)
  witness_count+=count
  artifact=G/f'reduced{case}.json';write(artifact,dict(seed=seed,model=m,deck=deck,texts=texts,packet=packet,result=z,legal_namings=count))
  reduced.append(dict(case=case,n=n,recipe=name,seed=seed,namings_examined=__import__('math').factorial(n),legal_namings=count,status=z['status'],all_witnesses_survive=True,artifact=pin(artifact)))
 faults=[]
 for name,n,A,packet,premise in [('TOPDECK',7,2,[[0,0]],'Same glyph occupies disjoint first-two reachability banks.'),('TOPDECK',8,3,[[0,0]],'Same glyph occupies disjoint first-two reachability banks.'),('BANK2',83,27,[[0,0]],'Same glyph occupies disjoint first-two reachability banks.'),('TOPDECK',8,3,[[0],[1],[2],[3]],'Four distinct glyphs must inject into three reset-bank sites.')]:
  m=recipe(name,n,A);z=Domains(m,packet).solve();assert z['status']=='EMPTY',(m,z)
  count=None
  if n<9:count,_=physical_census(m,packet);assert count==0
  faults.append(dict(model=m,packet=packet,premise=premise,result=z,complete_physical_census=count))
 full=[]
 for row in read(ROOT/'results/deckdomain_1104_20261106/DOMAIN_CONTROLS1104.json')['full']:
  p=ROOT/row['artifact']['path'];assert sha(p)==row['artifact']['sha256'];x=read(p)
  # Input schema and output comparisons only; no earlier implementation is loaded.
  packet=x['ciphertext'] if 'ciphertext'in x else x['cipher'] if 'cipher'in x else x['packet']
  m=recipe(row['recipe']);z=Domains(m,packet).solve();assert z['status']=='OPEN',(row['recipe'],z)
  full.append(dict(recipe=row['recipe'],input=pin(p),characters=sum(map(len,packet)),result=z))
 write(R/'REDTEAM_CONTROLS1107.json',dict(status='PASS',reduced=reduced,physical_namings=sum(x['namings_examined']for x in reduced),legal_witnesses=witness_count,faults=faults,full=full,independence='New literal card encrypter, decoder, origin constraints, matching and fixed point; earlier code not imported or copied.'))
 rows=[];disagree=[]
 reference=read(ROOT/'results/deckdomain_1104_20261106/EYE_DOMAIN1104.json')
 seal=read(ROOT/'results/deckdomain_1104_20261106/EYE_NULL_SEAL1104.json');packets={'Eye':seal['parent']}
 packets.update({'null'+str(r['i']):r['input']for r in seal['nulls']})
 for row in reference['rows']:
  label=row['packet'];name=row['recipe'];f=packets[label];p=ROOT/f['path'];assert sha(p)==f['sha256'];packet=read(p)['ciphertext'];m=recipe(name)
  d=Domains(m,packet);z=d.solve();facts=row['core']['facts'];reach=reachability(m,max(f['position']for f in facts)+1)
  sets=[reach[f['position']]for f in facts];assert packet[facts[0]['body_index']][facts[0]['position']]==facts[0]['glyph'];assert packet[facts[1]['body_index']][facts[1]['position']]==facts[1]['glyph']
  agrees=z['status']=='EMPTY' and not sets[0]&sets[1]
  if not agrees:disagree.append(dict(packet=label,recipe=name,result=z))
  rows.append(dict(packet=label,recipe=name,result=z,core=facts,origin_counts=[s.bit_count()for s in sets],origin_sets=[str(s)for s in sets],disjoint=not bool(sets[0]&sets[1]),agrees=agrees,input=pin(p)))
 status='REDTEAM_DISAGREES'if disagree else 'REDTEAM_AGREES'
 write(R/'REDTEAM1107.json',dict(status=status,rows=rows,Eye_deaths=sum(r['packet']=='Eye'and r['agrees']for r in rows),null_deaths=sum(r['packet']!='Eye'and r['agrees']for r in rows),disagreements=disagree,controls=pin(R/'REDTEAM_CONTROLS1107.json'),raw_Eye_read=False,scope='Re-read only1104sealed inputs for replay of1104verdicts; no fresh geometry evaluated on these packets.'))
 clock('stage1_complete',status=status);checkpoint('stage 1 independent red-team '+status)
if __name__=='__main__':main()
