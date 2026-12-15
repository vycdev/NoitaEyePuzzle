"""Revisit only open order decisions with longer slices, without changing the model."""
from extend import *

class Remaining(Extended):
    def __init__(self,ms):
        super().__init__()
        self.ms=ms
        self.i=0
    def trial(self,events,book,half,k=83,sec=20,truth=None,indices=(0,1)):
        if k!=83 or truth is not None:
            return Search.trial(self,events,book,half,k,sec,truth,indices)
        marker,prior=self.ms[self.i];self.i+=1
        assert marker==half
        ix=[i for i in indices if prior[i][0]=='cap']
        if ix:
            extra=Search.trial(self,events,book,half,k,sec,truth,ix)
            for i,v in zip(ix,extra):prior[i]=v
            self.control_rows.append([self.i-1,prior])
        return prior

def main():
    before=time.monotonic()
    extended=json.loads((OUT/'extended.json').read_text())
    E=Remaining(extended['control_rows'])
    stats=controls(E)
    print('positive',stats,E.cpu,E.control_rows,flush=True)
    pack,names=traces()
    assert extended['packets']==names and len(extended['rows'])==extended['pending']
    data=[]
    for label,j,q in extended['rows']:
        ix=[i for i in range(2) if q[i][0]=='cap']
        if not ix:continue
        if max(E.cpu)>135:break
        extra=Search.trial(E,pack[j],books()[label],0,sec=15,indices=ix)
        for i,v in zip(ix,extra):q[i]=v
        assert len({v[0] for v in q if v[0]!='cap'})<2
        data.append([label,j,q])
        print(label,j,q,E.cpu,flush=True)
    E.close()
    save('completed.json',dict(controls=stats,control_rows=E.control_rows,rows=data,cpu=E.cpu,elapsed=time.monotonic()-before))
if __name__=='__main__':main()
