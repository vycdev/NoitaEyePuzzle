"""Exact necessary roots on Eye plus newly matched parents and shuffles."""
from xt1246_laws import *
def signature(a):
 seen={};out=[]
 for v in a:
  if v not in seen:seen[v]=len(seen)
  out.append(seen[v])
 return out
def root(ct,law):
 q=laws()[law];m=model();reach=[set(m['sites'])]
 for _ in range(max(L)-1):reach.append({a[x]for a in m['actions']for x in reach[-1]})
 dom={g:set(range(83))for g in range(83)}
 for row in ct:
  for t,g in enumerate(row):dom[g]&=reach[t]
 owner={}
 def aug(g,seen):
  for x in sorted(dom[g]):
   if x in seen:continue
   seen.add(x)
   if x not in owner or aug(owner[x],seen):owner[x]=g;return True
  return False
 for g in sorted(dom,key=lambda g:len(dom[g])):
  if not aug(g,set()):return dict(status='UNSAT',reason='exact unrestricted image Hall matching',first_glyph=g)
 d=DSU()
 for edge in q['opening']+q['mask']:d.join(*edge)
 prefix={};outgoing=collections.defaultdict(set)
 for b,row in enumerate(ct):
  word=[]
  for t,g in enumerate(row):
   state=tuple(word);cl=d.find((b,t));edge=(state,cl)
   if edge in prefix and prefix[edge][0]!=g:return dict(status='UNSAT',reason='identical class prefix and letter emit different glyphs',cell=[b,t],other_cell=prefix[edge][1],glyphs=[prefix[edge][0],g])
   prefix[edge]=(g,[b,t]);outgoing[state].add(g);word.append(cl)
   if len(outgoing[state])>27:return dict(status='UNSAT',reason='more than27 emissions at common prefix',cell=[b,t])
 for b,row in enumerate(ct):
  for t in range(len(row)-1):
   if row[t]==row[t+1]:return dict(status='UNSAT',reason='adjacent ciphertext repeat',cell=[b,t])
 for i,w in enumerate(q['windows']):
  b,s=w['left'];c,t=w['right'];n=w['length']
  if signature(ct[b][s:s+n])!=signature(ct[c][t:t+n]):return dict(status='UNSAT',reason='nonbijective copied action word',window=i,coordinates=w)
 if ct[5][54]!=ct[7][58]:return dict(status='UNSAT',reason='full prefix bridge and shared entry emit different glyphs',cells=[[5,54],[7,58]])
 return dict(status='SURVIVES',reach_sizes=[len(v)for v in reach[:10]],qualification='Pinned1242 exact necessary relaxation; no full key SAT claim')
def reduced_root(ct,law):
 # Exact consequences of involutive actions: delete adjacent equal class
 # letters in prefix products. This is additional necessary propagation,
 # reported beside (never substituted for) the historical own-root.
 d=partition(law);seen={}
 for b,row in enumerate(ct):
  word=[]
  for t,g in enumerate(row):
   cl=d.find((b,t));edge=(tuple(word),cl)
   if edge in seen and seen[edge][0]!=g:return dict(status='UNSAT',reason='equal symbolically reduced action prefix and shared source letter',cells=[seen[edge][1],[b,t]],glyphs=[seen[edge][0],g],reduced_prefix=[list(c)for c in word],source_class=list(cl))
   seen[edge]=(g,[b,t])
   if word and word[-1]==cl:word.pop()
   else:word.append(cl)
 return dict(status='SURVIVES',qualification='Involutive symbolic reduction only; no converse SAT claim')
def shuffle(ct,seed,kind):
 r=random.Random(seed);protected=[set(range(49))for _ in L]
 # Fixed U windows and borders preserve every D/S3 pattern relation and
 # every same-clock mask cell. Keep both complete bridge prefixes as well.
 for w in laws()['U']['windows']:
  for b,s in [w['left'],w['right']]:protected[b].update(range(max(0,s-1),min(L[b],s+w['length']+1)))
 protected[5].update(range(55));protected[7].update(range(59))
 out=[a.copy()for a in ct];accepted=0
 # Parent uses200accepted swaps; shuffle uses64. Neither samples uniformly.
 for _ in range(200000):
  b=r.randrange(9);free=[t for t in range(L[b])if t not in protected[b]]
  if len(free)<2:continue
  s,t=r.sample(free,2)
  if out[b][s]==out[b][t]:continue
  out[b][s],out[b][t]=out[b][t],out[b][s]
  if any(out[b][u]==out[b][u+1]for u in {s-1,s,t-1,t}if 0<=u<L[b]-1):out[b][s],out[b][t]=out[b][t],out[b][s];continue
  accepted+=1;changed=sum(x!=y for a,c in zip(ct,out)for x,y in zip(a,c))
  if accepted>=(200 if kind=='parent'else 64)and changed>=30:break
 else:raise RuntimeError('finite matched null kernel exhausted')
 assert changed>=30
 for b in range(9):
  assert collections.Counter(out[b])==collections.Counter(ct[b]);assert all(out[b][t]==ct[b][t]for t in protected[b]);assert all(x!=y for x,y in zip(out[b],out[b][1:]))
 for w in laws()['U']['windows']:
  b,s=w['left'];c,t=w['right'];n=w['length'];assert signature(out[b][s:s+n])==signature(out[c][t:t+n])
 return out,dict(seed=seed,kind=kind,accepted_swaps=accepted,changed_cells=changed,protected_counts=list(map(len,protected)),histograms_exact=True,no_double=True,all_U_and_S3_isomorphs=True)
