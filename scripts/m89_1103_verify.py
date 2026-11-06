"""Independent literal replay of Noita rule tables and unary certificates.

Imports no 1103 encoder, census, source wrapper or proposal implementation.
"""
from m89_1103_common import *

def physical(p,lengths):
 n=p['n'];B=p['bank'];answer=[]
 for b,length in enumerate(lengths):
  def clock_at(t):return (t+(p['phases'][b] if t>=p['starts'][b] else 0))%n
  fixed={(a+clock_at(p['late']))%n for a in B};ordered=[x for x in range(n) if x not in fixed];ordered.sort(key=lambda x:((x**2+(b+1)*x)%n,x));mapping=dict(zip(ordered,ordered[p['tail'][b]:]+ordered[:p['tail'][b]]))
  body=[]
  for t in range(length):
   xs=[]
   for a in B:
    x=(a+clock_at(t))%n
    if t>=p['late']:x=mapping.get(x,x)
    if t>=p['starts'][b]:x=p['early'][b][x]
    xs.append(x)
   body.append(xs)
  answer.append(body)
 return answer

def marathon_table(m):
 fam=m['family'];k=m['key'];g=[4 if i in [0,1+(k//4)%6] else 3 for i in range(27)];B=[];s=0
 for delta in g:B.append(s);s+=delta
 assert B==m['bank'] and s==83
 out=[];starts=[49,49,25,6,10,6,21,21,21]
 for b,length in enumerate(L):
  phase=(k>>((b-1)%4))&1 if b else 0
  if fam=='MINUS2':phase=(-2*phase)%83
  def tick(t):return ((t if fam!='MIRROR49' or t<49 else 98-t)+(phase if t>=starts[b] else 0))%83
  fixed={(a+tick(49))%83 for a in B};rest=[x for x in range(83) if x not in fixed]
  rest.sort(key=lambda x:(((x**3 if fam=='CUBIC_ROUTE' else x**2)+(b+1)*x)%83,x))
  chart=list(range(83))
  if b:
   for rank,x in enumerate(rest):
    if fam=='COMPLEMENT_REFLECT':j=(7*b+k-rank)%56
    elif fam=='RANK_FEISTEL':
     left=rank//8;right=rank%8
     left=(left+right**2+b+k)%7;right=(right+left**2+b+1)%8
     left=(left+right**2+b+k)%7;right=(right+left**2+b+1)%8;j=8*left+right
    elif fam=='STRIP_TRANSPOSE':
     j=rank
     for _ in range(b%5+1):j=(j%7)*8+j//7
    else:j=(rank+7*b+1)%56
    chart[x]=rest[j]
  assert sorted(chart)==list(range(83))
  fixed2={chart[(a+tick(83))%83] for a in B};r2=sorted([x for x in range(83) if x not in fixed2],key=lambda x:((x**2+11*(b+1)*x)%83,x));chart2=list(range(83))
  if b:
   for i,x in enumerate(r2):chart2[x]=r2[(i+5*b+3)%56]
  body=[]
  for t in range(length):
   row=[]
   for a in B:
    x=(a+tick(t))%83
    if t>=49:x=chart[x]
    if fam=='WRAP83_TWIST' and t>=83:x=chart2[x]
    row.append(x)
   body.append(row)
  out.append(body)
 return out

def domains(T,ct):
 d={g:set(range(83)) for body in ct for g in body}
 for b,body in enumerate(ct):
  for t,g in enumerate(body):d[g]&=set(T[b][t])
 return d

def matching(d):
 owned={}
 def find(g,seen):
  for s in d[g]:
   if s in seen:continue
   seen.add(s)
   if s not in owned or find(owned[s],seen):owned[s]=g;return True
  return False
 return all(find(g,set()) for g in sorted(d,key=lambda g:len(d[g])))

def replay_null(parent,child,cert):
 rng=random.Random(cert['seed']);rejections=[];accepted=None
 for attempt in range(10000):
  current=[body[:] for body in parent]
  for b,start,end in cert['runs']:
   blocks=[parent[b][s:min(s+4,end)] for s in range(start,end,4)];rng.shuffle(blocks);current[b][start:end]=list(itertools.chain.from_iterable(blocks))
  why='boundary_double' if any(a==z for row in current for a,z in zip(row,row[1:])) else 'rename_or_unchanged' if pattern(sum(current,[]))==pattern(sum(parent,[])) else 'too_few_changes' if sum(a!=z for a,z in zip(sum(current,[]),sum(parent,[])))<30 else None
  if why:rejections.append(dict(attempt=attempt,reason=why));continue
  accepted=current;assert attempt==cert['attempt'];assert rejections==cert['rejections'];break
 assert accepted==child
 assert all(collections.Counter(a)==collections.Counter(b) for a,b in zip(parent,child))
 assert all(parent[b][t]==child[b][t] for b,row in enumerate(cert['fixed_positions']) for t in row)
 assert all(lcp(child[i],child[j])==k for i,j,k in TREE)
 assert [a==b for a,b in zip(child[0][:49],child[1][:49])]==MASK
 assert all(pattern(child[h['i']][h['s']:h['t']])==pattern(child[h['j']][h['u']:h['v']]) for h in cert['detected_blocks'])

def controls():
 clock('stage5_controls_before');fixed=read(ROOT/read(R/'SETTLED_CONTROLS1103.json')['receipt']['path'])['rows'];historical=0
 for row in fixed:
  if row['step']==1102:
   ex=read(ROOT/'generated/ph1102/catalogue_screen.json')['exposed'][row['exposed_case']];price=next(x for x in read(ROOT/'results/phasefork_1102_20261106/PRICE_PILOT1102.json')['cases'] if x['case']==row['exposed_case']);cat=read(ROOT/'results/phasefork_1102_20261106/CATALOGUE1102.json');members=read(ROOT/cat['members']['path']);true=next(e['member'] for e in members if e['member']['name']==price['true_member'])
   p=dict(n=83,bank=true['bank'],starts=true['switches'],late=49,phases=[(true['key']>>b)&1 if true['family']=='PHASE_AFTER_FORK' else 0 for b in range(9)],tail=[0]+[(7*b+1)%56 for b in range(1,9)],early=[list(range(83)) for _ in range(9)])
   if true['family']=='EARLY_FIXED_BOUNDARY_SWAP':
    for b in range(1,9):
     if (true['key']>>(b-1))&1:
      B=true['bank'];start=true['switches'][b];fixedsites={(x+start)%83 for x in B};t=max(start+1,30);xs=sorted({(x+t)%83 for x in B}-fixedsites);zs=sorted({(x+t+1)%83 for x in B}-fixedsites);pairs=[(x,z) for x in xs for z in zs if x!=z]
      if not pairs:pairs=list(itertools.combinations(sorted(set(range(83))-fixedsites),2))
      a,z=pairs[(b-1)%len(pairs)];p['early'][b][a],p['early'][b][z]=z,a
   TT=physical(p,L);ct=[[ex['naming'][TT[b][t][a]] for t,a in enumerate(body)] for b,body in enumerate(ex['plaintext'])]
  else:ct=read(ROOT/row['input']['path'])['ciphertext']
  T=physical(row['parameters'],list(map(len,ct)));assert matching(domains(T,ct))==(row['verdict']=='SAT');historical+=1
 fresh=read(R/'FRESH_CONTROLS1103.json')['rows'];chars=0
 for row in fresh:
  d=read(ROOT/row['artifact']['path']);T=physical(d['parameters'],L);ct=[[d['naming'][T[b][t][a]] for t,a in enumerate(body)] for b,body in enumerate(d['plaintext'])];assert ct==d['ciphertext'];chars+=sum(L)
  # Independent replay of the design and naming draws.
  p=d['parameters'];rng=random.Random(d['seed']);gaps=[2]*27
  for _ in range(29):gaps[rng.randrange(27)]+=1
  B=[sum(gaps[:a]) for a in range(27)];assert B==p['bank'];allowed=[delta for delta in range(83) if all((a+delta+1)%83 not in B for a in B)]
  for b in range(9):
   phase=rng.choice(allowed);assert phase==p['phases'][b];E=list(range(83));first={(a+p['starts'][b]+phase)%83 for a in B}
   if d['kind']=='C1':
    rest=sorted(set(range(83))-first);shuffled=rest[:];rng.shuffle(shuffled)
    for a,z in zip(rest,shuffled):E[a]=z
   assert E==p['early'][b]
  assert p['tail']==[0]+[rng.randrange(56) for _ in range(8)]
  sig=list(range(83));random.Random(d['seed']+100).shuffle(sig);assert sig==d['naming']
  # Replay joined public-prose windows using the separately pinned old source law.
  ns=dict(globals());defs(ROOT/'scripts/m87_1091_source.py',{'base_source','source_join'},ns)
  corpus=(G/f'books/A27_{d["book"]}.txt').read_text();pt,prov,_=ns['source_join'](d['seed'],corpus);assert pt==d['plaintext'] and canon(prov)==canon(d['provenance'])
 for f in read(R/'FAULTS1103.json')['cases']:
  T=physical(f['fixed_parameters'],L);sets=[set(T[b][t]) for b,t in f['coordinates']];assert not sets[0]&sets[1];assert all(len(v)==27 for v in sets)
 fullchart=0
 if (R/'C1_FULLCHART_CONTROLS1103.json').exists():
  for row in read(R/'C1_FULLCHART_CONTROLS1103.json')['full']:
   d=read(ROOT/row['artifact']['path']);p=d['parameters'];T=physical(p,L)
   assert [[d['naming'][T[b][t][a]] for t,a in enumerate(body)] for b,body in enumerate(d['plaintext'])]==d['ciphertext']
   assert all(not set(x)&set(y) for body in T for x,y in zip(body,body[1:]));assert all(sorted(E)==list(range(83)) for E in p['early']);fullchart+=1
 nulls=0
 for kind,i in [('C0',0),('C1',4)]:
  parent=read(G/f'controls/fresh{i}.json')['ciphertext'];child=read(G/f'controls/price_null_{kind}.json')['ciphertext'];replay_null(parent,child,read(R/f'PRICE_NULLCERT_{kind}_1103.json'));nulls+=1
 if (R/'C1_FINAL_PRICE_NULLCERT1103.json').exists():
  parent=read(G/'controls/C1_fullchart6.json')['ciphertext'];child=read(G/'controls/price_C1_final_null.json')['ciphertext'];replay_null(parent,child,read(R/'C1_FINAL_PRICE_NULLCERT1103.json'));nulls+=1
 write(R/'INDEPENDENT_CONTROLS1103.json',dict(status='PASS',historical_matching_recounts=historical,fresh_seed_replays=len(fresh),fresh_reencrypted_characters=chars,additional_free_C1chart_controls=fullchart,additional_C1characters=fullchart*sum(L),faults=8,strict_price_null_seed_replays=nulls,production_1103_encoder_imported=False,source='Pinned historical source law independently reexecuted, new design/naming draws independently reconstructed.'))

def eye():
 clock('stage5_Eye_certificate_check_before');f=read(R/'MARATHON_FREEZE1103.json');saved={}
 with (ROOT/f['complete_tables']['path']).open() as stream:
  for line in stream:
   r=json.loads(line);m=r['member'];T=marathon_table(m);assert T==r['table'];assert hashlib.sha256(canon(T).encode()).hexdigest()==r['table_sha256'];saved[m['name']]=T
 result=read(R/'MARATHON_EYE1103.json')
 if result['status']=='NO_SCREEN_SURVIVORS':
  write(R/'RECOUNT1103.json',dict(status='PASS',table_replays=0,Eye_calls=0,null_calls=0,qualification='No retained finite member, no Eye access.'));return
 seal=read(R/'MARATHON_EYE_INPUT_SEAL1103.json');packets={'Eye':read(ROOT/seal['parent']['path'])['ciphertext']}
 for x in seal['nulls']:
  child=read(ROOT/x['input']['path'])['ciphertext'];packets['null'+str(x['i'])]=child;replay_null(packets['Eye'],child,read(ROOT/x['certificate']['path']))
 rows=read(ROOT/result['certificates']['path'])['rows'];types=collections.Counter();counts=collections.Counter();facts=0;removals=0
 for row in rows:
  T=saved[row['member']['name']];ct=packets[row['packet']];d=domains(T,ct);assert {str(g):sorted(v) for g,v in d.items()}==row['domains'];c=row['certificate'];types[c['type']]+=1;counts[row['packet']+':'+row['verdict']]+=1
  if c['type']=='EMPTY_GLYPH_DOMAIN':
   glyph=c['glyph'];sets=[]
   for b,t in c['facts']:assert ct[b][t]==glyph;sets.append(set(T[b][t]));facts+=1
   assert not set.intersection(*sets)
   for witness in c['removal_witnesses']:
    assert witness['deleted'] in c['facts'];assert all(witness['site'] in T[b][t] for b,t in c['facts'] if [b,t]!=witness['deleted']);removals+=1
  elif c['type']=='HALL_DEFICIENCY':
   neighbors=set.union(*(d[g] for g in c['glyphs']));assert sorted(neighbors)==c['sites'] and len(neighbors)<len(c['glyphs'])
  else:
   X={int(g):s for g,s in c['glyph_sites'].items()};assert len(set(X.values()))==len(X);assert all(X[g] in v for g,v in d.items())
 write(R/'RECOUNT1103.json',dict(status='PASS',table_replays=len(saved),occurrence_calls=len(rows),certificate_types=dict(types),occurrence_facts=facts,single_deletion_witnesses=removals,counts=dict(counts),strict_Eye_null_seed_replays=4,production_1103_encoder_imported=False,scope='Independent formula reconstruction and direct literal UNSAT/Hall/SAT checking. No new Eye inversion, naming search, selector or text.'))

def screen_recount():
 screen=read(G/'controls/marathon_screen.json');sources=[read(ROOT/p['path']) for p in screen['exposed']];copies=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)];counts=collections.Counter()
 for row in screen['rows']:
  T=marathon_table(row['member']);assert all(len(set(r))==27 for body in T for r in body);assert all(not set(a)&set(b) for body in T for a,b in zip(body,body[1:]));passed=[]
  for c,old in zip(sources,row['invariants']):
   ct=[[c['naming'][T[b][t][a]] for t,a in enumerate(body)] for b,body in enumerate(c['plaintext'])];hist=collections.Counter(sum(ct,[]));chi=sum((hist[g]-1027/83)**2/(1027/83) for g in range(83));cp=sum(pattern(ct[i][s:s+n])==pattern(ct[j][t:t+n]) for i,s,j,t,n in copies);forks=sum(lcp(ct[i],ct[j])==k for i,j,k in TREE);mask=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]
   assert len(hist)==old['labels'] and abs(chi-old['pearson'])<1e-10 and max(hist.values())==old['max_count'] and cp==old['copies'] and forks==old['opening_forks'] and mask==old['mask']
   ok=len(hist)==83 and chi<=180 and max(hist.values())<=35 and cp==18 and forks==36 and mask==MASK and not any(a==b for body in ct for a,b in zip(body,body[1:]));assert ok==old['pass'];passed.append(ok)
  if row['status']=='1054_REJECT':assert not all(passed)
  else:
   assert all(passed);a=set(T[4][30])&set(T[2][31]);b=set(T[4][66])&set(T[4][126]);assert sorted(a)==row['facts']['F_sites'] and sorted(b)==row['facts']['F2_sites'];joint=any(x!=y for x in a for y in b);assert joint==row['facts']['pass_']
   assert joint==(row['status']!='F_F2_REJECT')
  counts[row['status']]+=1
 assert dict(counts)==read(R/'MARATHON_FREEZE1103.json')['counts']
 write(R/'SCREEN_RECOUNT1103.json',dict(status='PASS',members=len(screen['rows']),source_metric_cells=2*len(screen['rows']),counts=dict(counts),qualification='Separate literal tables and invariant/F/F2 calculations. Transport thresholds and counts recounted from the dual-detector measurements; direct Eye certificates checked separately.'))

if __name__=='__main__':
 controls();eye();screen_recount();clock('stage5_independent_complete')
