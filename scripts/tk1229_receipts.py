"""Verify emitted lower-bound proofs and inventory owned ignored puzzle data."""
from tk1229_common import *
def certificates():
    clock('emitted_certificate_replay',True);rows=[]
    actual=read(R/'SKEL_ACTUAL1229.json')
    for row in actual['rows']:
        r=read(ROOT/row['full']['path']);pool={tuple(x) for x in read(R/'SKEL_FREEZE1229.json')['pools'][row['pool']]};cores=[set(map(tuple,c)) for c in r['cores']]
        assert len(cores)==len(r['certificates'])
        for core,cert in zip(cores,r['certificates']):
            walk=cert['walk'];assert walk and tuple(walk[0]['source'])==tuple(cert['distinct_glyphs'][0]) and tuple(walk[-1]['target'])==tuple(cert['distinct_glyphs'][1])
            assert cert['distinct_glyphs'][0][:2]==cert['distinct_glyphs'][1][:2] and cert['distinct_glyphs'][0][2]!=cert['distinct_glyphs'][1][2]
            for a,b in zip(walk,walk[1:]):assert a['target']==b['source']
            assert set.union(*(set(map(tuple,x['support'])) for x in walk))==core
        # Independently exhaust every cost0/1 release mask against all saved
        # contradiction clauses. No optimizer and no Eye packet is read here.
        assert cores and all(c for c in cores)
        assert all(any(c not in core for core in cores) for c in pool)
        rr=dict(pool=row['pool'],saved_contradictions=len(cores),empty_and_singleton_masks_refuted=1+len(pool),lower=2,upper=r['upper'],release_set=r['V'],proof_walks_replayed=True,raw_Eye_or_parent_read=False)
        rows.append(rr)
    # Independent direct finite group arithmetic for all new dihedral rules.
    n=5;D=[[(s*x+q)%n for x in range(n)] for s in (1,-1) for q in range(n)]
    def compose(a,b):return [a[x] for x in b]
    def inv(a):return [a.index(x) for x in range(n)]
    rot=[]
    for a in D:rot.append(compose(a,a))
    for a in D:
        for b in D:rot.append(compose(compose(compose(a,b),inv(a)),inv(b)))
    for a in rot:
        assert len({(a[x]-x)%n for x in range(n)})==1
        for b in rot:assert compose(a,b)==compose(b,a)
    dump('CERTIFICATE_REPLAY1229',dict(utc=utc(),status='PASS',skeleton=rows,dihedral_n5_elements=len(D),derived_rotation_instances=len(rot),derived_rotation_pair_checks=len(rot)**2,Eye_parent_bytes_read=0,scope='Replays saved equality-walk proof structure and exhausts the cost0/1 cut system; upper assignment was independently scalar-replayed within the frozen actual call. Finite dihedral arithmetic checks the stated algebraic identities, not Eye minimum power.'))
def manifest():
    clock('manifest',True)
    sealed=read(R/'SKEL_ACTUAL1229.json')['Eye_input']
    files=[sealed if str(p.relative_to(ROOT))==sealed['path'] else pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not p.name.endswith('.tmp')];chunks=[]
    for i in range(0,len(files),500):
        p=R/f'MANIFEST1229_{i//500:03d}.json';write(p,dict(files=files[i:i+500]));chunks.append(pin(p))
    import importlib.metadata
    dump('GENERATED_MANIFEST1229',dict(utc=utc(),files=len(files),bytes=sum(x['bytes'] for x in files),chunks=chunks,dependencies={x:importlib.metadata.version(x) for x in ['ortools','python-sat']},Python=sys.version,regeneration='Public source URLs and body/raw SHA256 in SOURCES1229 and SOURCE_POOL1229. Restore these to a new generated/tk1229 destination. Frozen code and seeds reproduce synthetic TC plants through tk1229_model.plant; D83 uses tk1229_dihedral.plant with the preserved pinned opening/mask provenance. Do not blindly rerun wall-clock safety wrappers with historical deadlines. Frozen actual inputs and outputs are bulk-hashed; no new Eye fit is authorized by this manifest.',bulk_ignored=True,no_plaintext_bulk_committed=True))
if __name__=='__main__':globals()[sys.argv[1]]()
