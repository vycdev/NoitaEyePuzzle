import json
import sys
import subprocess
import time
from aliases import OUT, controls, inputs, data, NAMES


def solve(exe,jobs):
    buf=''.join(' '.join(map(str,[rev,s,len(v),*v]))+'\n' for rev,s,v in jobs)
    q=subprocess.run(['generated/work_W569/'+exe],input=buf,text=True,capture_output=True,check=True)
    parsed=[[int(a),int(b),int(c),float(d)] for a,b,c,d in map(str.split,q.stdout.splitlines())]
    assert len(parsed)==len(jobs)
    return parsed


if __name__=='__main__':
    start=time.monotonic()
    t=''.join(inputs()['right'])
    tests,ans=controls(t)
    for exe in ['interval','bands']:
        for rev in range(2):
            assert [x[0] for x in solve(exe,[(rev,s,v) for s,v in tests])]==ans
    out={}
    # Allow replay immediately after the right-only panel results print,
    # even if a tagged auxiliary run is still writing its combined receipt.
    if '--e3' in sys.argv:
        base=None
    else:
        base=json.loads((OUT/'aliases.json').read_text())['right']
    for name,w in zip(NAMES,data()):
        if base is None:
            if name!='E3':
                continue
            a=b=-1
        else:
            a,b=base[name][1][::3]
        if name!='E3' and min(a,b)!=-1:
            continue
        out[name]={}
        for exe in (['interval','bands'] if a==b==-1 else ['interval']):
            out[name][exe]=[]
            for rev in range(2):
                row,=solve(exe,[(rev,t,w[1:])])
                print(name,exe,rev,row,flush=True)
                out[name][exe].append(row)
                out['seconds']=time.monotonic()-start
                (OUT/'interval.json').write_text(json.dumps(out,indent=2)+'\n')