def freeze():
 clock('stage2_freeze');dump('CONTRAST_FREEZE1246',dict(utc=utc(),root='Exact1242 own-root recreated in task-owned code; unrestricted images+matching, opening/mask prefix consistency, window bijections, full bridge entry. No key fitting.',secondary='Symbolic adjacent involution cancellation with full source-class partition; exact necessary consequence, separately reported.',nulls='8parents200accepted swaps and8freshshuffles64accepted swaps from Eye, seed1246001000000+i or1246002000000+i. Protect first49, allUwindows+onecellborders, and complete54/58bridge prefixes. Exact per-body histograms/no doubles,>=30changedcells. Conservative relation preservation by unchanged protected windows; not uniform or full legal cipher draws.',contrast='Eye survives and>=6/8parents+>=6/8shuffles die; INVERSE ifEye dies. No standalone cipher evidence or populationpvalue.',raw_pin='results/cleanroom_1242_20261110/PINS1242.json raw Eye exact path/bytes/hash; ciphertext fields only. Historical parents metadata55d68d544pinned; historical parents not reused as matched nulls.',code=pin(__file__)))
 checkpoint('EXTRATIES1246 stage2 freeze exact roots and U-preserving contrasts')
def run():
 clock('stage2_actual_root_start');pinrow=load(ROOT/'results/cleanroom_1242_20261110/PINS1242.json')['raw'][0];p=Path(pinrow['path']);assert pin(p)['sha256']==pinrow['sha256'];raw=load(p);ct=raw['ct']if'ct'in raw else raw['ciphertext'];assert list(map(len,ct))==L
 # Only the ciphertext field crosses into this task's public root packet.
 (G/'inputs/Eye_root_ct.json').write_text(json.dumps(dict(ct=ct)))
 packets=[('Eye',ct,None)]
 for kind,base in [('parent',1246001000000),('shuffle',1246002000000)]:
  for i in range(8):
   a,receipt=shuffle(ct,base+i,kind);q=G/'inputs'/f'{kind}{i}_root_ct.json';q.write_text(json.dumps(dict(ct=a)));packets.append((f'{kind}{i}',a,receipt))
 rows=[]
 for law in load(R/'TIELAWS1246.json')['admissible']:
  cases=[dict(packet=n,root=root(a,law),reduced_root=reduced_root(a,law),null_receipt=rc,input=pin(G/'inputs'/f'{n}_root_ct.json'))for n,a,rc in packets]
  eye=cases[0]['root']['status'];pd=sum(x['root']['status']=='UNSAT'for x in cases[1:9]);sd=sum(x['root']['status']=='UNSAT'for x in cases[9:]);rows.append(dict(law=law,cases=cases,Eye=eye,parent_deaths=pd,shuffle_deaths=sd,verdict='INVERSE'if eye=='UNSAT'else'CONTRAST'if pd>=6 and sd>=6 else'NO_CONTRAST',reduced_eye=cases[0]['reduced_root']['status']))
 dump('CONTRAST1246',dict(utc=utc(),rows=rows,actual_access='Only necessary roots; no unknown-key decode or readable text search.',historical_parent_note='Fresh matched parents rebuilt; old parents only pinned, not used as unmatched contrast.'))
 for row in rows:print(row['law'],row['Eye'],row['parent_deaths'],row['shuffle_deaths'],'reduced',row['reduced_eye'])
 clock('stage2_complete');checkpoint('EXTRATIES1246 stage2 seal exact Eye and16matched-null root certificates')
if __name__=='__main__':globals()[__import__('sys').argv[1]]()
