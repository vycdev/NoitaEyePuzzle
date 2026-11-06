"""Reserved public prose and the1119 joined-prose source, parity specialized."""
from cn1139_common import *
import ctypes
import numpy as np
import xml.etree.ElementTree as ET
BOUNDS=[0,2,5,9,20,24,28,32,36,49]
def qualify():
 clock('stage2_metadata_before');res=read(R/'RESERVATIONS1139.json');qualified=[];attempts=[]
 for book in res['reserved_ids']:
  p=G/f'metadata/PG{book}.rdf';p.parent.mkdir(parents=True,exist_ok=True);url=f'https://www.gutenberg.org/ebooks/{book}.rdf'
  try:
   if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=25).read())
   root=ET.fromstring(p.read_bytes());ns={'d':'http://purl.org/dc/terms/','r':'http://www.w3.org/1999/02/22-rdf-syntax-ns#','p':'http://www.gutenberg.org/2009/pgterms/'}
   title=root.find('.//d:title',ns).text;subjects=[' '.join(e.itertext()).strip() for e in root.findall('.//d:subject',ns)]
   sizes=[int(f.find('d:extent',ns).text) for f in root.findall('.//p:file',ns) if '.txt' in f.attrib.get('{'+ns['r']+'}about','') and f.find('d:extent',ns) is not None]
   good=bool(sizes) and min(sizes)>=100000 and any(re.search('fiction|short stories',s,re.I) for s in subjects) and not re.search('poem|poetr|verse|songs|lyrics|ballads|sonnet|comedy|traged|shakespeare|milton|homer|dante|virgil|plays|drama|beowulf',' '.join([title,*subjects]),re.I)
   row=dict(book=book,title=title,subjects=subjects,qualifies=good,text_file_sizes=sizes,metadata=pin(p),url=url);attempts.append(row)
   if good:qualified.append(row);print('QUALIFIED',book,title,flush=True)
  except Exception as ex:attempts.append(dict(book=book,error=repr(ex)))
  if len(qualified)==8:break
 assert len(qualified)==8,'Need eight distinct reserved prose-qualified books before content'
 ids=[r['book'] for r in qualified];write(R/'SOURCE_PLAN1139.json',dict(status='FROZEN_BEFORE_CONTENT',qualified_ids=ids,metadata=qualified,roles=dict(pilot=ids[:4],gate=ids[4:8]),attempts=attempts,selection='First8ascending reserved IDs with fiction/short-story metadata, text>=100000bytes and explicit nonverse/nondrama title/subject filter. First4pilot,next4gate. No solver-based book choice.',source_builder=pin(ROOT/'scripts/ks1119_sources.py'),specialization='Fixed rank-parity actions replace unknown3-action map. Otherwise verbatim normalized fragments, explicit joins and exact public mask/forks. Before49, bodies0/1 use equal rank parities per clock, the sufficient support restriction used by1109synthetic(), so their physical decks stay identical. This is a disclosed source prior, not a recovered property of Eye plaintext.'))
 clock('stage2_metadata_complete',books=ids);checkpoint('stage2 reserve eight disjoint prose-qualified pilot and gate books')
