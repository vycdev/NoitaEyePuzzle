from pe1115_common import *
import numpy as np,shutil
_MODEL=None

def locate_exact(rel):
 for lane in [2,3,1,*range(4,16)]:
  root=ROOT.with_name('NoitaEyePuzzle'if lane==1 else f'NoitaEyePuzzle-lane{lane}');p=root/rel
  if p.is_file():return p
 raise FileNotFoundError(rel)

def prepare():
 global _MODEL
 old=read(ROOT/'results/marathon84_1073_20261105/SCORER1073.json')
 for r in old['training']:
  dst=G/f"books/TRAIN{r['book']}.txt"
  if not dst.exists():
   try:
    src=locate_exact(r['pin']['path']);assert sha(src)==r['pin']['sha256'];shutil.copyfile(src,dst)
   except FileNotFoundError:
    # Public calibration source regeneration, not a new research book draw.
    b=r['book'];raw=urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt',timeout=30).read().decode('utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw);text=''.join(c for c in unicodedata.normalize('NFKD',raw[lo.end():hi.start()].lower())if not unicodedata.combining(c));dst.write_text(' '.join(re.sub('[^a-z]+',' ',text).split()));assert sha(dst)==r['pin']['sha256']
 defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals());defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals());model();assert sha(G/'lm27.npy')==old['table']['sha256']
 table=G/'selector27.bin';regenerated=False
 try:
  src=locate_exact('generated/fs1076/selector27.bin');assert sha(src)==TABLE_SHA;shutil.copyfile(src,table)
 except FileNotFoundError:
  seqs=[]
  for b in read(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json')['books']:
   bid=b['book'];dst=G/f'books/SELECTOR{bid}.txt'
   try:
    src=locate_exact(b['normalized']['path']);assert sha(src)==b['normalized']['sha256'];shutil.copyfile(src,dst)
   except FileNotFoundError:
    raw=urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=30).read().decode('utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw);text=''.join(c for c in unicodedata.normalize('NFKD',raw[lo.end():hi.start()].lower())if not unicodedata.combining(c));dst.write_text(' '.join(re.sub('[^a-z]+',' ',text).split()));assert sha(dst)==b['normalized']['sha256']
   seqs.append(np.fromiter((ABC.index(c)for c in dst.read_text()[:250000]),np.int32))
  logs=[];prob=None
  for n in range(1,6):
   cnt=np.zeros(27**n,np.int64)
   for seq in seqs:
    ix=np.zeros(len(seq)-n+1,np.int32)
    for j in range(n):ix=27*ix+seq[j:j+len(ix)]
    cnt+=np.bincount(ix,minlength=27**n)
   shaped=cnt.reshape((27,)*n)
   prob=(shaped+.1)/(shaped.sum()+.1*27)if n==1 else(shaped+10*np.expand_dims(prob,0))/(shaped.sum(axis=-1,keepdims=True)+10)
   logs.append(np.log(prob).ravel().astype(np.float64))
  with table.open('wb')as f:
   for v in logs:v.tofile(f)
  assert sha(table)==TABLE_SHA;regenerated=True
 text=(G/'books/TRAIN11.txt').read_text();pt=[[ABC.index(c)for c in text[1000+sum(L[:b]):1000+sum(L[:b+1])]]for b in range(9)];a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 and abs(a[k]-old['control'][k])<1e-7 for k in a)
 write(R/'SCORERS1115.json',dict(status='PASS',readability_rule_sha256=V3_SHA,readability_table=pin(G/'lm27.npy'),selector=pin(table),selector_regenerated=regenerated,calibration_control=a,independent_control=b,report_only_readability=True))

def select(witnesses):
 if not witnesses:return None
 table=np.memmap(G/'selector27.bin',np.float64,mode='r');off={n:sum(27**k for k in range(1,n))for n in range(1,6)}
 def score(w):
  s=0.
  for body in w['text']:
   context=0
   for t,a in enumerate(body):
    n=min(5,t+1);context=(27*context+a)%(27**n);s+=float(table[off[n]+context])
  return s
 scored=[(score(w),w)for w in witnesses];return min(scored,key=lambda sw:(-sw[0],sum(sw[1]['text'],[]),sw[1]['naming']))
if __name__=='__main__':
 clock('scorers_before');prepare();clock('scorers_ready')
