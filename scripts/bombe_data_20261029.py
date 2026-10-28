"""Fresh synthetic plants and coherent wrong cribs from nine pinned public books."""
import sys
sys.dont_write_bytecode=True
from affine_bombe_20261029 import *
import re
LENGTHS=[98,102,117,101,136,123,118,119,113]
OPEN=[24,24,24,5,9,5,20,20,20]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
PAIR=[[0]*9 for _ in range(9)]
for (i,j),n in zip(itertools.combinations(range(9),2),PREFIX):PAIR[i][j]=PAIR[j][i]=n
BOOKS=None

def books():
 global BOOKS
 if BOOKS is not None:return BOOKS
 from anomaly_scan_20261025 import natural_tree
 BOOKS=[];pins=[]
 for b in read(ROOT/'results/selection_matched_families_20261028/PROTOCOL.json')['source']['books']:
  p=DATA/b['path'];raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==b['sha256']
  s=raw.decode('utf8');a=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',s,re.I)
  if a:s=s[a.end():]
  z=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s,re.I)
  if z:s=s[:z.start()]
  s=re.sub('[^A-Z]+' if b['language']=='en' else '[^A-ZÄÖÅ]+',' ',s.upper()).strip();alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if b['language']=='fi' else '')+' '
  tree,stats=natural_tree(s);BOOKS.append(dict(**b,text=s,alphabet=alpha,tree=tree));pins.append(dict(**b,normalized_sha256=hashlib.sha256(s.encode()).hexdigest(),**stats))
 if not (OUT/'B_SOURCES.json').exists():put(OUT/'B_SOURCES.json',dict(books=pins,natural_wrong='Unedited exact-tree corpus windows; other book of same language, only books with natural roots can supply this wrong-guess arm. Plants use P2 edited windows on all9 books.'))
 return BOOKS

def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def treeok(pt):return [lcp(x,y) for x,y in itertools.combinations(pt,2)]==PREFIX

def p2(book,rng):
 start=rng.randrange(0,len(book['text'])-200);base=[book['alphabet'].index(c) for c in book['text'][start:start+200]];pt=[base[:n] for n in LENGTHS];A=len(book['alphabet'])
 for t in range(25):
  seen=set()
  for i in range(9):
   if i in seen:continue
   parent=[j for j in range(9) if j==i or PAIR[i][j]>=t];seen.update(parent);groups=[];done=set()
   for j in parent:
    if j not in done:
     group=[k for k in parent if k==j or PAIR[j][k]>t];done.update(group);groups.append(group)
   vals=rng.sample(range(A),len(groups)) if len(groups)>1 else [pt[parent[0]][t]]
   for g,v in zip(groups,vals):
    for j in g:pt[j][t]=v
 for j,row in enumerate(pt):
  for t in range(OPEN[j]+1,len(row)):
   if rng.randrange(100)<12:row[t]=rng.choice([a for a in range(A) if a!=row[t]])
 assert treeok(pt);return pt,start

def key(A,rng,law=0):
 # The cyclebase prior: random non-reader order; insert every reader after a distinct non-reader.
 readlabels=rng.sample(range(83),A);out=[p for p in range(83) if p not in readlabels];rng.shuffle(out);rr=readlabels[:];rng.shuffle(rr);gaps=rng.sample(range(len(out)),A);insert=dict(zip(gaps,rr));cy=[]
 for i,x in enumerate(out):
  cy.append(x)
  if i in insert:cy.append(insert[i])
 read=[cy.index(x) for x in readlabels];phi=rng.sample(range(83),83)
 k=dict(read=read,phi=phi)
 if law==0:k['dest']=[rng.choice([x for x in range(83) if x not in read and x!=(r+1)%83]) for r in read]
 else:
  uv=[]
  for r in read:
   while True:
    u,v=rng.sample(range(83),2)
    # At post-advance coordinates, the card emitted at r must finish outside the read bank.
    pos=(r+1)%83;pos=v if pos==u else u if pos==v else pos
    if pos not in read:break
   uv.append([u,v])
  k['uv']=uv
 return k

def encode(pt,k,law=0):
 deck=[k['phi'].index(p) for p in range(83)];ct=[]
 for a in pt:
  ct.append(deck[k['read'][a]]);deck=deck[-1:]+deck[:-1]
  u,v=((k['read'][a]+1)%83,k['dest'][a]) if law==0 else k['uv'][a]
  deck[u],deck[v]=deck[v],deck[u]
 return ct

def independent_encode(pt,k,law=0):
 positions=k['phi'][:];ct=[]
 for a in pt:
  ct.append(positions.index(k['read'][a]));positions=[(p+1)%83 for p in positions]
  u,v=((k['read'][a]+1)%83,k['dest'][a]) if law==0 else k['uv'][a]
  positions=[v if p==u else u if p==v else p for p in positions]
 return ct

