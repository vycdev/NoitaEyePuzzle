"""Unchanged SELECTOR1076 ranking and A27v3 report adapter."""
from m94_1131_static import *
import shutil,urllib.request,unicodedata
_MODEL=None;_TABLE=None

def locate(rel):
 assert not any(x in rel.lower() for x in ['longjob','long_job','long-job','m69_queue','cb1129','rj1130'])
 for lane in [2,3,1,*range(4,16)]:
  root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}');p=root/rel
  if p.exists():return p
 raise FileNotFoundError(rel)
def language_prepare():
 old=read(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json');pins=[]
 for rel,dest,h in [(old['table']['path'],G/'selector27.bin',TABLE_SHA),('generated/fs1076/lm27.npy',G/'lm27.npy','80e170ca40f8420c3098cf767158461e2ac0fc6bc856ca96decd92b19a95f1db')]:
  source=locate(rel);assert sha(source)==h;shutil.copyfile(source,dest);pins.append(dict(source=str(source),copied=pin(dest)))
 for bid in [11,84]:
  source=locate(f'generated/fs1076/books/TRAIN{bid}.txt');shutil.copyfile(source,G/f'books/TRAIN{bid}.txt');pins.append(dict(source=str(source),copied=pin(G/f'books/TRAIN{bid}.txt')))
 write(R/'LANGUAGE1131.json',dict(selector=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),scorer=pin(ROOT/'results/free_select_1076_20261105/SCORER1076.json'),A27_v3=V3_SHA,copies=pins,selection='Sum frozen1076order5log conditional probabilities, reset each body; exact ties use flattened source rank text then key. Complete sets only.',readability='A27v3 frozen unchanged report and null veto only; no training on fresh pilot books.'))

def model():
 global _MODEL
 if _MODEL is None:
  texts=[(G/f'books/TRAIN{b}.txt').read_text() for b in [11,84]];counts=collections.Counter(w for text in texts for w in text.split());pairs=collections.Counter((a,b) for text in texts for a,b in zip(text.split(),text.split()[1:]))
  _MODEL=dict(counts=counts,pairs=pairs,total=sum(counts.values()),V=len(counts),lp=np.load(G/'lm27.npy'),base=dict(ngram_floor=-2007.5453470565105,word_ceiling=2076.646370214399),rule=dict(alpha=1,llr_floor=-2.5039815487179156,repeat_ceiling=.07380952380952381,ascending_ceiling=.6561797752808989))
 return _MODEL
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())

def score1076(pt):
 global _TABLE
 if _TABLE is None:_TABLE=np.memmap(G/'selector27.bin',dtype='<f8',mode='r')
 offset={j:sum(27**i for i in range(1,j)) for j in range(1,6)};total=0.
 for row in pt:
  context=0
  for t,a in enumerate(row):
   j=min(5,t+1);context=(context*27+a)%(27**j);total+=float(_TABLE[offset[j]+context])
 return total

def select_complete(rec,solutions):
 if rec['status']!='COMPLETE':return dict(status='UNRESOLVED',selected=None),None
 if not solutions:return dict(status='EMPTY',selected=None,readable=False),None
 ranked=sorted(solutions,key=lambda w:(-score1076(w['plaintext']),sum(w['plaintext'],[]),w['key']))
 chosen=ranked[0];feat=features(chosen['plaintext']);ind=independent_features(chosen['plaintext']);assert all(abs(feat[k]-ind[k])<1e-7 for k in feat)
 return dict(status='SELECTED',selected_key=chosen['key'],selected_plaintext_sha256=hashlib.sha256(json.dumps(chosen['plaintext']).encode()).hexdigest(),score1076=score1076(chosen['plaintext']),A27_v3=feat,readable=feat['accepted_v3'],candidates=len(solutions)),chosen

def fetch_book(bid):
 p=G/f'books/PG{bid}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
 if not p.exists():
  with urllib.request.urlopen(url,timeout=20) as f:p.write_bytes(f.read())
 raw=p.read_text(encoding='utf-8-sig');title=re.search(r'^Title:.*?(?=\n\n)',raw,re.M|re.S);lang=re.search(r'^Language:\s*(.+)',raw,re.M);assert lang and lang[1].strip()=='English','Not English';title=title[0] if title else 'UNKNOWN'
 assert not re.search(r'\b(poems?|poetry|verse|fables|plays?|dictionary|songs|nonsense|phrasebook|index|indices|sonnets?|hymns?|dramatic|tragedy|comedy|ballads?|handbook|manual|bibliography|catalogue)\b',title,re.I),'Not prose title'
 start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert start and end,'Public boundaries'
 body=unicodedata.normalize('NFKD',raw[start.end():end.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',body).strip();assert len(norm)>25000,'Source too short';ratio=sum(len(z)>55 for z in body.splitlines())/max(1,sum(bool(z.strip()) for z in body.splitlines()));assert ratio>=.45,'Insufficient prose formatting'
 pp=G/f'books/A27_{bid}.txt';pp.write_text(norm)
 return dict(book=bid,title=title,language='English',url=url,raw=pin(p),normalized=pin(pp),collapsed_sha256=hashlib.sha256(norm.replace(' ','').encode()).hexdigest(),normalized_newline_sha256=hashlib.sha256((norm+'\n').encode()).hexdigest(),characters=len(norm),long_line_fraction=ratio)

def sources(phase):
 res=read(R/'RESERVATIONS1131.json');inv=read(G/'freshness_inventory.json');prior=set(inv['ids']);hashes=set(inv['hashes']);pool=res['reserved_ids'][:80] if phase=='pilot' else res['reserved_ids'][80:160];need=2 if phase=='pilot' else 4;rows=[];rejected=[]
 for bid in pool:
  clock('stage3_source_before',phase=phase,book=bid);assert bid not in prior
  try:
   book=fetch_book(bid);assert not {book['raw']['sha256'],book['normalized']['sha256'],book['collapsed_sha256'],book['normalized_newline_sha256']}&hashes,'Prior source hash collision';rows.append(book);print('SOURCE',phase,bid,book['title'].replace('\n',' '),flush=True)
  except Exception as e:rejected.append(dict(book=bid,error=repr(e)))
  write(R/f'{phase.upper()}_SOURCES1131.json',dict(before_cohort=True,books=rows,used_ids=[b['book'] for b in rows],rejected=rejected,source_law='First eligible English prose sources in the pre-reserved80-IDslot; title/language/size/format/hash preflight, no recovery outcomes used. Protected/running namespaces excluded from audit, no freshness assurance for those hidden paths.'))
  if len(rows)==need:break
 assert len(rows)==need,'Frozen source preflight pool exhausted'
 res['used_ids']=sorted(set(res['used_ids'])|{b['book'] for b in rows});write(R/'RESERVATIONS1131.json',res)
 return rows

def strict_null(parent,seed):
 if any(x==y for row in parent for x,y in zip(row,row[1:])):raise ValueError('STRICT_NULL_PARENT_HAS_DOUBLE: no source/key/seed redraw')
 ns=dict(globals());defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},ns)
 return ns['make_null'](None,parent,seed,truth=None)
