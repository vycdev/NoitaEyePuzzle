"""Restore only the exact public1170books and numerical LM; no campaign or Git."""
from em1170_common import *
import urllib.request,unicodedata
def main():
 for b in read(R/'SOURCES1170.json')['books']:
  rp=ROOT/b['raw']['path'];np=ROOT/b['normalized']['path']
  raw=rp.read_bytes() if rp.exists() else urllib.request.urlopen(b['url'],timeout=30).read();assert hashlib.sha256(raw).hexdigest()==b['raw']['sha256'],('Public source bytes changed',b['book'])
  if not rp.exists():rp.write_bytes(raw)
  txt=raw.decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',txt,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',txt,re.I);norm=unicodedata.normalize('NFKD',txt[a.end():z.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',norm).strip();assert hashlib.sha256(norm.encode()).hexdigest()==b['normalized']['sha256']
  if np.exists():assert np.read_text()==norm
  else:np.write_text(norm)
 from em1170_lm import main as train
 sys.argv=['em1170_lm.py','--table-only'];train();print('Exact public sources and LM restored',flush=True)
if __name__=='__main__':main()
