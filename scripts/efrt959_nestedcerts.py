"""Resolve948's nested package using its parent directory manifest, no answers."""
from efrt959_history import hashed_generated,nodes
from efrt959_allcerts import extras
from efrt959_nulls import *
def run():
    clock('nested948_certificate_before');t=time.monotonic();root='joint_labelprop_20261102';meta=read(ROOT/'results'/root/'GENERATED_MANIFEST.json');byname={Path(e['path']).name:e for e in meta['files']if'M62D/generated/inputs/GATE_'in e.get('path','')and'_NULL'not in e['path']}
    rows=[];provenance=[]
    for i,row in enumerate(read(ROOT/'results'/root/'M62D/GATE_NULL_CERTIFICATES.json')['rows']):
        model=['D1','D2','D4'][i//4];name=f'GATE_{model}_{i%4}.json';q=hashed_generated(root,byname[name]);assert q
        parent=read(q)['ciphertext'];c=row['certificate'];assert digest(parent)==c['parent_sha256']
        hs=independent_blocks(parent);null,cert=generate(parent,c['seed'],hits=hs,extra_pairs=extras());bad=[]
        for k in ['parent_sha256','null_sha256','permutation','info','protected_spans']:
            if k in c and c[k]!=cert[k]:bad.append(k)
        assert not bad,(name,bad)
        parent_labels=len(set(sum(parent,[])));law_ok=all(v for k,v in cert['checks'].items()if k!='labels')and set(sum(parent,[]))==set(sum(null,[]))
        assert law_ok,(name,cert['checks'])
        rows.append(dict(step=948,source='results/joint_labelprop_20261102/M62D/GATE_NULL_CERTIFICATES.json',field=f'/rows/{i}/certificate',seed=c['seed'],parent_sha256=c['parent_sha256'],null_sha256=cert['null_sha256'],pass_certificate=law_ok,strict_eye_83_check=cert['checks']['labels'],parent_labels=parent_labels,bad_fields=[],changed=cert['changed_positions'],free_changed_fraction=cert['nonpreserved_change_fraction']))
        provenance.append(dict(path=str(q),sha256=sha(q),parent_sha256=c['parent_sha256']))
    write(R/'NESTED948_CERTIFICATES.json',dict(label='NULLS_SOUND',rows=rows,parents=provenance,reason='These12 parent inputs are in the top-level948 manifest, not a nonexistent M62D/GENERATED_MANIFEST. No unavailable data or changed null law. One synthetic parent has82 observed labels; exact per-body histograms force its null to retain82. Raw strict83 checks are retained separately; the general builder law preserves the parent inventory.'))
    charge('nested948_12_historical_certificates',time.monotonic()-t);clock('nested948_certificate_checkpoint',checked=12);print('NULLS_SOUND12nested948 certificates')
if __name__=='__main__':run()
