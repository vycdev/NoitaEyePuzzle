"""Pinned A27v3 feature report; never imports a protected job or its rule file."""
from cd1089_common import *
import numpy as np
_MODEL=None
defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals())
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())

def prepare():
 old=read(ROOT/'results/marathon84_1073_20261105/SCORER1073.json')
 for row in old['training']:
  pin_=row['pin'];paths=[ROOT/pin_['path'],ROOT.with_name('NoitaEyePuzzle')/pin_['path']];p=next((p for p in paths if p.exists()),None)
  dest=G/f'books/TRAIN{row["book"]}.txt'
  if p is None:
   # Exact1073 public normalizer, without opening its old protected fallback.
   url=f'https://www.gutenberg.org/cache/epub/{row["book"]}/pg{row["book"]}.txt'
   raw=urllib.request.urlopen(url,timeout=35).read().decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);b=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and b
   dest.write_text(' '.join(re.sub('[^a-z]+',' ',raw[a.end():b.start()].lower()).split()))
  else:
   assert sha(p)==pin_['sha256'];dest.write_bytes(p.read_bytes())
  assert sha(dest)==pin_['sha256']
 model();assert sha(G/'lm27.npy')==old['table']['sha256']
 text=(G/'books/TRAIN11.txt').read_text();offset=[sum(L[:i])for i in range(9)];pt=[[ABC.index(c)for c in text[1000+o:1000+o+n]]for o,n in zip(offset,L)];a=features(pt);b=independent_features(pt)
 assert all(abs(a[k]-b[k])<1e-7 and abs(a[k]-old['control'][k])<1e-7 for k in a)
 write(R/'SCORER1089.json',dict(rule_sha256=V3_SHA,table=pin(G/'lm27.npy'),training=old['training'],implementation=pin(Path(__file__)),report_only=True))

def review(path):
 prepare();out=read(path);rows=[]
 calls=out['calls']if 'calls'in out else [json.loads(s)for s in (ROOT/out['stream']['path']).read_text().splitlines()]
 for q in calls:
  c=q['call'];o=read(ROOT/c['output']['path'])
  for i,w in enumerate(o['witnesses']):
   a=features(w['text']);b=independent_features(w['text']);assert all(abs(a[k]-b[k])<1e-7 for k in a)
   text=[''.join(ABC[v]for v in row)for row in w['text']];rows.append(dict(entry=q.get('entry'),kind=q['kind'],call=c['label'],witness=i,text=text,features=a,output_sha256=c['output']['sha256'],semantic_review='PENDING'))
   print('FULL LEGAL TEXT',c['label'],canon(text),canon(a),flush=True)
 rp=Path(path).with_name(Path(path).stem+'_READOUT.json');write(rp,dict(classes=rows,report_only=True));return rows

if __name__=='__main__':review(Path(sys.argv[1]))
