"""Verify read-only copied books and provision the predeclared new H source."""
from finnish_v4_929_common import *
import urllib.request
def run():
    checkpoint('stage1_sources_before',design_sha256=sha(R/'DESIGN_V4.md'))
    assert sha(R/'DESIGN_V4.md')==read(R/'DESIGN_V4_FREEZE.json')['sha256']
    assert HBOOKS[-1] not in read(R/'PINS.json')['excluded_finnish_books']
    rows=[]
    for bid in TBOOKS+POOL+HBOOKS:
        p=O/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
        if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=45).read())
        raw=p.read_text(encoding='utf-8-sig');assert re.search(r'^Language: Finnish',raw,re.M),(bid,'language')
        start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert start and end
        txt=' '.join(''.join(c if c in 'abcdefghijklmnopqrstuvwxyzäöå ' else ' ' for c in raw[start.end():end.start()].lower()).split())
        q=O/f'text{bid}.txt'
        if q.exists():assert q.read_text()==txt
        else:
            q.write_text(txt)
            import numpy as np
            np.save(O/f'seq{bid}.npy',np.fromiter(map('abcdefghijklmnopqrstuvwxyzäöå '.index,txt),np.int32))
        rows.append(dict(book=bid,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1].strip(),role='T' if bid in TBOOKS else 'C' if bid in POOL else 'H',url=url,raw_sha256=sha(p),normalized_sha256=sha(q),characters=len(txt)))
    write(R/'BOOKS_V4.json',dict(T_unchanged=TBOOKS,pool=POOL,H=HBOOKS,rows=rows,new_H_named_before_download=True,new_H_prior_book_check='absent from925 exclusion list and exact ledger/title search'))
    checkpoint('stage1_sources_complete',books=len(rows),new_H=HBOOKS[-1])
if __name__=='__main__':run()
