"""Prefix bounds per panel, with no sharing even of the table."""
import subprocess
import time
from prepare import GEN, NAMES, save

if __name__=='__main__':
    start = time.monotonic()
    proc = subprocess.Popen(['./panels'],cwd=GEN,stdout=subprocess.PIPE,text=True)
    records = []
    for line in proc.stdout:
        print(line.strip(),flush=True)
        if line.startswith('test'):
            tests = line.strip()
            continue
        pid,a,b,*groups = line.split()
        cells = []
        assert len(groups)==32
        for j,group in enumerate(groups):
            n,live,bars,last = map(int,group.split(','))
            assert n==668*(3 if j%2 else 2046)
            cells.append(dict(name=NAMES[1+j//4],frame=1+2*(j//2%2),long=bool(j%2),
                              n=n,passed=live,bars=bars,last=last))
        records.append(dict(packet=int(pid),cumulative=[float(a),float(b)],cells=cells))
    assert proc.wait()==0 and len(records)==17
    save('panels',dict(test=tests,elapsed=time.monotonic()-start,records=records))
