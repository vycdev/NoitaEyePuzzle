"""Source-only hash supplement; no planted answers or puzzle search."""
from an1063_common import *
def main(role):
    x=read(G/'freshness_CORRECTED1063_inventory.json');hashes=set(x['hashes']);sources=read(R/f'SOURCES_{role.upper()}1063.json');rows=[]
    for b in sources['books']:
        norm=Path(b['normalized']['path']).read_text();triple={sha(b['raw']['path']),sha(b['normalized']['path']),hashlib.sha256(norm.replace(' ','').encode()).hexdigest()}
        assert not triple&hashes,('source hash collision',role,b['book'])
        assert triple=={b['raw_sha256'],b['normalized_sha256'],b['collapsed_sha256']}
        rows.append(dict(book=b['book'],hashes=sorted(triple),pass_disjoint=True))
    write(R/f'SOURCE_HASH_{role.upper()}1063.json',dict(status='PASS',role=role,books=rows,corrected_inventory=pin(G/'freshness_CORRECTED1063_inventory.json'),source_only=True))
if __name__=='__main__':main(sys.argv[1])
