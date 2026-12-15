"""One glyph alteration allowed anywhere in each independently reset run."""
import subprocess
import time
from prepare import GEN,save

if __name__=='__main__':
    start = time.monotonic()
    proc = subprocess.Popen(['./error'],cwd=GEN,stdout=subprocess.PIPE,text=True)
    records = []
    for line in proc.stdout:
        print(line.strip(),flush=True)
        if line.startswith('test'):
            tests = line.strip()
            continue
        pid,a,b,*nums = line.split()
        n,ls,ps,*hits = map(int,nums)
        assert len(hits)==9 and n==1336*4*9
        records.append(dict(packet=int(pid),cumulative=[float(a),float(b)],calls=[ls,ps],n=n,hits=hits))
    assert proc.wait()==0 and len(records)==17
    save('error',dict(test=tests,elapsed=time.monotonic()-start,records=records))
