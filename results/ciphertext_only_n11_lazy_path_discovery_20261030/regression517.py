"""Verify476 commitments, regenerate12 tiny references and8 development inputs."""
import json, os, subprocess, sys
import common517 as c
c.install(); c.history()

def main():
    try: os.nice(5)
    except PermissionError: c.save('ENVIRONMENT.json',dict(priority='Sandbox denies os.nice(5); one computational worker retained',python=sys.executable))
    before=c.clock('stage0_before')
    pins=[]
    # Every historical pin audited by476, plus476's own freeze and receipts.
    audit=json.loads((c.PRIOR/'AUDIT.json').read_text())
    freeze=json.loads((c.PRIOR/'FREEZE.json').read_text())
    manifest=json.loads((c.PRIOR/'SOURCE_MANIFEST.json').read_text())
    expected={r['path']:r['expected'] for r in manifest['rows']}
    prior463=c.REPO/'results/ciphertext_only_n11_v5_pruning_20261030'
    for rel,want in json.loads((prior463/'FREEZE.json').read_text())['pins'].items():
        expected[str(prior463/rel)]=want
    for rel,want in freeze['pins'].items():expected[str(c.PRIOR/rel)]=want
    expected[str(c.PRIOR/'SOURCE_MANIFEST.json')]=freeze['source_pins_sha256']
    expected[str(prior463/'FREEZE.json')]=freeze['prior_v5_freeze_sha256']
    for path,want in expected.items():
        p=__import__('pathlib').Path(path)
        got=c.digest(p) if p.exists() else None
        pins.append(dict(path=path,expected=want,actual=got,match=got==want))
    assert all(r['match'] for r in pins),[r for r in pins if not r['match']]
    c.save('SOURCE_MANIFEST.json',dict(status='PASS',rows=pins))
    from experiment349 import plant
    old=json.loads((c.PRIOR/'REGRESSION.json').read_text())
    packets=[]
    for r in old['packets']:
        tag=r['tag'];plant(11,tag)
        got=c.digest(c.ROOT/f'generated/solver/packet{tag}.input.json')
        packets.append(dict(tag=tag,sha256=got,expected=r['sha256'],match=got==r['sha256']))
    assert all(r['match'] for r in packets)
    sys.path.append(str(prior463))
    from controls463 import HARNESS,native_input,evaluate
    src=(c.FROZEN/'search349.cpp').read_text().split('int main(')[0]
    harness=HARNESS.replace('READ_SOURCE','').replace(' EXTRA_STATS','')
    source=c.ROOT/'generated/tiny_v4.cpp';source.write_text(src+harness)
    subprocess.run(['clang++','-std=c++17','-O3','-DCONTROL_EXACT',str(source),'-o',str(source.with_suffix(''))],check=True)
    from campaign349 import null_packet
    old=json.loads((c.PRIOR/'TINY_CONTROLS.json').read_text())
    tiny=[]
    for i,r in enumerate(old['rows']):
        tag=463000000+i;p=c.history().parameters(6 if i<10 else 7,1)
        p.update(lengths=[11]*9,a=3,m=1,motif_min=2,motif_max=2,motif_offsets=[2,3])
        packet,answer=c.history().old.plant(p,tag)
        packet=dict(tag=tag,params=p,ciphertext=packet['ciphertext'])
        if i in (8,9):packet=null_packet(packet,tag)
        c.save(f'generated/solver/packet{tag}.input.json',packet)
        native=native_input(packet,c.ROOT/f'generated/tiny{tag}.native')
        ref,stats=evaluate(packet,native,'v4')
        out=c.PRIOR/f'generated/solver/tiny{tag}.output.json'
        got=c.digest(out)
        assert got==r['output_sha256'] and stats['sha256']==r['reference']['sha256']
        c.save(f'generated/reference{tag}.json',dict(positive={','.join(map(str,t)):str(w) for t,w in ref['positive'].items()},
            masses={','.join(map(str,t)):str(w) for t,w in ref['masses'].items()},posterior={','.join(map(str,t)):str(w) for t,w in ref['posterior'].items()},
            centre=ref['centre'],selected_balls=ref['selected_balls'],stats=stats))
        tiny.append(dict(tag=tag,packet_sha256=c.digest(c.ROOT/f'generated/solver/packet{tag}.input.json'),
            prior_output_sha256=got,reference_sha256=stats['sha256'],hash_match=True,positive_classes=len(ref['positive'])))
    end=c.clock('stage0_checkpoint')
    assert end['awake_seconds']-before['awake_seconds']<=1200
    c.save('REGRESSION.json',dict(status='PASS',pin_count=len(pins),tiny_control_hashes=tiny,packets=packets,
        stage_seconds=end['awake_seconds']-before['awake_seconds'],checkpoint=end))
    print('PASS',len(pins),'pins;12 tiny output/reference hashes;8 development hashes',flush=True)
if __name__=='__main__':main()
