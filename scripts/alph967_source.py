"""New public prose; normalized verbatim windows at declared artificial seams."""
from alph967_common import *
from alph967_models import tokens,rate
import urllib.request
CACHE={}
def sources():
 paths=['results/marathon65_20261103/SOURCES.json','results/marathon64_20261103/SOURCES.json','results/marathon63_20261103/SOURCES.json','results/marathon62_20261102/SOURCES.json','results/m61_gate_eye_20261102/SOURCES.json','results/m60_eye_run_20261102/SOURCES.json','results/deck_naming_961_20261103/SOURCES_R2.json','results/deck_naming_961_20261103/SOURCE_FRESHNESS_ADDITIONAL_AUDIT.json']
 old=set();audit=[];seen=set()
 def visit(x,k=''):
  if isinstance(x,dict):
   for a,v in x.items():
    if a.isdigit()and k in('books','book_hashes','gate_books'):old.add(int(a))
    visit(v,a)
  elif isinstance(x,list):
   for v in x:visit(v,k)
  elif isinstance(x,int)and(k in('book','books','book_id','gutenberg_id','pg','bids','sources_hard','sources_pilot','sources_gate')or'book_ids'in k or k.startswith('excluded')):old.add(x)
  elif isinstance(x,str):
   for z in re.findall(r'(?:pg|epub/|text)(\d+)',x):old.add(int(z))
 def receipt(rel):
  if rel in seen:return
  seen.add(rel);p=ROOT/rel
  if not p.exists():return
  x=read(p);visit(x);audit.append(dict(path=rel,sha256=sha(p)))
  if isinstance(x,dict):
   for a in x.get('audit',[]):
    if isinstance(a,dict)and isinstance(a.get('path'),str)and a['path'].endswith('.json'):receipt(a['path'])
 for p in paths:receipt(p)
 for rel in ['notes/MARATHON59_DECODE_20261102.md','notes/MARATHON60_20261102.md','notes/M61_GATE_EYE_20261102.md','notes/MARATHON62_20261102.md','notes/MARATHON63_20261103.md','notes/MARATHON64_20261103.md','notes/H3A27_MARATHON65_20261103.md']:
  text=(ROOT/rel).read_text();audit.append(dict(path=rel,sha256=sha(ROOT/rel)))
  for match in re.finditer(r'PG\s*(\d+(?:\s*[,/]\s*\d+)*)',text):old.update(map(int,re.findall(r'\d+',match[1])))
 candidates={'English':[1709,4313,11666,558,599,573,3136,4267,1221,361,560,4309],'Finnish':[13140,10480,11295,10492,13976,12612,26559,76525,76011,71269,77185]}
 chosen={lang:[b for b in bids if b not in old][:6]for lang,bids in candidates.items()};assert all(len(v)==6 for v in chosen.values()),('SOURCE_SHORTAGE',chosen)
 freeze=dict(chosen=chosen,pilot={k:v[:2]for k,v in chosen.items()},gate={k:v[2:]for k,v in chosen.items()},excluded_book_ids=sorted(old),audit=audit,selection='First six disjoint candidates per language, before download or any study generation. Gate four are distinct from pilot two.',normalization='Case fold with lower(); retain exact alphabet characters, drop others. Raw curly quotes are dropped; no transliteration. English A26/A30P and Finnish A29.',packet_law='Concatenated verbatim normalized windows, exact opening trie and18 shifted34-unit copied pairs; artificial seams. No source-score filtering.',before_any_study_generation=True)
 write(R/'SOURCE_FREEZE.json',freeze);rows=[]
 for lang,bids in chosen.items():
  for bid in bids:
   p=G/'books'/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
   if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=40).read())
   raw=p.read_text(encoding='utf-8-sig');language=re.search(r'^Language:\s*(.*)',raw,re.M);assert language and lang in language[1],(bid,language[1]if language else None)
   a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z
   body=raw[a.end():z.start()];norm={}
   for alpha in(['A29']if lang=='Finnish'else['A26','A27','A30P']):
    text=strip(body,alpha);assert len(text)>10000
    out=G/'books'/f'{alpha}_{bid}.txt';out.write_text(text);norm[alpha]=dict(sha256=sha(out),characters=len(text))
   rows.append(dict(book=bid,url=url,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1],language=lang,raw_sha256=sha(p),normalized=norm))
   clock('source_download_checkpoint',book=bid)
 write(R/'SOURCES.json',dict(books=rows,freeze_sha256=sha(R/'SOURCE_FREEZE.json')))
