from pd1086_solver import *

def literal_encode(m,pt,sigma,h):
 out=[]
 for row in pt:
  deck=sigma[:];cy=[]
  for a in row:
   cy.append(deck[m['bank'][a]]);old=deck[:]
   for j in range(m['n']):deck[j]=old[m['actions'][h[a]][j]]
  out.append(cy)
 return out

def oracle(m,ct):
 found=set();legal=0;hmaps=list(itertools.product(range(len(m['actions'])),repeat=m['A']))if m['rule']=='unknown'else[classes(m)]
 # Enumerate every physical naming, even names absent from ciphertext.
 for sigma in itertools.permutations(range(m['n'])):
  for h in hmaps:
   out=[];ok=True
   for row in ct:
    deck=list(sigma);pt=[]
    for g in row:
     choices=[a for a,x in enumerate(m['bank'])if deck[x]==g]
     if len(choices)!=1:ok=False;break
     a=choices[0];pt.append(a);deck=[deck[m['actions'][h[a]][j]]for j in range(m['n'])]
    if not ok:break
    out.append(tuple(pt))
   if ok:found.add(tuple(out));legal+=1
 return found,legal

def main():
 clock('stage2_controls_before');compile_search();rows=[]
 for idx,name in enumerate(['TOPDECK','MOD3','H27']):
  for n in [7,8]:
   m=recipe(name,n,3);seed=1086020000+100*idx+n;rng=random.Random(seed);sigma=list(range(n));rng.shuffle(sigma);h=classes(m,seed);pt=[[rng.randrange(3)for _ in range(12+b)]for b in range(3)];ct=literal_encode(m,pt,sigma,h);o,c=solve(m,ct,f'oracle_{name}_{n}',cap=60);expected,legal=oracle(m,ct);actual={tuple(map(tuple,w['text']))for w in o['witnesses']};assert o['status']=='COMPLETE'and expected==actual,(name,n,o['status'],len(expected),len(actual));assert all(literal_encode(m,w['text'],w['naming'],w['classmap'])==ct for w in o['witnesses']);p=G/f'controls/oracle_{name}_{n}.json';write(p,dict(recipe=m,seed=seed,plaintext=pt,naming=sigma,classmap=h,ciphertext=ct,expected=[list(map(list,z))for z in sorted(expected)]));rows.append(dict(recipe=name,n=n,seed=seed,all_namings=math.factorial(n),all_classmaps=len(m['actions'])**m['A']if name=='H27'else 1,classes=len(expected),physical_keys=legal,exact_class_sets=True,artifact=pin(p),call=c))
 full=[];faults=[]
 for idx,name in enumerate(['TOPDECK','PORT7','MOD3','H27']):
  m=recipe(name);seed=1086021000+idx;rng=random.Random(seed);sigma=list(range(83));rng.shuffle(sigma);h=classes(m,seed);pt=[[rng.randrange(27)for _ in range(n)]for n in L];ct=literal_encode(m,pt,sigma,h);assert encode(m,pt,sigma,h)==ct;assert decode(m,ct,sigma,h)==pt;o,c=solve(m,ct,f'supplied_{name}',cap=60,supplied=sigma,given_classmap=h);texts={tuple(map(tuple,w['text']))for w in o['witnesses']};assert o['status']=='COMPLETE'and tuple(map(tuple,pt))in texts
  p=G/f'controls/full_{name}.json';write(p,dict(recipe=m,seed=seed,naming=sigma,classmap=h,plaintext=pt,ciphertext=ct));full.append(dict(recipe=name,seed=seed,artifact=pin(p),call=c,correct=1027,reencrypted=1027))
 # Four independent supplied-key sensitivity faults. They do not assert that
 # wrong models have no alternative key under free naming.
 base=read(G/'controls/full_TOPDECK.json');m=base['recipe'];pt=base['plaintext'];sigma=base['naming'];h=base['classmap'];ct=base['ciphertext']
 wm=recipe('PORT7');faults.append(dict(fault='wrong_transposition',miss=literal_encode(wm,pt,sigma,h)!=ct))
 wm=copy.deepcopy(m);wm['bank']=[(x+1)%83 for x in wm['bank']];faults.append(dict(fault='wrong_bank',miss=literal_encode(wm,pt,sigma,h)!=ct))
 faults.append(dict(fault='off_by_one_parity',miss=literal_encode(m,pt,sigma,[1-x for x in h])!=ct))
 # Duplicate two observed positions in a literal inverse; collision must fail
 # roundtrip and the solver's singleton all-different rejects it in a separate call.
 pos=[sigma.index(g)for g in range(83)];pos[1]=pos[0];ip=G/'inputs/call_supplied_TOPDECK.txt';raw=ip.read_text().splitlines();raw[-1]=' '.join(map(str,pos));fp=G/'inputs/broken_injectivity.txt';fp.write_text('\n'.join(raw)+'\n');op=G/'outputs/broken_injectivity.json'
 with op.open('w')as f:subprocess.run([str(G/'search'),'60','65536'],input=fp.read_text(),text=True,stdout=f,check=True)
 fo=read(op);faults.append(dict(fault='broken_injectivity',miss=fo['status']=='COMPLETE'and not fo['witnesses'],output=pin(op)));assert all(z['miss']for z in faults)
 write(R/'CONTROLS1086.json',dict(status='PASS',reduced=rows,full=full,sensitive_faults=faults,scope='Entire reduced plaintext class sets against every7!/8!naming, all2^3Hmaps. Four complete fullsize supplied-name controls; Full supplied key includes H27 class map. Faults are supplied-key sensitivity, not model exclusions.'))
 write(R/'IMPLEMENTATION1086.json',dict(source=pin(ROOT/'scripts/pd1086_search.cpp'),binary=pin(G/'search'),wrapper=pin(ROOT/'scripts/pd1086_solver.py'),controls=pin(R/'CONTROLS1086.json'),exactness='A shared ciphertext prefix trie resets P=identity at every body. At a ready node the possible source letters map to P(bank[a]); intersect the global glyph position domain. Branch only on public update class; P becomes P composed U_class. Singleton all-different and periodic full Hall matching prune. Future occurrences intersect the same domain, including across reset bodies. Completed action paths enumerate every injective observed naming; unobserved names completed ascending. H27tracks binary letter domains and all past position/class relations. Last unused update quotiented. Full plaintext classes deduplicated; no language pruning.',cap_seconds=120,class_cap=65536,selector='Pinned1076Englishorder5 complete classes only; Finnishorder4pinned. A27v3reportonly.1080best-first only needed if completed nulls have>1classes; unresolved enumeration is a distinct computational stall, not NULL_LOOSE.'))
 clock('stage2_controls_complete',reduced=len(rows),full=len(full),faults=len(faults));checkpoint('qualify exact class search against complete tiny naming sets',extra=['.gitignore'])
if __name__=='__main__':main()
