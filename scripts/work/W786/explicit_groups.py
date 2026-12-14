"""Third proof, enumerating all sets of four before disjoint cover."""
import json
import time
import subprocess
import cover
import model as m
from screen import packets


class Audit:
    def __init__(self):
        self.p = subprocess.Popen([str(m.ROOT/'generated/work_W786/explicit_groups')],
                                  text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE,bufsize=1)
        self.limit=10

    def test(self,ys,j,sig,n=82,supplied=None):
        # Direct panel-major scan. Reverse pair order uniformly.
        rows = [(row[t-j-1],row[t-j],row[t],cover.ORD.index(sig[t]))
                for row in ys for t in range(j+1,len(row))]
        print(self.limit,n,len(rows),*(supplied or [-1]*n),
              *(x for r in rows for x in r),file=self.p.stdin)
        out=self.p.stdout.readline().strip().split()
        assert len(out)==6
        self.spent=float(out[-1])
        return [list(map(int,out[:5]))]

    def close(self):
        self.p.stdin.close()
        assert self.p.wait()==0


def main():
    before=time.process_time()
    cover.VARIANT='audit'
    worker=Audit()
    try:
        stats=dict(controls=cover.controls(worker),cases={})
        print(stats,worker.spent,flush=True)
        batch={name:(wires,decks) for name,wires,decks in packets(*m.inputs())}
        cases=json.loads((m.OUT/'four.json').read_text())['cases']
        for key,both in cases.items():
            name,stop,reader,mix,j,direction=key.split('/')
            stop,mix,j=map(int,(stop,mix,j))
            wires,decks=batch[name]
            rule=next(rule for rule in m.w.RULES if rule[1]==reader)
            ys=m.read(decks[m.STOPS[stop][0]],wires,rule)
            sig=m.layout(stop,mix,0,direction)[1]
            worker.limit=100 if name=='eyes' else 10
            result,=worker.test(ys,j,sig)
            if result[0]>=0:
                for other in both:
                    if other[0]>=0:
                        assert result[:2]==other[:2]
            stats['cases'][key]=result
            stats.update(native=worker.spent,driver_cpu=time.process_time()-before)
            print(key,result,worker.spent,flush=True)
            (m.OUT/'audit.json').write_text(json.dumps(stats,indent=1)+'\n')
    finally:
        worker.close()


if __name__=='__main__':
    main()
