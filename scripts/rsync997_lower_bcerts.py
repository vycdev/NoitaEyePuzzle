"""Keep full own-task null certificates ignored, with compact committed checks."""
from rsync997_common import *
def record_certs(kind,rows):
 full=G/'certificates'/f'lowerb_{kind}_full.json';write(full,dict(rows=rows));compact=[]
 for r in rows:
  z={k:v for k,v in r.items()if k not in['production','independent']}
  if'production'in r:z['production']={k:v for k,v in r['production'].items()if k in['label','seed','parent_sha256','null_sha256','additional_planted_copy_pairs','reason']}
  if'independent'in r:z['independent']={k:v for k,v in r['independent'].items()if k not in['blocks','permutation']}
  compact.append(z)
 write(R/f'{kind.upper()}_LOWER_B_NULL_CERTIFICATES997.json',dict(rows=compact,full_certificate_path=str(full.relative_to(ROOT)),full_certificate_sha256=sha(full),full_certificate_bytes=full.stat().st_size))
