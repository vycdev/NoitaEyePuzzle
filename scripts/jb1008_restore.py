"""Restore only the frozen public book bytes; never draw replacement sources."""
import sys;sys.dont_write_bytecode=True
from jb1008_common import *
import urllib.request,unicodedata

def main():
 for b in read(R/'SOURCES1008.json')['books']:
  p=G/'books'/f"pg{b['book']}.txt"
  if not p.exists():p.write_bytes(urllib.request.urlopen(b['url'],timeout=30).read())
  assert sha(p)==b['raw_sha256']
  raw=p.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw)
  body=unicodedata.normalize('NFC',raw[start.end():end.start()].lower());text=''.join(c for c in body if c in ABC[b['A']]);assert hashlib.sha256(text.encode()).hexdigest()==b['normalized_sha256']
  dst=G/'books'/f"A{b['A']}_{b['book']}.txt"
  if dst.exists():assert dst.read_text()==text
  else:dst.write_text(text)
if __name__=='__main__':main()
