"""Hash-only source audit over the exact Stage0 administrative inventory."""
from m96_1141_common import *
def run():
    clock('stage4_source_hash_audit_before');inv=read(G/'reservation_inventory.json');heads={r['lane']:r['head'] for r in inv['heads']};grouped=collections.defaultdict(list)
    for r in inv['rows']:grouped[r['lane']].append(r['path'])
    hashes=set();seen=set()
    def walk(x):
        if isinstance(x,dict):
            for v in x.values():walk(v)
        elif isinstance(x,list):
            for v in x:walk(v)
        elif isinstance(x,str) and re.fullmatch('[0-9a-f]{64}',x):hashes.add(x)
    for lane,ps in grouped.items():
        root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}');raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(heads[lane]+':'+p+'\n' for p in ps).encode());at=0
        for p in ps:
            end=raw.index(b'\n',at);hdr=raw[at:end];at=end+1
            if hdr.endswith(b' missing'):continue
            size=int(hdr.split()[-1]);data=raw[at:at+size];at+=size+1;sha=hashlib.sha256(data).hexdigest()
            if sha not in seen:
                seen.add(sha)
                try:walk(json.loads(data))
                except ValueError:pass
    checks=[]
    for b in read(R/'SOURCES1141.json')['books']:
        assert all(b[k]['sha256'] not in hashes for k in ['raw','normalized'])
        checks.append(dict(book=b['book'],raw_and_normalized_disjoint_from_accessible_metadata_hashes=True))
    write(R/'FRESH_HASH_AUDIT1141.json',dict(status='PASS',prior_declared_hashes=len(hashes),checks=checks,scope='Exact Stage0committedmetadata snapshots only, including explicitused_ids. Missing/protected namespaces remain unassured. No prior book/answer/packet contents read.'))
    clock('stage4_source_hash_audit_complete',books=len(checks))
if __name__=='__main__':run()
