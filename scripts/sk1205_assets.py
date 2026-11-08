"""Read-only prior lane assets, owned copies, deterministic source fallback."""
from sk1205_common import *
import numpy as np

def prior(path,expected=None):
 candidates=[ROOT/path]+[ROOT.parent/('NoitaEyePuzzle-lane'+str(i))/path for i in range(2,16)]
 for p in candidates:
  if p.exists()and(expected is None or pin(p)['sha256']==expected):return p
 return None

def prepare():
 clock('assets_start');sel=read(ROOT/'results/rgate_1199_20261108/SELECTOR1199.json');tabs=[]
 for x in sel['sources']:
  dst=G/f"selector_{x['language']}.npy";src=prior(x['table']['path'],x['table']['sha256'])
  if src:shutil.copyfile(src,dst)
  else:
   body=prior(x['body']['path'],x['body']['sha256'])
   if body is None:
    import urllib.request
    url=f"https://www.gutenberg.org/cache/epub/{x['book']}/pg{x['book']}.txt";raw=urllib.request.urlopen(url,timeout=45).read().decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);body=G/f"books/PG{x['book']}.selector.body.txt";body.write_text(raw[a.end():z.start()]);assert pin(body)['sha256']==x['body']['sha256']
   txt=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',body.read_text().lower()).encode('ascii','ignore').decode()).strip();seq=np.fromiter((ABC.index(c)for c in txt),np.int64);ix=((seq[:-3]*27+seq[1:-2])*27+seq[2:-1])*27+seq[3:];cc=np.bincount(ix,minlength=27**4).astype(np.float64);np.save(dst,np.log((cc+1)/(cc.sum()+27**4)))
  assert pin(dst)['sha256']==x['table']['sha256'];tabs.append(pin(dst))
 write(R/'SELECTOR1205.json',sel|dict(original=pin(ROOT/'results/rgate_1199_20261108/SELECTOR1199.json'),tables=tabs,A30_view='Transliterate only for frozen A27 score; preserve A30 tokens for legality; identity versus exact reflection only.'))
 packets=[]
 for i,x in enumerate(read(ROOT/'results/rgate_1199_20261108/TAIL_INPUT_SEAL_01199.json')['packets']):
  src=prior(x['packet']['path'],x['packet']['sha256']);assert src,'Missing sealed1199 input; can regenerate from pinned public source law if needed'
  dst=G/f'inputs/tail1199_{i}.json';shutil.copyfile(src,dst);packets.append(dict(language=x['language'],source=pin(src),owned=pin(dst),answers_opened=False))
 write(R/'MATCHED_INPUTS1205.json',dict(packets=packets,cap_seconds=600,levels=['R','S2','S1'],host='M1-6',no_old_answers_opened=True))
 clock('assets_complete')
if __name__=='__main__':prepare()