def packet(m,alpha,bid,seed,key):
 if(alpha,bid)not in CACHE:CACHE[alpha,bid]=(G/'books'/f'{alpha}_{bid}.txt').read_text()
 text=CACHE[alpha,bid];rng=random.Random(seed);pt=['']*9;windows=[]
 def window(prefix,n,trailing=False,exclude=()):
  if not n:return'',None
  before=tokens(m,prefix,alpha);target=len(before)+n
  for attempt in range(30000):
   off=rng.randrange(len(text)-4*n-20);chunk=text[off:off+4*n+20]
   for end in range(1,min(len(chunk),4*n+10)+1):
    part=chunk[:end];zs=tokens(m,prefix+part,alpha)
    if len(zs)>target:break
    if len(zs)!=target or zs[:len(before)]!=before:continue
    if trailing and' 'in ALPH[alpha]and part[-1]!=' ':continue
    if zs[len(before)]in exclude:continue
    return part,dict(book=bid,alphabet=alpha,offset=off,length=end)
  raise RuntimeError(('SOURCE_WINDOW_EXHAUSTED',m,alpha,bid,n,trailing))
 def grow(node,start,exclude=()):
  if isinstance(node,int):ids,end,children=[node],L[node],[]
  else:ids,end,children=node
  part,w=window(pt[ids[0]],end-start,bool(children),exclude)
  for b in ids:pt[b]+=part;windows.append(dict(body=b,**w))
  used=[]
  for child in children:used.append(grow(child,end,used))
  return tokens(m,pt[ids[0]],alpha)[start]
 grow(TOPO,0);initial=pt[:];pairs=[];schedule=collections.defaultdict(list)
 for gi,(bodies,starts)in enumerate(GROUPS):
  passage,w=window('',34,True)
  for b,s in zip(bodies,starts):schedule[b].append((s,passage,w,gi))
  for i,b in enumerate(bodies):
   for j in range(i+1,len(bodies)):pairs.append([b,starts[i],bodies[j],starts[j],34])
 for b in range(9):
  zs=tokens(m,initial[b],alpha);prefix=next(initial[b][:e]for e in range(1,len(initial[b])+1)if tokens(m,initial[b][:e],alpha)==zs[:OPEN[b]])
  new=prefix
  for s,passage,w,gi in sorted(schedule[b])+[(L[b],'',None,-1)]:
   n=s-len(tokens(m,new,alpha));exclude=[]
   if len(tokens(m,new,alpha))==OPEN[b]:
    exclude=[tokens(m,pt[c],alpha)[OPEN[b]]for i,c,f in TREE if i==b and f==OPEN[b]]+[tokens(m,pt[c],alpha)[OPEN[b]]for c,j,f in TREE if j==b and f==OPEN[b]]
    if m in('D1','D2','BW')and OPEN[b]==24:
     exclude+=[tokens(m,pt[c],alpha)[24]*rate(m,key[2],c,24)*pow(rate(m,key[2],b,24),-1,83)%83 for c in range(3)if c!=b]
   # Require stable greedy tokenization when the following copied phrase joins.
   for attempt in range(30000):
    part,wi=window(new,n,bool(passage),exclude);trial=new+part
    if passage and tokens(m,trial+passage,alpha)!=tokens(m,trial,alpha)+tokens(m,passage,alpha):continue
    break
   else:raise RuntimeError('SEAM_SEARCH_EXHAUSTED')
   new=trial
   if wi:windows.append(dict(body=b,**wi))
   if passage:new+=passage;windows.append(dict(body=b,group=gi,**w))
  assert len(tokens(m,new,alpha))==L[b];pt[b]=new
 code=[tokens(m,s,alpha)for s in pt];validate_framing(code)
 for b,s,c,t,n in pairs:assert code[b][s:s+n]==code[c][t:t+n]
 return dict(plaintext=pt,pairs=pairs,windows=windows,seed=seed,book=bid,alphabet=alpha,model=m)
def provenance(src):
 for b,s in enumerate(src['plaintext']):
  reached={0}
  for w in src['windows']:
   if w['body']!=b:continue
   text=CACHE.setdefault((w['alphabet'],w['book']),(G/'books'/f'{w["alphabet"]}_{w["book"]}.txt').read_text());part=text[w['offset']:w['offset']+w['length']]
   reached|={p+len(part)for p in list(reached)if s.startswith(part,p)}
  assert len(s)in reached,('PROVENANCE',b)
 return sum(map(len,src['plaintext']))
if __name__=='__main__':stage('sources',sources)
