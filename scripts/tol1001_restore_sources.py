"""Restore only the frozen twelve public books, without selecting new sources."""
from tol1001_common import *
import urllib.request,unicodedata

def main():
 for b in read(R/'SOURCES1001.json')['books']:
  p=G/'books'/f'pg{b["book"]}.txt'
  if not p.exists():p.write_bytes(urllib.request.urlopen(b['url'],timeout=30).read())
  assert sha(p)==b['raw_sha256'];raw=p.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);body=unicodedata.normalize('NFC',raw[a.end():z.start()].lower());text=''.join(c for c in body if c in ABC[b['A']]);out=G/'books'/f'A{b["A"]}_{b["book"]}.txt';out.write_text(text);assert sha(out)==b['normalized_sha256']
if __name__=='__main__':main()
