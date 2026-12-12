import json
import time
from bitreach import solve
from aliases import OUT, controls, inputs, data


if __name__=='__main__':
    if json.loads((OUT/'bitreach.json').read_text())['E3'][0]==-1:
        start=time.monotonic()
        t=''.join(inputs()['right'])
        tests,ans=controls(t)
        assert [x[0] for x in solve(tests,'cross')]==ans
        row,=solve([(t,data()[4][1:])],'cross')
        print(row)
        (OUT/'cross.json').write_text(json.dumps(dict(E3=row,seconds=time.monotonic()-start))+'\n')
