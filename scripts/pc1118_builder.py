"""BUILDER1118: disclosed natural-prose fragment joins, never random letters."""
from pc1118_model import *
import numpy as np
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect','frozen_detect','merged','closure'},globals())
def prepare_detectors():
 for src,out in [('rt1065_native.cpp','independent.dylib'),('m61_core751.cpp','frozen751.dylib')]:subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts'/src),'-o',str(G/out)],check=True)
def fetch(book):
 assert book in read(R/'RESERVATIONS1118.json')['reserved_ids'],'UNRESERVED_SOURCE'
 p=G/f'books/PG{book}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt'
 if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=30).read())
 raw=p.read_text(encoding='utf-8-sig');language=re.search(r'^Language:\s*(.+)$',raw,re.M);title=re.search(r'^Title:\s*(.+)$',raw,re.M);assert language and language[1].strip()=='English','NOT_ENGLISH'
 lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert lo and hi
 text=''.join(c for c in unicodedata.normalize('NFKD',raw[lo.end():hi.start()].lower())if not unicodedata.combining(c));text=' '.join(re.sub('[^a-z]+',' ',text).split());assert len(text)>20000,'SHORT_SOURCE'
 norm=G/f'books/A27_{book}.txt';norm.write_text(text);old=read(G/'freshness_inventory.json');hashes=[sha(p),sha(norm),hashlib.sha256(text.replace(' ','').encode()).hexdigest()];assert not set(hashes)&set(old['hashes']),'PREVIOUS_SOURCE_HASH'
 return dict(book=book,title=title[1].strip(),url=url,raw=pin(p),normalized=pin(norm),hashes=hashes)

def qualification(ct):
 hits=independent_detect(ct);assert hits==frozen_detect(ct)
 checks=dict(lengths=list(map(len,ct))==L,no_adjacent_doubles=not any(x==y for row in ct for x,y in zip(row,row[1:])),opening_tree=all(lcp(ct[i],ct[j])==k for i,j,k in TREE),first49_mask=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK)
 return dict(qualified=all(checks.values()),checks=checks,detected_spans=len(hits),detected_length_range=[min(h['n']for h in hits),max(h['n']for h in hits)]if hits else None,Eye_comparator=dict(detected_spans=18,detected_length_range=[25,34]),hits=hits)

def plant(m,seed,book):
 rng=random.Random(seed);text=(G/f'books/A27_{book}.txt').read_text();naming=list(range(83));rng.shuffle(naming)
 starts=[p for p in range(200,len(text)-250)if text[p-1]==' '];words={}
 for mm in re.finditer(r'(?<![a-z])[a-z]{4}(?![a-z])',text):words.setdefault(mm[0],mm.start())
 active={ABC[a]for a in m['R']}
 def alternatives(word):return sorted(w for w in words if all(a!=b for a,b in zip(word,w))and sum(c in active for c in w)==sum(c in active for c in word))
 roots=[]
 for p in starts:
  s=text[p:p+49]
  if s[23]==' 'and s[28]==' 'and s[31]==' 'and s[36]==' 'and s[24:28].isalpha()and s[32:36].isalpha()and alternatives(s[24:28])and alternatives(s[32:36]):roots.append(p)
 assert roots,'NO_NATURAL_ROOT_WITH_TWO_FOUR_LETTER_WORDS'
 repeats=collections.defaultdict(list)
 for p in starts:repeats[text[p:p+30]].append(p)
 phrase,occ=min(repeats.items(),key=lambda kv:(-len(kv[1]),kv[0]));assert len(occ)>=2,'NO_NATURAL_REPEATED_30PHRASE'
 rejections=[]
 for attempt in range(200):
  root=rng.choice(roots);base=text[root:root+49];six_candidates=[p for p in starts if text[p:p+2]==base[:2]and text[p+2]!=base[2]]
  if not six_candidates:rejections.append(dict(attempt=attempt,reason='no_six_body_branch'));continue
  six=rng.choice(six_candidates);sixroot=text[six:six+20];rows=[];pieces=[];prefixes=[49,49,24,5,9,5,20,20,20]
  used=set();forbidden={2:{base[24]},3:{sixroot[5]},4:{sixroot[9]},5:{sixroot[5]},6:set(),7:set(),8:set()}
  w1=rng.choice(alternatives(base[24:28]));w2=rng.choice(alternatives(base[32:36]));forbidden[2].add(w1[0])
  continuations=[]
  for b,length in enumerate(L):
   prefix=base if b<2 else base[:24]if b==2 else sixroot[:prefixes[b]]
   desc=[dict(output_start=0,output_end=len(prefix),source_start=root if b<3 else six,source_end=(root if b<3 else six)+len(prefix),role='copied natural opening')]
   if b==1:
    prefix=base[:24]+w1+base[28:32]+w2+base[36:49]
    desc=[dict(output_start=a,output_end=z,source_start=p,source_end=p+z-a,role=role)for a,z,p,role in [(0,24,root,'opening copy'),(24,28,words[w1],'natural four-letter word quote'),(28,32,root+28,'opening phrase copy'),(32,36,words[w2],'natural four-letter word quote'),(36,49,root+36,'opening phrase copy')]]
   bad=forbidden.get(b,set());available=[p for p in starts if p not in used and text[p]not in bad];assert available
   p=rng.choice(available);used.add(p);continuations.append(p)
   if b==3:forbidden[5].add(text[p])
   if b in[6,7]:forbidden[b+1]=forbidden[b+1]|{text[q]for q in continuations[6:]}
   row=prefix+text[p:p+length-len(prefix)];desc.append(dict(output_start=len(prefix),output_end=length,source_start=p,source_end=p+length-len(prefix),role='independent fresh prose continuation'))
   rows.append(row);pieces.append(desc)
  # The same naturally recurring phrase is quoted in six bodies. Each entire
  # inserted phrase is an unedited source substring; no synthetic letter repair.
  for b in [0,1,2,6,7,8]:
   t=rng.randint(54,min(70,L[b]-32));p=occ[[0,1,2,6,7,8].index(b)%len(occ)];old=rows[b];rows[b]=old[:t]+text[p:p+30]+old[t+30:]
   nextpieces=[]
   for d in pieces[b]:
    for a,z in [(d['output_start'],min(d['output_end'],t)),(max(d['output_start'],t+30),d['output_end'])]:
     if a<z:nextpieces.append(dict(d,output_start=a,output_end=z,source_start=d['source_start']+a-d['output_start'],source_end=d['source_start']+z-d['output_start']))
   nextpieces.append(dict(output_start=t,output_end=t+30,source_start=p,source_end=p+30,role='quoted naturally recurring prose phrase'));pieces[b]=sorted(nextpieces,key=lambda d:d['output_start'])
  pt=[[ABC.index(c)for c in row]for row in rows];ct=encode(m,pt,naming);q=qualification(ct)
  if not q['qualified']:rejections.append(dict(attempt=attempt,reason='ciphertext_qualification',checks=q['checks']));continue
  for row,ds in zip(rows,pieces):
   assert ''.join(text[d['source_start']:d['source_end']]for d in ds)==row
   assert ds[0]['output_start']==0 and all(a['output_end']==b['output_start']for a,b in zip(ds,ds[1:]))
  return dict(member=m,seed=seed,book=book,plaintext=pt,naming=naming,ciphertext=ct,qualification=q,source=dict(law='One natural root opening copied through the declared tree; branch continuations are fresh natural prose windows. W1 quotes two natural four-letter words with equal active-letter counts to make the first49 mask. Six bodies quote an unedited naturally recurring30character prose phrase. Every fragment and seam is disclosed; whole joined bodies are NOT claimed to be continuous source windows. No random-letter repairs, source rank oracle, or solver-conditioned source redraw.',root=root,six_body_root=six,word_quotes=[w1,w2],naturally_repeated_phrase=phrase,natural_occurrences=occ,body_pieces=pieces,joins=[[d['output_start']for d in ds[1:]]for ds in pieces],continuation_offsets=continuations,attempt=attempt,rejections=rejections))
 raise RuntimeError('BUILDER200ATTEMPTS_EXHAUSTED')

