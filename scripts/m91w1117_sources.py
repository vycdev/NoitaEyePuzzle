"""Fresh public prose and pinned language tables, copied only into this lane."""
from m91w1117_isoinv import *
import urllib.request, unicodedata, shutil
defs(ROOT/'scripts/ct1085_sources.py',{'fetch'},globals())
def sources():
 dest=R/'PILOT_SOURCES1117.json'
 if dest.exists() and len(read(dest)['books'])==4:return read(dest)['books']
 res=read(R/'RESERVATIONS1117.json');inv=read(G/'freshness_inventory.json');old=set(inv['hashes']);chosen=[];rejected=[]
 for bid in res['reserved_ids'][:80]:
  clock('stage2_source_before',book=bid)
  assert bid not in inv['ids']
  try:
   b=fetch(bid);assert not {b['raw']['sha256'],b['normalized']['sha256'],b['collapsed_sha256'],b['normalized_newline_sha256']}&old,'Previously used public source hash'
   chosen.append(b);print('SOURCE',bid,b['title'].replace('\n',' '),flush=True)
  except Exception as e:rejected.append(dict(book=bid,error=repr(e)));print('SOURCE_SKIP',bid,str(e),flush=True)
  write(dest,dict(before_pilot_plants=True,books=chosen,used_ids=[b['book'] for b in chosen],rejected=rejected,source_law='First4eligible English prose sources in the first80reserved IDs; title, prose-format, language, size and hash preflight. No recovery-output selection.'))
  if len(chosen)==4:break
 assert len(chosen)==4,'Frozen80source candidates exhausted'
 res['used_ids']=sorted(set(res['used_ids'])|{b['book'] for b in chosen});write(R/'RESERVATIONS1117.json',res)
 return chosen
def locate(rel):
 for lane in [3,1,2,*range(4,16)]:
  root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}');p=root/rel
  if p.exists():return p
 raise FileNotFoundError(rel)
def language():
 old=read(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json');source=locate(old['table']['path']);assert sha(source)==TABLE_SHA
 shutil.copyfile(source,G/'selector27.bin')
 sr=read(ROOT/'results/free_select_1076_20261105/SCORER1076.json');pins=[]
 for bid in [11,84]:
  src=locate(f'generated/fs1076/books/TRAIN{bid}.txt');shutil.copyfile(src,G/f'books/TRAIN{bid}.txt');pins.append(dict(source=str(src),copy=pin(G/f'books/TRAIN{bid}.txt')))
 src=locate(sr['table']['path']);assert sha(src)==sr['table']['sha256'];shutil.copyfile(src,G/'lm27.npy')
 write(R/'LANGUAGE1117.json',dict(selector_metadata=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),selector_table=pin(G/'selector27.bin'),A27_v3_rule_sha256=V3_SHA,A27_v3_metadata=pin(ROOT/'results/free_select_1076_20261105/SCORER1076.json'),A27_v3_table=pin(G/'lm27.npy'),training=pins,report_only=True,no_long_job_path_read=True))
_READ=None
def model():
 global _READ
 if _READ is None:
  texts=[(G/f'books/TRAIN{b}.txt').read_text() for b in [11,84]]
  counts=collections.Counter(w for text in texts for w in text.split());pairs=collections.Counter((a,b) for text in texts for a,b in zip(text.split(),text.split()[1:]))
  _READ=dict(counts=counts,pairs=pairs,total=sum(counts.values()),V=len(counts),lp=np.load(G/'lm27.npy'),base=dict(ngram_floor=-2007.5453470565105,word_ceiling=2076.646370214399),rule=dict(alpha=1,llr_floor=-2.5039815487179156,repeat_ceiling=.07380952380952381,ascending_ceiling=.6561797752808989))
 return _READ
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
def strict_null(parent,seed):
 hits=independent_detect(parent)
 fixed=[set(range(max(fork(min(i,j),max(i,j)) for j in range(9) if i!=j)+1)) for i in range(9)]
 for b in [0,1]:fixed[b].update(range(49))
 for h in hits:
  for b,t in [(h['i'],h['s']),(h['j'],h['u'])]:fixed[b].update(range(max(0,t-1),min(len(parent[b]),t+h['n']+1)))
 locked=[dict(body=b,clocks=[t,t+1],glyph=a) for b,row in enumerate(parent) for t,(a,c) in enumerate(zip(row,row[1:])) if a==c and {t,t+1}<=fixed[b]]
 if locked:raise ValueError(json.dumps(dict(status='NULL_LAW_INFEASIBLE',seed=seed,locked_double_witnesses=locked,proof='The unchanged1084law locks both cells literally but also requires no adjacent equal glyphs. Both requirements cannot hold. No source/key/seed redraw.')))
 ns=dict(globals());defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},ns)
 return ns['make_null'](None,parent,seed,truth=None)
