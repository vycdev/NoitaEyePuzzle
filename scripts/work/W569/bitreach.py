import json
import subprocess
import time
from aliases import OUT, controls, inputs, data, NAMES


def solve(jobs,exe='bitreach'):
    buf=''.join(' '.join(map(str,[s,len(v),*v]))+'\n' for s,v in jobs)
    q=subprocess.run(['generated/work_W569/'+exe],input=buf,text=True,capture_output=True,check=True)
    parsed=[[int(a),int(b),int(c),float(d)] for a,b,c,d in map(str.split,q.stdout.splitlines())]
    assert len(parsed)==len(jobs)
    return parsed


if __name__=='__main__':
    start=time.monotonic()
    t=''.join(inputs()['right'])
    tests,ans=controls(t)
    assert [x[0] for x in solve(tests)]==ans
    out={}
    for name,w in zip(NAMES,data()):
        row,=solve([(t,w[1:])])
        print(name,row,flush=True)
        out[name]=row
        out['seconds']=time.monotonic()-start
        (OUT/'bitreach.json').write_text(json.dumps(out,indent=2)+'\n')