def strict_null(parent,seed):
 ns=dict(globals());defs(ROOT/'scripts/m85_1079_nulls.py',{'exclusion'},ns);ns['exclusion']=ns['exclusion'];defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},ns)
 child,cert=ns['make_null'](None,parent,seed,truth=None);assert qualification(child)['qualified'];return child,cert

def build_cohort(cohort,count,seedbase,nullbase=None):
 reservations=read(R/'RESERVATIONS1118.json');books=reservations['cohorts'][cohort];members=read(R/'MEMBERS1118.json');cases=[];failures=[];sources=[]
 for b in books:
  if len(cases)>=count:break
  try:src=fetch(b);sources.append(src)
  except Exception as e:failures.append(dict(book=b,stage='fetch',reason=repr(e)));continue
  i=len(cases);seed=seedbase+i;m=random.Random(seed).choice(members)
  try:x=plant(m,seed,b)
  except Exception as e:failures.append(dict(book=b,stage='construction',reason=repr(e)));continue
  p=G/f'inputs/{cohort}{i}.json';a=G/f'answers/{cohort}{i}.json';write(p,dict(ciphertext=x['ciphertext']));write(a,x)
  case=dict(case=i,book=b,seed=seed,input=pin(p),answer=pin(a),qualification={k:v for k,v in x['qualification'].items()if k!='hits'},member=m['name'],source_receipt=dict(root=x['source']['root'],joins=x['source']['joins'],pieces=x['source']['body_pieces'],attempt=x['source']['attempt']))
  if nullbase is not None and i<4:
   null,cert=strict_null(x['ciphertext'],nullbase+i);np=G/f'inputs/{cohort}null{i}.json';cp=G/f'{cohort}nullcert{i}.json';write(np,dict(ciphertext=null));write(cp,cert);case.update(null=pin(np),null_seed=nullbase+i,null_certificate=pin(cp),null_changes=cert['changes'])
  cases.append(case);print('BUILT',cohort,i,b,case['qualification'],flush=True)
  write(G/f'{cohort}_construction_progress.json',dict(cases=cases,failures=failures))
 write(R/f'BUILDER1118_{cohort}.json',dict(status='PASS'if len(cases)==count and sum(c['qualification']['qualified']for c in cases)>=math.ceil(.75*count)else'BUILDER_FAIL',cases=cases,failures=failures,sources=sources,requested=count,qualified=sum(c['qualification']['qualified']for c in cases),qualification='Ciphertext-only lengths/no-doubles/36forks/first49mask. Detector count and range are reported against18/25-34, without an invented matching threshold.',builder=pin(ROOT/'scripts/pc1118_builder.py')))
 res=read(R/'RESERVATIONS1118.json');res['used_ids']=sorted(set(res['used_ids'])|{s['book']for s in sources});write(R/'RESERVATIONS1118.json',res)
 return cases

if __name__=='__main__':
 clock('stage1_before');prepare_detectors();build_cohort('calibration',8,1118100000,1118150000);clock('stage1_complete');checkpoint('stage1 honest Eye-shaped builder and eight calibration plants')
