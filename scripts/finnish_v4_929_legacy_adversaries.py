from finnish_v4_929_legacy_salad import *
SENTENCES={};TRANSITIONS={};DICTS={}
NUMBERS={27:'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split(),30:'nolla yksi kaksi kolme neljä viisi kuusi seitsemän kahdeksan yhdeksän kymmenen yksitoista kaksitoista kolmetoista neljätoista viisitoista kuusitoista seitsemäntoista kahdeksantoista yhdeksäntoista kaksikymmentä'.split()}
def sentences(A):
 if A not in SENTENCES:
  ss=[];abc=set(alphabet(A))
  for bid in SETS[A]['T']:
   raw=(O/f'pg{bid}.txt').read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);raw=raw[start.end():end.start()]
   for s in re.split(r'[.!?]',raw):
    s=' '.join(''.join(c if c in abc else ' ' for c in s.lower()).split())
    if 10<=len(s)<=35 and len(s.split())>=3:ss.append(s)
  assert len(ss)>10;SENTENCES[A]=ss
 return SENTENCES[A]
def terminal(A,n,kind,rng,phrase=None,exclude=()):
 if kind=='DICTIONARY':
  if A not in DICTS:
   text=' '.join(sorted(models(A)['lex']))+' ';starts=[m.start() for m in re.finditer(r'(?<!\S)\S',text)];DICTS[A]=(text,starts,{})
  text,starts,cache=DICTS[A]
  if n not in cache:cache[n]=[t for t in starts if t+n<len(text) and text[t+n-1]!=' ' and text[t+n]==' ']
  opts=[t for t in cache[n] if alphabet(A).index(text[t]) not in exclude];assert opts,('DICTIONARY_WINDOW',A,n,exclude)
  t=rng.choice(opts);return text[t:t+n]
 if kind=='REFRAIN':
  ws=phrase.split();rotations=[ws[j:]+ws[:j] for j in range(len(ws)) if alphabet(A).index(ws[j][0]) not in exclude]
  if rotations:s='';unit=' '.join(rng.choice(rotations))+' '
  else:s=salad_segment(A,8,True,rng,exclude);unit=phrase+' '
  while len(s)+len(unit)<=n-2:s+=unit
  left=n-len(s)
  return s+salad_segment(A,left,False,rng)
 if kind=='NUMBERS':
  s=''
  while True:
   opts=[w for w in NUMBERS[A] if len(s)+len(w)+1<=n-2 and (s or alphabet(A).index(w[0]) not in exclude)]
   if not opts:break
   s+=rng.choice(opts)+' '
  return s+salad_segment(A,n-len(s),False,rng)
 if kind=='MARKOV':
  m=models(A)
  if A not in TRANSITIONS:
   d=collections.defaultdict(list)
   for (a,b),c in m['pairs'].items():d[a].append((b,c))
   TRANSITIONS[A]=d
  s='';prev=None
  while n-len(s)>15:
   opts=[(w,c) for w,c in TRANSITIONS[A].get(prev,[]) if len(w)+1<=n-len(s)-2]
   if opts:w=rng.choices([w for w,c in opts],weights=[c for w,c in opts])[0]
   else:w=salad_segment(A,min(12,n-len(s)-2),True,rng,exclude if not s else ()).split()[0]
   s+=w+' ';prev=w
  return s+salad_segment(A,n-len(s),False,rng)
 raise ValueError(kind)
def structured(A,kind,seed):
 rng=random.Random(seed);bk=book(SETS[A]['T'][seed%2],A);texts=['']*9;phrase=rng.choice(sentences(A)) if kind=='REFRAIN' else None
 def grow(node,start,exclude=()):
  if isinstance(node,int):ids=[node];end=L[node];children=[];leaf=True
  else:ids,end,children=node;leaf=False
  if leaf:s=terminal(A,end-start,kind,rng,phrase,exclude)
  else:s=bk.choose(end-start,True,rng,exclude)[0]
  for b in ids:texts[b]+=s
  used=[]
  for child in children:used.append(grow(child,end,used))
  return alphabet(A).index(s[0])
 grow(TOPO,0);pt=[sequence(s,A).tolist() for s in texts];validate_plan(pt,A);return pt

def validate_plan(pt,A):
 assert [len(b) for b in pt]==L and all(0<=x<A for x in sum(pt,[]))
 assert all(pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f] for i,j,f in TREE)
 flat=sum(pt,[]);assert all(len({flat[i] for i in g})==1 for g in PL['groups'])
def packet(A,kind,i,stage):
 base={'C':917100000,'H':917200000}[stage];k=['NATURAL','NONE','WORD_SALAD','DICTIONARY','REFRAIN','NUMBERS','MARKOV'].index(kind);seed=base+A*100000+k*10000+i
 if kind=='NATURAL':pt=natural(A,SETS[A][stage][i%len(SETS[A][stage])],seed)['plaintext']
 elif kind=='NONE':pt=gibbs(A,seed)[0]
 elif kind=='WORD_SALAD':pt=salad(A,seed)
 else:pt=structured(A,kind,seed)
 validate_plan(pt,A);return pt,seed
