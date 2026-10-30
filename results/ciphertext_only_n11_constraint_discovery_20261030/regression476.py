"""Step463: exact historical pins and exposed development packet replay only."""
import json
import common476 as c
c.install()

def main():
    start=c.clock('stage0_before')
    frozen=json.loads((c.FROZEN/'V4_FREEZE.json').read_text())
    rows=[]
    for path,expected in frozen['pins'].items():
        p=c.FROZEN/path
        if not p.exists() and path=='generated/search349':
            p=c.REPO.parent/'NoitaEyePuzzle-lane5/results/ciphertext_only_n9_v4_20261030'/path
        actual=c.digest(p)
        rows.append(dict(path=str(p),expected=expected,actual=actual,match=actual==expected))
    prior=c.REPO/'results/ciphertext_only_n11_v4_20261030'
    freeze=json.loads((prior/'FREEZE.json').read_text())
    for path,expected in freeze['adapter_pins'].items():
        actual=c.digest(prior/path)
        rows.append(dict(path=str(prior/path),expected=expected,actual=actual,match=actual==expected))
    c.save('SOURCE_MANIFEST.json',dict(rows=rows,status='PASS' if all(r['match'] for r in rows) else 'FAILED_CONTROL'))
    assert all(r['match'] for r in rows)
    from experiment349 import plant
    old=json.loads((prior/'DEVELOPMENT_INPUT_SEAL.json').read_text())['files']
    packets=[]
    for tag in range(425200000,425200008):
        plant(11,tag)
        path=f'generated/solver/packet{tag}.input.json'
        actual=c.digest(c.ROOT/path)
        packets.append(dict(tag=tag,sha256=actual,expected=old[path],match=actual==old[path]))
    assert all(r['match'] for r in packets)
    end=c.clock('stage0_checkpoint')
    c.save('REGRESSION.json',dict(status='PASS',historical_pins=19,adapter_pins=4,packets=packets,stage_seconds=end['awake_seconds']-start['awake_seconds']))
    assert end['awake_seconds']-start['awake_seconds']<=1800
    print('Regression PASS: 23 pins, 8 packet hashes',flush=True)

if __name__=='__main__':main()
