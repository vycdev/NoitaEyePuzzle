"""Separately written public-book, literal projection, word and lag oracle. No producer imports."""
import pathlib,json,re,functools,collections,itertools,hashlib
P=pathlib.Path(__file__).resolve().parent;G=P/'generated'
def ratio(a,b):return a/b if b else None
@functools.lru_cache(maxsize=9)
def book(bookid):
 meta=json.loads((G/'factory/results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books'];b=next(b for b in meta if b['book']==bookid)
 raw=(G/'factory'/b['path']).read_text();begin=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',raw,re.I)
 if begin:raw=raw[begin.end():]
 end=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',raw,re.I)
 if end:raw=raw[:end.start()]
 alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ '+('' if b['language']=='en' else '') if b['language']=='en' else 'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '
 text=re.sub('[^A-Z]+' if b['language']=='en' else '[^A-ZÄÖÅ]+',' ',raw.upper()).strip();words=text.split(' ')
 return {'text':text,'alphabet':alphabet,'vocab':set(words),'bigrams':set(zip(words,words[1:]))}
def boundary_spans(text,length):
 # Deliberately scan end positions; producer index scans starts.
 out=[]
 for end in range(1,len(text)+1):
  start=end-length
  if start>=0 and text[end-1]!=' ' and (end==len(text) or text[end]==' ') and text[start]!=' ' and (start==0 or text[start-1]==' '):out.append(start)
 return out
def intervals(text):
 at=0;out=[]
 for token in text.split(' '):
  if token:out.append((at,at+len(token),token))
  at+=len(token)+1
 return out
def language(texts,b,offers):
 v=b['vocab'];bg=b['bigrams'];txt=b['text'];num=den=edge_num=edge_den=pair_num=pair_den=0
 for text in texts:
  tokens=intervals(text);complete=[]
  for a,z,w in tokens:
   full=a>0 and z<len(text) and text[a-1]==' ' and text[z]==' '
   if full:num+=w in v;den+=1;complete.append((a,z,w))
   else:edge_num+=w in v;edge_den+=1
  for x,y in zip(complete,complete[1:]):
   pair_num+=(x[2],y[2]) in bg;pair_den+=1
 words_n=words_d=boundary_n=pairs_n=pairs_d=0;per=[]
 for offer in offers:
  s,e=offer['at'],offer['at']+offer['length'];ws=[(a,z,w) for a,z,w in intervals(txt[s:e]) if (s+a==0 or txt[s+a-1]==' ') and (s+z==len(txt) or txt[s+z]==' ')]
  for body,start in offer['targets']:
   text=texts[body];kept=[]
   for a,z,w in ws:
    equal=text[start+a:start+z]==w;words_n+=equal;words_d+=1
    bounded=equal and (start+a==0 or text[start+a-1]==' ') and (start+z==len(text) or text[start+z]==' ');boundary_n+=bounded;kept.append(equal)
   for (a,z,w),(aa,zz,ww) in zip(ws,ws[1:]):
    if txt[s+z:s+aa]!=' ':continue
    pairs_d+=1;pairs_n+=text[start+a:start+zz]==txt[s+a:s+zz]
   per.append({'entry':offer['entry'],'body':body,'offered_words':len(ws),'retained_words':sum(kept)})
 return dict(vocab_complete_n=num,vocab_complete_d=den,vocab_complete_fraction=ratio(num,den),vocab_edge_n=edge_num,vocab_edge_d=edge_den,vocab_edge_fraction=ratio(edge_num,edge_den),vocab_pair_n=pair_num,vocab_pair_d=pair_den,vocab_pair_fraction=ratio(pair_num,pair_den),donor_word_n=words_n,donor_word_d=words_d,donor_word_fraction=ratio(words_n,words_d),donor_bounded_word_n=boundary_n,donor_bounded_word_fraction=ratio(boundary_n,words_d),donor_pair_n=pairs_n,donor_pair_d=pairs_d,donor_pair_fraction=ratio(pairs_n,pairs_d),offer_target_counts=per)
def components(edges,vertices):
 adj=collections.defaultdict(list)
 for a,b in edges:adj[a].append(b);adj[b].append(a)
 seen=set();groups=[];ix={}
 for v in vertices:
  if v in seen:continue
  waiting=[v];seen.add(v);members=[]
  while waiting:
   x=waiting.pop();members.append(x)
   for y in adj[x]:
    if y not in seen:seen.add(y);waiting.append(y)
  members.sort();i=len(groups)
  for x in members:ix[x]=i
  groups.append(members)
 return groups,ix
def lag_oracle(bodies):
 hits=[0]*64;exposure=[0]*64
 for i in range(len(bodies)):
  for j in range(i):
   different=[k for k in range(min(len(bodies[i]),len(bodies[j]))) if bodies[i][k]!=bodies[j][k]]
   if not different or different[0]==0:continue
   for pos in range(different[0]+1,min(len(bodies[i]),len(bodies[j]),different[0]+65)):
    k=pos-different[0]-1;exposure[k]+=1;hits[k]+=bodies[i][pos]==bodies[j][pos]
 return hits,exposure
