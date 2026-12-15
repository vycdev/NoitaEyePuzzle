"""Complete timed monotone decisions using bounds implied by earlier and later clocks."""
from monotone import *

class Extended(Search):
    def __init__(self):
        self.ps=[subprocess.Popen([GEN/file],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) for file in ('cuts','ordered')]
        self.cpu=[0.,0.]
        self.control_rows=[]
    def trial(self,events,book,half,k=83,sec=2,truth=None,indices=(0,1)):
        rows=super().trial(events,book,half,k,sec,truth,indices)
        if k==83 and truth is None:self.control_rows.append([half,rows])
        return rows

def extend():
    start=time.monotonic()
    E=Extended()
    stats=controls(E)
    plants=E.control_rows[:]
    print('controls',stats,E.cpu,flush=True)
    pack,names=traces()
    prev=json.loads((OUT/'monotone.json').read_text())
    assert names==prev['packets'] and len(prev['rows'])==len(menu())*len(pack)
    pending=[]
    for label,j,general,*rest in prev['rows']:
        assert not rest or all(x[0]=='no' for x in rest[0])
        if any(v[0]=='cap' for v in general):pending.append([label,j,general])
    pending.sort(key=lambda r:(r[1]>=2,r[0],r[1]))
    rows=[]
    def write():
        save('extended.json',dict(controls=stats,control_rows=plants,packets=names,rows=rows,fields='book packet general_combining_both_passes',
                                pending=len(pending),cpu=E.cpu,elapsed=time.monotonic()-start))
    for label,j,q in pending:
        if max(E.cpu)>475:break
        ix=[i for i in (0,1) if q[i][0]=='cap']
        z=E.trial(pack[j],books()[label],0,indices=ix)
        for i,v in zip(ix,z):q[i]=v
        assert len({v[0] for v in q if v[0]!='cap'})<2
        rows.append([label,j,q])
        if j<2 or len(rows)%25==0:
            print(len(rows),len(pending),label,j,q,E.cpu,flush=True)
            write()
    E.close()
    write()

if __name__=='__main__':extend()
