import sys;sys.dont_write_bytecode=True
"""Consume a permitted source-only export and rebuild public comparison hashes."""
from lg1013_common import *
import urllib.request,unicodedata

def main():
 clock('reservation_resolution_begin')
 rel=Path('results/marathon74_gates_1014_20261104/generated/RESERVATION_METADATA1014.json');p=next(root/rel for root in [LANE2,LANE1,ROOT]if(root/rel).exists())
 summary=read(ROOT/'results/marathon74_gates_1014_20261104/FRESHNESS1014.json');assert sha(p)==summary['metadata_manifest_sha256'];rows=read(p)
 exported=[];ids=set(summary['reserved_or_used_book_ids']);ids.update(b['book']for b in summary['fresh_books'])
 for row in rows:
  if row['path'].startswith(('results/tolerant_gate98_1011_','results/marathon74_1012_')):
   exported.append(row);ids.update(row['book_ids'])
 needed=sorted(set(v for row in exported for v in row['book_ids']));assert len(needed)==17,needed
 write(R/'RESERVATION_RELEASE1013.json',dict(export_path=str(p),export_sha256=sha(p),source_summary_sha256=sha(ROOT/'results/marathon74_gates_1014_20261104/FRESHNESS1014.json'),released_source_rows=exported,all_reserved_or_used_ids=sorted(ids),reconstruction_ids=needed,policy='Read only this permitted1014 source-only export. Do not open, hash or run any1011/1012source/result path referenced by its metadata. Rebuild public book comparisons from Gutenberg.'))
 hashes=set();rebuilt=[]
 for bid in needed:
  url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';path=G/f'books/reservation_pg{bid}.txt'
  if not path.exists():path.write_bytes(urllib.request.urlopen(url,timeout=30).read())
  raw=path.read_text(encoding='utf-8-sig');begin=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert begin and end
  hs={sha(path)};body=raw[begin.end():end.start()]
  for form in [body.lower(),unicodedata.normalize('NFC',body.lower())]:
   for A in [27,30]:
    literal=''.join(c for c in form if c in ALPH[A]);replaced=''.join(c if c in ALPH[A]else' 'for c in form)
    for text in [literal,literal.replace(' ',''),' '.join(literal.split()),' '.join(replaced.split())]:hs.add(hashlib.sha256(text.encode()).hexdigest())
  hashes|=hs;rebuilt.append(dict(book=bid,url=url,raw_sha256=sha(path),comparison_hashes=sorted(hs)));print('reconstructed reservation',bid,flush=True)
 pilot=read(R/'SOURCES1013.json')['chosen'];collisions=[b['book']for b in pilot if b['book']in ids or any(b[k]in hashes for k in ['raw_sha256','normalized_sha256','collapsed_sha256'])]
 assert not collisions,collisions
 write(R/'RESERVATION_RESOLUTION1013.json',dict(status='RESOLVED_BY_PERMITTED_ID_EXPORT_AND_PUBLIC_RECONSTRUCTION',release_sha256=sha(R/'RESERVATION_RELEASE1013.json'),rebuilt=rebuilt,comparison_hashes=sorted(hashes),pilot_collisions=collisions,qualification='Reconstructed canonical source hashes are not claimed byte-identical to unpublished historical normalization records. Complete released source IDs are excluded; A27/A30 literal, NFC, collapsed and no-space public-body variants additionally guard duplicated source content.',forbidden_path_contents_read=False))
 clock('reservation_resolution_complete',books=len(rebuilt),pilot_collisions=collisions)
if __name__=='__main__':main()
