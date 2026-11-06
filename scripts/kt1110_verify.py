"""Timestamp-independent verification of this sealed archive; no raw Eye read."""
from kt1110_synthetic import *
def main():
    manifest=read(R/'GENERATED_MANIFEST1110.json')
    for row in manifest['files']:
        p=ROOT/row['path'];assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256'],row['path']
    receipt=read(R/'SEED_REPLAY1110.json');characters=0
    for row in receipt['plants']:
        x=read(ROOT/row['path']);assert synthetic(x['model'],x['seed'])==x;assert encrypt(x['model'],x['plaintext'],x['naming'],x['h'])==x['ciphertext'];characters+=sum(map(len,x['plaintext']))
    init_null();nulls=0
    for family in read(R/'POWER1110.json')['subfamilies']:
        for arm in family['arms'].values():
            for row in arm['nulls']:
                parent=read(ROOT/arm['plants'][row['parent_index']]['input']['path'])['ciphertext'];child,cert=strict_null(parent,row['seed']);assert (ROOT/row['input']['path']).read_bytes()==(json.dumps(dict(ciphertext=child,certificate=cert),indent=2,sort_keys=True)+'\n').encode();nulls+=1
    seal=read(R/'EYE_INPUT_SEAL1110.json');parent=read(ROOT/seal['parent']['path'])['ciphertext']
    for row in seal['nulls']:
        child,cert=strict_null(parent,row['seed']);assert read(ROOT/row['input']['path'])==dict(ciphertext=child) and (ROOT/row['certificate']['path']).read_bytes()==(json.dumps(cert,indent=2,sort_keys=True)+'\n').encode();nulls+=1
    proofs=0
    if (R/'MINCORE_ATLAS1110.json').exists():
        for row in read(G/'sweep/mincores/atlas.json')['certified']:
            core=read(ROOT/row['artifact']['path'])
            for proof in core['deletions']:
                w=proof['witness'];ct=encrypt(core['model'],w['plaintext'],w['naming'],w['h']);assert all(ct[b][t]==g for b,t,g in proof['retained_facts']);b,t,g=proof['removed_fact'];assert ct[b][t]!=g;proofs+=1
    assert characters==receipt['plant_characters'] and nulls==len(receipt['strict_nulls']) and proofs==len(receipt['partial_core_witnesses'])
    print(json.dumps(dict(status='PASS',manifest_files=manifest['file_count'],plant_characters=characters,strict_nulls=nulls,physical_deletion_witnesses=proofs,raw_Eye_reads=0)),flush=True)
if __name__=='__main__':main()