def plants(suite,n,law=0):
 clock('stage2/3 before fresh plants '+suite);bs=books();rows=[];languages={l:[b for b in bs if b['language']==l] for l in ['en','fi']}
 for i in range(n):
  lang='fi' if i%2 else 'en';b=languages[lang][(i//2)%len(languages[lang])];rng=random.Random(SEED+10000000*{'pilot':1,'benchmark':2,'swap':3,'long':4}[suite]+i*1009);pt,pos=p2(b,rng);k=key(len(b['alphabet']),rng,law);ct=[encode(row,k,law) for row in pt]
  assert all(independent_encode(row,k,law)==c for row,c in zip(pt,ct));assert treeok(ct);assert all(all(a!=b for a,b in zip(row,row[1:])) for row in ct)
  rows.append(dict(id=i,book=b['book'],language=lang,alphabet=b['alphabet'],A=len(b['alphabet']),law=law,plaintext=pt,ciphertext=ct,key=k,source_start=pos))
 put(GEN/f'{suite}_plants.json',rows);put(OUT/f'B_{suite.upper()}_PLANTS.json',dict(n=n,law=law,language_counts={l:sum(p['language']==l for p in rows) for l in languages},book_counts={str(b['book']):sum(p['book']==b['book'] for p in rows) for b in bs},source='P2 natural200-window, constructed exact opening tree,12% substitutions beyond each opening/fork',independent_physical_replay_characters=n*1027,clock=clock('fresh plants '+suite+' checkpoint')))
 return rows

def natural(p,rng):
 from anomaly_scan_20261025 import source_packet
 bs=[b for b in books() if b['language']==p['language'] and b['book']!=p['book'] and b['tree']['candidates']];b=rng.choice(bs)
 return source_packet(b['text'],b['alphabet'],b['tree'],rng)['plaintext']

def nodegroups(pt,lengths):
 groups={}
 for j,row in enumerate(pt):
  for t in range(min(lengths[j],len(row))):groups.setdefault((t,tuple(row[:t+1])),[]).append(j)
 return sorted(groups.items())

def wrong(p,kind,lengths,rng):
 true=p['plaintext'];A=p['A']
 if kind=='natural':return [r[:n] for r,n in zip(natural(p,rng),lengths)]
 result=[row[:n] for row,n in zip(true,lengths)];groups=nodegroups(true,lengths)
 if kind=='mutated':
  selected=rng.sample(groups,min(rng.randrange(1,4),len(groups)))
  for (t,h),js in selected:
   # Preserve the exact opening tree: never merge sibling characters.
   banned={true[j][t] for j in range(9) if t<len(true[j]) and tuple(true[j][:t])==h[:-1]}
   v=rng.choice([a for a in range(A) if a not in banned])
   # Keep the same RNG draw/stream, repairing only a collision with an already-mutated sibling.
   current={result[j][t] for j in range(9) if j not in js and t<len(result[j]) and tuple(true[j][:t])==h[:-1]}
   if v in current:v=next(a for a in range(A) if a not in banned and a not in current)
   for j in js:result[j][t]=v
 else:
  siblings={}
  for (t,h),js in groups:
   sib=siblings.setdefault((t,h[:-1]),set());v=rng.choice([a for a in range(A) if a not in sib]);sib.add(v)
   for j in js:result[j][t]=v
 return result

def write_bank(path,p,cases):
 s=f"{p['A']} 9 {p['law']}\n"+''.join(str(len(r))+' '+' '.join(map(str,r))+'\n' for r in p['ciphertext'])+str(len(cases))+'\n'
 for case in cases:
  for row in case['known']:s+=str(len(row))+' '+' '.join(map(str,row))+'\n'
 path.write_text(s)

def prepare(suite,nplants,nwrong,levels,law=0):
 rows=plants(suite,nplants,law);rng=random.Random(SEED+90000000+1000*law+(suite!='pilot'));meta=[]
 for level in levels:
  lengths=OPEN if level=='opening' else [int(level)]*9;cases=[[] for p in rows]
  for p in rows:cases[p['id']].append(dict(kind='true',known=[r[:n] for r,n in zip(p['plaintext'],lengths)]))
  for i in range(nwrong):
   p=rows[i%nplants];kind=['natural','mutated','random'][(i//nplants)%3];q=wrong(p,kind,lengths,rng)
   assert q!=[r[:n] for r,n in zip(p['plaintext'],lengths)];cases[p['id']].append(dict(kind=kind,known=q))
  for p,cc in zip(rows,cases):
   stem=f'{suite}_{level}_{p["id"]}';write_bank(GEN/(stem+'.in'),p,cc);put(GEN/(stem+'.cases.json'),cc);meta.append(dict(stem=stem,packet=p['id'],level=level,n=len(cc)))
 put(OUT/f'B_{suite.upper()}_INPUTS.json',dict(rows=meta,nwrong_per_level=nwrong,levels=levels,clock=clock('stage2/3 '+suite+' inputs checkpoint')))
 return meta
if __name__=='__main__':
 if sys.argv[1]=='pilot':prepare('pilot',16,2016,['opening','16','24','32'])
 elif sys.argv[1]=='benchmark':prepare('benchmark',128,10368,['opening','16','24','32'])
 elif sys.argv[1]=='swap':prepare('swap',32,2112,['opening','16'],1)
 elif sys.argv[1]=='long':prepare('long',32,2112,['48','64','96','200'])
