"""One-time diagnosis of the discarded legal counts, if original is retained."""
from natural import *
import hashlib

prior=BULK/'truncated.json'
new=json.loads((OUT/'plants.json').read_text())
old=json.loads(prior.read_text()) if prior.exists() else None
truncated={}
for lang,book in audit_books().items():
    rows=new[lang]['rows']
    starts=all_starts(book,rows)
    truncated[lang]=[]
    if old:
        assert old[lang]['actual']==new[lang]['actual']
    for j,row in enumerate(rows):
        i=row['i']
        possible=starts[row['mode'],i]
        short=[sum(8*x<len(book[i])-n+1 for x in v) for n,v in zip(SIZES,possible)]
        truncated[lang].append(short)
        if old:
            assert dict(row,legal=short)==old[lang]['rows'][j]
digest=hashlib.sha256(json.dumps(truncated,sort_keys=True).encode()).hexdigest()
print(digest)
if old:
    (OUT/'correction.json').write_text(json.dumps(dict(
        original_bytes=prior.stat().st_size,original_sha256=hashlib.sha256(prior.read_bytes()).hexdigest(),
        rejected_seconds=old['seconds'],truncated_counts_sha256=digest,unchanged_draws=200))+'\n')
else:
    assert digest==json.loads((OUT/'correction.json').read_text())['truncated_counts_sha256']
