"""Restore exactly the frozen public sources, never draw new source identities."""
import sys;sys.dont_write_bytecode=True
from tc1006_common import *
import urllib.request,unicodedata
def main():
 for b in read(R/'SOURCES1006.json')['books']:
  bid,A=b['book'],b['A'];p=G/'books'/f'pg{bid}.txt';p.parent.mkdir(parents=True,exist_ok=True)
  if not p.exists():p.write_bytes(urllib.request.urlopen(b['url'],timeout=30).read())
  assert sha(p)==b['raw_sha256'];raw=p.read_text(encoding='utf-8-sig');s=re.search(r'\*\*\* START OF .*?\*\*\*',raw);e=re.search(r'\*\*\* END OF .*?\*\*\*',raw);body=unicodedata.normalize('NFC',raw[s.end():e.start()].lower());text=''.join(c for c in body if c in ABC[A]);assert hashlib.sha256(text.encode()).hexdigest()==b['normalized_sha256'];(G/'books'/f'A{A}_{bid}.txt').write_text(text)
 print('Restored16exact frozen public-book packets')
if __name__=='__main__':main()
