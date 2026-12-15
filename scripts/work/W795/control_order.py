"""Last positive-control recheck. Ascending turn order, no supplied turn on the recheck."""
from complete import *

if __name__=='__main__':
    before=time.monotonic()
    p=json.loads((OUT/'extended.json').read_text())['control_rows']
    for i,results in json.loads((OUT/'completed.json').read_text())['control_rows']:
        p[i][1]=results
    E=Remaining(p)
    E.ps[1].stdin.close()
    assert E.ps[1].wait()==0
    E.ps[1]=subprocess.Popen([GEN/'ascending'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    stats=controls(E)
    print(stats,E.control_rows,E.cpu,flush=True)
    E.close()
    save('control_order.json',dict(controls=stats,control_rows=E.control_rows,cpu=E.cpu,elapsed=time.monotonic()-before))
