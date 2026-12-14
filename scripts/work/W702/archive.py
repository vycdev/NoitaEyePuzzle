"""Export the covers used for E and the W672 profiles in G without reranking."""
import json
import sys
import time
from charge import compute
from width import certificate, forced, pairs
from screen import OUT, decks_checked, digest, eye, inverse


def packed(x):
    return json.dumps(x,separators=(',',':'))


def main(tag):
    t=time.perf_counter()
    d,d9=decks_checked()
    pos=inverse([d,d9])[int(tag=='D9')].astype(int)
    original=pairs(eye(d))
    ref=json.loads((OUT/f'width_{tag}.json').read_text())['settings']
    out={}
    for step in (1,27,30):
        rows=(pos*pow(step,-1,83)%83)[original]
        masks=forced(rows,83)
        for h in (4,6,8,10,12):
            c,_=certificate(masks,h)
            assert digest(packed(c).encode())==ref[str(step)][str(h)]['cert_sha256']
            out[f'{step},{h}']=c
        if step==1:
            detail={}
            _,table,_=compute(rows,83,10,detail)
            spec=json.loads((OUT/f'charge_{tag}.json').read_text())
            assert spec['tables']['1_10']['w']==table.tolist()
            (OUT/f'profile_proof_{tag}.json').write_text(packed(detail)+'\n')
    (OUT/f'width_proof_{tag}.json').write_text(packed(out)+'\n')
    print(tag,len(packed(out)),len(packed(detail)),time.perf_counter()-t)


if __name__=='__main__':
    main(sys.argv[1])
