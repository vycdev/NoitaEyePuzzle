"""Deterministic input/output and relabelling checks for the final prose cohort."""
from ef1247_closure import *

def run():
    checkpoint('replay_before')
    rows=json.loads((G/'pilot_rows.json').read_text());main=json.loads((G/'C0_rows.json').read_text());checked=0
    for rr in [rows,main]:
        for sel in geometry():
            for noise in (0,2):
                for r in [z for z in rr if z['selection']==sel and z['noise']==noise][:3]:
                    again=controls_one(sel,r['kind'],r['seed'],noise)
                    assert json.dumps(again,sort_keys=True)==json.dumps(r,sort_keys=True);checked+=1
    ct=eye();rng=random.Random(1247999000);phi=list(range(83));rng.shuffle(phi)
    renamed=[[phi[x] for x in row] for row in ct];checks=0
    for sel,windows in geometry().items():
        for policy in POLICIES:
            a=measure(ct,windows,policy);b=measure(renamed,windows,policy)
            for k,x in a['metrics'].items():
                y=b['metrics'][k]
                assert x==y or (isinstance(x,float) and abs(x-y)<1e-9),(sel,policy,k,x,y)
            ma,_=extract(ct,windows,policy);mb,_=extract(renamed,windows,policy)
            assert closure(ma)['row_collisions']==closure(mb)['row_collisions']
            checks+=1
    # Independently recover the legacy square number from arrow lookup.
    maps,_=extract(ct,geometry()['S3'],'raw');bad=defined=0
    for a,b in itertools.combinations(maps,2):
        f=dict(a['arrows']);g=dict(b['arrows'])
        for x in range(83):
            gx=g.get(x);fx=f.get(x)
            if gx in f and fx in g:defined+=1;bad+=f[gx]!=g[fx]
    assert (bad,defined)==(128,182)
    dump('REPLAY',dict(source='Final natural-prose cohort, openly reused PG1400',control_rows_replayed=checked,exact_row_equality=True,
       glyph_conjugation_policy_checks=checks,all_metrics_and_chart_collision_counts_invariant=True,
       independent_raw_square_recount=dict(failed=bad,defined=defined),source_equality_ranks='Every regenerated source asserts exactly378 S3 or404 discovery ties and the full S3 equivalence partition.',
       no_decoder_or_key_fit=True))
    checkpoint('replay_complete',control_rows=checked,conjugation_checks=checks)
if __name__=='__main__':run()
