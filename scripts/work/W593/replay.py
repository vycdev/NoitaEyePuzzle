"""Recheck archived certificates and verify saturation at x with quotient ranks."""
import json
import time
from run import read, arms, OUT, menu, F, rng, draw, plant
from checks import certificate, rank_replay


def main():
    start = time.perf_counter()
    data,M = read()
    proofs = json.loads((OUT/'certificates.json').read_text())
    out = {}
    for name,rows,free in arms(data):
        z = proofs[name]
        for q in z['factors']:
            q['residues'] = list(map(tuple,q['residues']))
        certificate(rows,free,z)
        out[name] = m = rank_replay(rows,free)
        assert m['dimension']==m['rank']
        print(name,len(z['gcd'])-1,[i for i,v in enumerate(z['gcd']) if v],m,flush=True)
    for i in range(24):
        R = rng('positive',i)
        d = draw(data,M,R)
        plant(d,M,R)
        assert menu(d)==[F.check(v,k)['count'] for _,v,k in arms(d)]
    out.update(positive_replays=24,seconds=time.perf_counter()-start)
    (OUT/'replay.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