# Bind the prior normalization/freshness function without importing old namespaces.
node=next(n for n in ast.parse((ROOT/'scripts/cf1132_runtime.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='fetch')
src=ast.unparse(node).replace('SOURCE_PLAN1132','SOURCE_PLAN1139').replace('RESERVATIONS1132','RESERVATIONS1139');exec(compile(src,'pinned_fetch1139','exec'),globals())

_pinned_fetch=fetch
def fetch(book):
 result=_pinned_fetch(book);p=G/'source_hash_history.json';seen=read(p) if p.exists() else {};other={h for b,hs in seen.items() if b!=str(book) for h in hs};assert not other.intersection(result['source_hashes']),'SOURCE_HASH_REUSE_WITHIN1139';seen[str(book)]=result['source_hashes'];write(p,seen);return result

def fragmented(m,seed,books):
 """1119fragment geometry; deterministic rank-parity support as1109synthetic."""
 rng=random.Random(seed);deck=list(range(83));rng.shuffle(deck);U=m['actions'];book=rng.choice(books);s=(G/f'books/A27_{book}.txt').read_text();windows=[];rejections=[];ct=[[] for _ in L];pt=[[] for _ in L];D=[deck[:] for _ in L]
 def groups(lo,hi):
  roots=list(range(9))
  def root(a):
   while roots[a]!=a:a=roots[a]
   return a
  for i,j,f in TREE:
   if f>=hi:roots[root(i)]=root(j)
  if lo in [28,36]:roots[root(0)]=root(1)
  d=collections.defaultdict(list)
  for b in range(9):d[root(b)].append(b)
  return sorted(d.values(),key=min)
 def attempt(bs,lo,hi):
  length=hi-lo
  for trial in range(100000):
   off=rng.randrange(len(s)-length);frag=[ABC.index(c) for c in s[off:off+length]];newct={};newD={};valid=True
   # Same parity across the two first49bodies is a frozen sufficient support
   # restriction. It prevents nonbacktracking fragment choices from stranding
   # the later equality joins. It never conditions on recovery/search outcomes.
   if lo<49 and 1 in bs and 0 not in bs and len(pt[0])>=hi and any(a%2!=b%2 for a,b in zip(frag,pt[0][lo:hi])):continue
   for b in bs:
    dd=D[b][:];row=[]
    for a in frag:
     g=dd[a]
     if (row and row[-1]==g) or (not row and ct[b] and ct[b][-1]==g):valid=False;break
     row.append(g);dd=[dd[x] for x in U[a%2]]
    if not valid:break
    newct[b]=row;newD[b]=dd
   if valid:
    for b in bs:
     for j in range(9):
      if j==b:continue
      other=newct[j] if j in newct else ct[j][lo:hi]
      if len(other)!=length:continue
      f=fork(min(b,j),max(b,j))
      for k,(x,y) in enumerate(zip(newct[b],other)):
       t=lo+k;eq=x==y
       if (t<f and not eq) or (t==f and eq) or ({b,j}=={0,1} and t<49 and eq!=MASK[t]):valid=False;break
      if not valid:break
     if not valid:break
   if valid:
    for b in bs:pt[b]+=frag;ct[b]+=newct[b];D[b]=newD[b];windows.append(dict(book=book,body=b,body_start=lo,offset=off,length=length,starts_inside_word=off>0 and s[off-1]!=' '))
    rejections.append(dict(bodies=bs,start=lo,length=length,rejected=trial));return
  raise RuntimeError(('FRAGMENT_SUPPORT_EXHAUSTED',seed,bs,lo,hi))
 for lo,hi in zip(BOUNDS,BOUNDS[1:]):
  for bs in groups(lo,hi):attempt(bs,lo,hi)
 for b,ln in enumerate(L):attempt([b],49,ln)
 assert encrypt(m,pt,deck)==ct;assert all(lcp(ct[i],ct[j])==f for i,j,f in TREE);actual=[a==b for a,b in zip(ct[0][:49],ct[1][:49])];assert actual==MASK;assert not any(a==b for row in ct for a,b in zip(row,row[1:]))
 return dict(seed=seed,model=m,books=[book],naming=deck,plaintext=pt,ciphertext=ct,source=dict(law='Verbatim normalized prose with exact1119fragment geometry and disclosed rank-parity support restriction forbody0/1first49; no random source characters, no language/search conditioning.',windows=windows,joins=BOUNDS[1:],fragment_rejections=rejections,mask49=actual,mask49_matches_frozen=True,qualification='Joined prose, not one continuous passage. Same-parity prior before49is synthetic support, not an Eye claim.'))
defs(ROOT/'scripts/ks1119_sources.py',{'prepare_nulls','strict_null'},globals())
if __name__=='__main__':qualify()
