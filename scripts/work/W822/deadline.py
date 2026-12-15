"""First-introduction deadlines with one independent direction per slot."""
import subprocess
import time
from prepare import GEN,save

if __name__=='__main__':
    start = time.monotonic()
    proc = subprocess.Popen(['./deadline'],cwd=GEN,stdout=subprocess.PIPE,text=True)
    records = []
    for line in proc.stdout:
        print(line.strip(),flush=True)
        if line.startswith('test'):
            tests = line.strip()
            continue
        pid,a,b,leaves,*values = line.split()
        assert len(values)==40
        row = dict(packet=int(pid),cumulative=[float(a),float(b)],leaves=int(leaves))
        for i in [0,1]:
            *bounds,en,fi = map(int,values[20*i:20*i+20])
            assert sorted(bounds)==bounds
            row['c'+str(1+2*i)] = dict(deadlines=bounds,EN=en,FI=fi)
        records.append(row)
    assert proc.wait()==0 and len(records)==17
    save('deadline',dict(test=tests,elapsed=time.monotonic()-start,records=records))
