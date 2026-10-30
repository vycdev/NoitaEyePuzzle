"""Lossless receipt projection; full per-cell details stay hash-pinned in bulk."""
from core738 import *
def project(x):
    x=copy.deepcopy(x)
    for row in x['rows']:
        for r in row.get('rivals',[]):r.pop('cells',None)
        for r in row.get('mechanism_rivals',[]):
            r.pop('cells',None)
            for n in r.get('opening_nodes',[]):n.pop('prefix',None)
    return x
def main():
    p=ROOT/'TOY_ROWS.json';full=ROOT/'generated/full_TOY_ROWS.json'
    if not full.exists():full.write_bytes(p.read_bytes())
    before=json.loads(full.read_text());after=project(before)
    p.write_text(canonical(after)+'\n');assert read('TOY_ROWS.json')==project(json.loads(full.read_text()))
    for old,new in zip(before['rows'],after['rows']):
        assert len(old['rivals'])==len(new['rivals'])
        assert old.get('all_legal')==new.get('all_legal') and old.get('all_positive')==new.get('all_positive')
        assert [r['differing_characters'] for r in old['rivals']]==[r['differing_characters'] for r in new['rivals']]
    save('COMPACT_TRANSPORT.json',dict(status='PASS',full_path=str(full.relative_to(ROOT)),full_sha256=digest(full),
        full_bytes=full.stat().st_size,compact_sha256=digest(p),compact_bytes=p.stat().st_size,
        projection='Drop duplicated per-cell arrays and opening-node plaintext prefixes from aggregate toy index only. All counts, scores, clocks, naming, verdict inputs and per-packet full row/witness files remain unchanged.',
        packet_rows=len(after['rows']),scientific_values_unchanged=True))
    print('COMPACT',full.stat().st_size,'->',p.stat().st_size,flush=True)
if __name__=='__main__':main()
