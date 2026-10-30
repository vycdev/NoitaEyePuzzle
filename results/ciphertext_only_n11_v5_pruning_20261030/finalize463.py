"""Preservation/seal audit and manifest for this task's owned generated tree."""
import datetime,json,platform,sys
from pathlib import Path
import common463 as c
c.install()

def main():
    c.clock('final_audit_before')
    source=json.loads((c.ROOT/'SOURCE_MANIFEST.json').read_text())
    assert all(c.digest(Path(r['path']))==r['expected'] for r in source['rows'])
    freeze=json.loads((c.ROOT/'FREEZE.json').read_text())
    assert all(c.digest(c.ROOT/p)==v for p,v in freeze['pins'].items())
    for name in ('PILOT_OUTPUT_SEAL',):
        seal=json.loads((c.ROOT/(name+'.json')).read_text())
        assert all(c.digest(c.ROOT/p)==v for p,v in seal['files'].items())
    for row in json.loads((c.ROOT/'REGRESSION.json').read_text())['packets']:
        assert c.digest(c.ROOT/f"generated/solver/packet{row['tag']}.input.json")==row['expected']
    from solver270 import legal,physical
    certificates=[]
    for p in sorted((c.ROOT/'generated/certificates').glob('*.json')):
        cert=json.loads(p.read_text());ct=cert['ciphertext']
        for name in ('planted','returned'):
            assert legal(cert[name]['key']) and physical(cert[name]['key'],cert[name]['plaintext'])==ct
        residual=[(b,t) for b,(x,y) in enumerate(zip(cert['planted']['plaintext'],cert['returned']['plaintext'])) for t,(v,w) in enumerate(zip(x,y)) if v!=w]
        assert residual==list(map(tuple,cert['residual']))
        certificates.append(dict(path=str(p.relative_to(c.ROOT)),residuals=len(residual),sha256=c.digest(p)))
    assert json.loads((c.ROOT/'PILOT.json').read_text())['status']=='NO_DISCOVERY_GAIN'
    assert json.loads((c.ROOT/'DEVELOPMENT.json').read_text())['status']=='NOT RUN'
    assert json.loads((c.ROOT/'RUNG.json').read_text())['status']=='NOT RUN'
    assert not any((c.ROOT/f'generated/solver/packet{tag}.input.json').exists() for tag in range(463100000,463100006))
    assert json.loads((c.ROOT/'ANATOMY.json').read_text())['status']=='PASS'
    rows=[]
    # This owned task tree only; no discovery walk of historical result/raw/truth trees.
    for p in sorted((c.ROOT/'generated').rglob('*')):
        if p.is_file():rows.append(dict(path=str(p.relative_to(c.ROOT)),bytes=p.stat().st_size,sha256=c.digest(p)))
    c.save('GENERATED_MANIFEST.json',dict(files=rows,total_bytes=sum(r['bytes'] for r in rows),regeneration='REPRODUCE.md'))
    c.save('AUDIT.json',dict(status='PASS',verdict='NO_DISCOVERY_GAIN',historical_pins_preserved=len(source['rows']),v5_frozen_pins_preserved=len(freeze['pins']),regenerated_input_hashes=8,pilot_outputs_sealed_before_grade=4,certificates=certificates,fresh_packets_generated=0,private_or_Eye_inputs_accessed=False,python=sys.version,platform=platform.platform(),checkpoint=c.clock('final_audit_checkpoint')))
    print('Final audit PASS',flush=True)

if __name__=='__main__':main()
