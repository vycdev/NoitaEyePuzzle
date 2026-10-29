import json,re,hashlib
from pathlib import Path
META=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/fingerprint_catalogue_20261029/PROTOCOL.json')
root=Path('/Users/vycdev/code/NoitaEyePuzzle')
def load():
 books={}
 for b in json.loads(META.read_text())['source']['books']:
  raw=(root/b['path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==b['sha256']
  s=raw.decode('utf8');m=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',s,re.I)
  if m:s=s[m.end():]
  m=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s,re.I)
  if m:s=s[:m.start()]
  s=re.sub('[^A-Z]+' if b['language']=='en' else '[^A-ZÄÖÅ]+',' ',s.upper()).strip()
  books[b['book']]=(s,'ABCDEFGHIJKLMNOPQRSTUVWXYZ ' if b['language']=='en' else 'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ ')
 return books
