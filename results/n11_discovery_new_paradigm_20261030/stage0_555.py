"""Allowlisted regeneration and canonical JSON comparison of step517."""
import json, os, subprocess, time
from pathlib import Path
import common555 as c
c.install(); c.history()
OLD = c.ROOT.parent/'ciphertext_only_n11_lazy_path_discovery_20261030'
ARCHIVE = Path('/Users/vycdev/code/NoitaEyePuzzle/results/ciphertext_only_n11_lazy_path_discovery_20261030')

def canonical(out):
    # Witness key choice, search path and timing are deliberately not catalogue
    # identity. All canonical plaintexts and their exact source probabilities are.
    rows=sorted((dict(plaintext=list(r['plaintext']),source=r['source']) for r in out['classes']),key=lambda r:r['plaintext'])
    value=dict(complete=out['complete'],classes=rows)
    return json.dumps(json.loads(json.dumps(value)),sort_keys=True,separators=(',',':'))

def main():
    before=c.clock('stage0_before')
    try: os.nice(5); priority='nice +5'
    except PermissionError: priority='os.nice(5) denied by sandbox; one worker retained'
    import sys,ortools
    c.save('ENVIRONMENT.json',dict(priority=priority,python=sys.version,ortools=ortools.__version__,workers=1))
    reg=json.loads((OLD/'REGRESSION.json').read_text())
    pins=[]
    for path,want in {**json.loads((OLD/'FREEZE.json').read_text())['pins']}.items():
        p=Path(path)
        if not p.is_absolute():p=OLD/path
        got=c.digest(p);pins.append(dict(path=str(p),expected=want,actual=got,match=got==want))
    # Historical source pins are read at their exact archived locations only.
    for row in json.loads((OLD/'SOURCE_MANIFEST.json').read_text())['rows']:
        p=Path(row['path']);got=c.digest(p) if p.exists() else None
        pins.append(dict(path=str(p),expected=row['expected'],actual=got,match=got==row['expected']))
    assert all(r['match'] for r in pins),[r for r in pins if not r['match']]
    c.save('SOURCE_MANIFEST.json',dict(rows=pins,status='PASS'))
    from experiment349 import plant
    packets=[]
    for tag in (425200002,425200006):
        plant(11,tag);p=c.ROOT/f'generated/solver/packet{tag}.input.json'
        expected=next(r['sha256'] for r in reg['packets'] if r['tag']==tag)
        got=c.digest(p);assert got==expected
        packets.append(dict(tag=tag,expected=expected,actual=got,match=True))
    from controls463 import HARNESS,native_input,evaluate
    src=(c.FROZEN/'search349.cpp').read_text().split('int main(')[0]
    harness=HARNESS.replace('READ_SOURCE','').replace(' EXTRA_STATS','')
    source=c.ROOT/'generated/tiny_v4.cpp';source.write_text(src+harness)
    subprocess.run(['clang++','-std=c++17','-O3','-DCONTROL_EXACT',str(source),'-o',str(source.with_suffix(''))],check=True)
    from campaign349 import null_packet
    from encoder517 import propose
    oldrows=json.loads((OLD/'TINY_CONTROLS.json').read_text())['rows'];rows=[]
    for i,rr in enumerate(reg['tiny_control_hashes']):
        tag=rr['tag'];c.clock(f'stage0_tiny{tag}_before')
        p=c.history().parameters(6 if i<10 else 7,1)
        p.update(lengths=[11]*9,a=3,m=1,motif_min=2,motif_max=2,motif_offsets=[2,3])
        packet,answer=c.history().old.plant(p,tag)
        packet=dict(tag=tag,params=p,ciphertext=packet['ciphertext'])
        if i in (8,9):packet=null_packet(packet,tag)
        c.save(f'generated/solver/packet{tag}.input.json',packet)
        assert c.digest(c.ROOT/f'generated/solver/packet{tag}.input.json')==rr['packet_sha256']
        native=native_input(packet,c.ROOT/f'generated/tiny{tag}.native')
        ref,stats=evaluate(packet,native,'v4');assert stats['sha256']==rr['reference_sha256']
        oldpath=ARCHIVE/f'generated/solver/tiny{tag}.output.json'
        assert c.digest(oldpath)==oldrows[i]['output_sha256']
        old=json.loads(oldpath.read_text())
        c.save(f'generated/reference{tag}.json',dict(catalogue=json.loads(canonical(old)),reference=stats,
            positive={','.join(map(str,t)):str(w) for t,w in ref['positive'].items()}))
        started=time.monotonic();found=propose(packet,f'baseline_tiny{tag}',110,517100000+i)
        seconds=time.monotonic()-started
        got=canonical(found);want=canonical(old)
        assert got==want,('canonical catalogue mismatch',tag)
        assert {tuple(x['plaintext']) for x in found['classes']}==set(ref['positive'])
        rows.append(dict(tag=tag,wall_seconds=seconds,native_seconds=found['stats']['solver_seconds'],classes=len(found['classes']),
            complete=found['complete'],canonical_roundtrip_equal=True,packet_sha256=rr['packet_sha256'],
            archived517_output_sha256=c.digest(oldpath),reference_sha256=stats['sha256']))
        c.save('BASELINE_PROGRESS.json',dict(rows=rows,checkpoint=c.clock(f'stage0_tiny{tag}_checkpoint')))
        print(json.dumps(rows[-1]),flush=True)
    after=c.clock('stage0_checkpoint')
    assert after['awake_seconds']-before['awake_seconds']<=1800
    c.save('REGRESSION.json',dict(status='PASS',pins=len(pins),packets=packets,rows=rows,
        stage_seconds=after['awake_seconds']-before['awake_seconds'],checkpoint=after,
        comparison='Round-trip both canonical discovery catalogues and compare sorted JSON dumps; full archived outputs separately hash-pinned.'))

if __name__=='__main__':main()
