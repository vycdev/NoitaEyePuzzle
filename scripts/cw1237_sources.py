"""Reserved-source natural C12 openings, joined on the published prefix tree.

Only source-boundary and public opening consistency select text. Complete
packets retain the1236 segmented suffix/mask/copy construction; every C12
string comes verbatim from a sentence or true paragraph boundary.
"""
from cw1237_common import *
import unicodedata

def normalize(s):return ' '.join(re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()).split())
defs(ROOT/'scripts/m104_1193_bank.py',{'errors','history_collisions','segment_shuffle'},globals())

@lru_cache(None)
class Corpus:
 def __init__(self,lang,half='SWAP'):
  self.rows=[];self.starts={};self.abc=ABC
  for b in read(R/'SOURCES1237.json')['books']:
   if b['language']!=lang or b['half']!=half:continue
   raw=(ROOT/b['body']['path']).read_text();txt=normalize(raw);ss=[m.start()for m in re.finditer(r'(?<![^ ])[a-z]',txt)if m.start()+140<len(txt)];assert len(ss)>100;self.rows.append((b['book'],txt,ss))
   starts={0:'document'}
   starts.update({m.end():'paragraph'for m in re.finditer(r'\n[ \t]*\n[ \t\n]*',raw)})
   starts.update({m.end():'sentence'for m in re.finditer(r'[.!?][\s\"”»]+',raw)})
   for off,kind in starts.items():
    text=normalize(raw[off:off+1000])
    if len(text)>=12:self.starts.setdefault(text[:12],[]).append(dict(book=b['book'],raw_offset=off,kind=kind,text=text))
  self.menus=[];by2=collections.defaultdict(list);by5=collections.defaultdict(list);by9=collections.defaultdict(list)
  for s in sorted(self.starts):by2[s[:2]].append(s);by5[s[:5]].append(s);by9[s[:9]].append(s)
  # Deterministic source-only joins; none are scored by a puzzle decoder.
  for prefix9,ce in sorted(by9.items()):
   pairs=[(c,e)for c in ce for e in ce if c[9]!=e[9]]
   for c,e in pairs:
    for b in by5[prefix9[:5]]:
     if b[5]==c[5]:continue
     for d in by5[prefix9[:5]]:
      if d[5]in(c[5],b[5]):continue
      for a in by2[prefix9[:2]]:
       if a[2]==b[2]:continue
       opening=[a,a,a,b,c,d,e,e,e]
       if not errors(opening)and not history_collisions(opening):self.menus.append(opening)
       if len(self.menus)>=1000:break
      if len(self.menus)>=1000:break
     if len(self.menus)>=1000:break
    if len(self.menus)>=1000:break
   if len(self.menus)>=1000:break
  assert self.menus,('NO_NATURAL_OPENING_JOIN',lang,half,len(self.starts))
 def draw(self,rng,n):
  bid,txt,ss=rng.choice(self.rows);off=rng.choice(ss);return txt[off:off+n],dict(book=bid,offset=off,length=n,word_boundary=True)

# Inherit exactly the segmented whole-packet law and replace only its first
# 12characters with one source-only natural opening join. The first12 lie
# before every mask/copy interval; all prefix equalities remain as frozen.
defs(ROOT/'scripts/cb1236_sources.py',{'source_packet'},globals())
_segmented=source_packet

def natural_packet(lang,seed,half='SWAP'):
 rng=random.Random(seed);c=Corpus(lang,half)
 # Reproduce the inherited packet routine using this half's reserved sources.
 ns=dict(globals());ns['Corpus']=lambda lang,mode='A27':c;ns['source_packet']=None
 defs(ROOT/'scripts/cb1236_sources.py',{'source_packet'},ns)
 pt,prov=ns['source_packet'](lang,seed);opening=rng.choice(c.menus)
 for b,s in enumerate(opening):pt[b][:12]=[ABC.index(ch)for ch in s]
 assert not errors(opening)and not history_collisions(opening)
 assert all(next(t for t,(a,b)in enumerate(zip(pt[i],pt[j]))if a!=b)==f for i,j,f in TREE)
 assert [a==b for a,b in zip(pt[0][:49],pt[1][:49])]==MASK
 provenance=[]
 for b,s in enumerate(opening):
  src=rng.choice(c.starts[s]);assert src['text'][:12]==s;provenance.append({k:v for k,v in src.items()if k!='text'}|dict(body=b,natural_C12=s))
 return pt,dict(segmented_suffixes=prov,natural_openings=provenance,half=half)

def precheck():
 setup();rows=[]
 for half in('SWAP','M1_6_FALLBACK'):
  for lang in('EN','FI'):
   c=Corpus(lang,half);rows.append(dict(half=half,language=lang,sources=len(c.rows),distinct_C12=len(c.starts),natural_joins=len(c.menus)))
 dump('SOURCE_BOUNDARY_PRECHECK1237',dict(utc=utc(),rows=rows,selection_before_keys=True));print(rows,flush=True)
if __name__=='__main__':precheck()
