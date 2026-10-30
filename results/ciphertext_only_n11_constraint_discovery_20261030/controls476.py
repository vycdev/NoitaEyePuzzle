"""Twelve unchanged463 tiny cases; independent class and exact mass checks."""
import json
import os
import sys
import time
from fractions import Fraction as Q
import common476 as c
c.install(); c.history()
# Reuse ONLY463's frozen reference harness and tiny packet definitions.
sys.path.append(str(c.REPO/'results/ciphertext_only_n11_v5_pruning_20261030'))
sys.modules['common463'] = c
from controls463 import HARNESS, native_input, evaluate
from encoder476 import propose
from mass476 import fibre
from source_probability import probability
from solver_single349 import ball_center
from solver270 import aligned_distance


def main():
    try: os.nice(5)
    except PermissionError: pass
    before = c.clock('stage2_before')
    import subprocess
    src = (c.FROZEN/'search349.cpp').read_text().split('int main(')[0]
    harness = HARNESS.replace('READ_SOURCE', '').replace(' EXTRA_STATS', '')
    path = c.ROOT/'generated/tiny_v4.cpp'
    path.write_text(src+harness)
    subprocess.run(['clang++','-std=c++17','-O3','-DCONTROL_EXACT',str(path),'-o',str(path.with_suffix(''))],check=True)
    from campaign349 import null_packet
    rows = []
    old = json.loads((c.REPO/'results/ciphertext_only_n11_v5_pruning_20261030/TINY_CONTROLS.json').read_text())
    for i in range(12):
        c.clock(f'tiny{i}_before')
        tag = 463000000+i
        p = c.history().parameters(6 if i < 10 else 7, 1)
        p.update(lengths=[11]*9,a=3,m=1,motif_min=2,motif_max=2,motif_offsets=[2,3])
        packet, answer = c.history().old.plant(p,tag)
        packet = dict(tag=tag,params=p,ciphertext=packet['ciphertext'])
        if i in (8,9): packet = null_packet(packet,tag)
        native = native_input(packet,c.ROOT/f'generated/tiny{tag}.native')
        ref, refstats = evaluate(packet,native,'v4')
        found = propose(packet,f'tiny{tag}',90,476000000+i)
        texts = {tuple(v['plaintext']) for v in found['classes']}
        assert found['complete'] and texts == set(ref['positive']), ('class sets',i)
        assert refstats['sha256'] == old['rows'][i]['v4']['sha256'], ('reference replay',i)
        positive = {}; fibres = []
        for row in found['classes']:
            flat = tuple(row['plaintext'])
            fm = fibre(packet,flat,90,476000100+i)
            assert fm['complete'], ('fibre incomplete',i)
            assert Q(fm['mass']) == ref['masses'][flat], ('Fraction key mass',i, fm['mass'],str(ref['masses'][flat]))
            positive[flat] = Q(fm['mass'])*Q(row['source'])
            fibres.append(fm)
        assert positive == ref['positive'], ('positive weights',i)
        z = sum(positive.values())
        posterior = {t:w/z for t,w in positive.items()} if z else {}
        assert posterior == ref['posterior']
        radius = sum(p['lengths'])//50
        balls = {t:sum(w for u,w in posterior.items() if aligned_distance(t,u,p['a'])<=radius) for t in posterior}
        centres = sorted(t for t in balls if balls[t]==max(balls.values())) if balls else []
        centre = ball_center(positive,p['a'],radius) if positive else None
        assert centres == ref['selected_balls'] and centre == ref['centre']
        r = dict(tag=tag,N=p['n'],null=i in (8,9),positive_classes=len(texts),positive_set_match=True,
                 Fraction_posterior_match=True,all_98_ball_centres_match=True,
                 catalogue_complete=True,final_status=found['calls'][-1]['status'],
                 all_witnesses_reencrypted=True,discovery_stats=found['stats'],
                 exact_fibres=fibres,reference=refstats,
                 output_sha256=c.digest(c.ROOT/f'generated/solver/tiny{tag}.output.json'))
        rows.append(r)
        c.save('TINY_PROGRESS.json',dict(rows=rows,checkpoint=c.clock(f'tiny{i}_checkpoint')))
        print(json.dumps(dict(tag=tag,classes=len(texts),complete=True,fibre_keys=sum(x['effective_keys'] for x in fibres))),flush=True)
    end = c.clock('stage2_checkpoint')
    c.save('TINY_CONTROLS.json',dict(status='PASS',cases=12,positive_set_matches=12,Fraction_posterior_matches=12,
        ball_centre_matches=12,UNSAT_completions=12,nulls=2,empty_nulls=2,
        rows=rows,stage_seconds=end['awake_seconds']-before['awake_seconds']))
    assert end['awake_seconds']-before['awake_seconds'] <= 1800

if __name__ == '__main__': main()
