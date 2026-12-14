"""Resolve local cases not settled by fast witnesses or one interval."""
from common import *
from assign import Limit
import complete
from separate import increasing


def main():
    before=time.process_time()
    complete.choose=increasing
    d={r['cell']:r for r in json.loads((OUT/'separate.json').read_text())['cells']}
    wires,_=inputs()
    rows=[]
    for st in settings():
        if label(st) not in d:continue
        row=d[label(st)]
        lim=Limit(before+1500,5000000-row['nodes'])
        for j,i,cert in row['failures']:
            if cert:continue
            t=[24,20][j]
            gs=wires[j][st.start:st.start+t]
            p=packet(st,gs,True)
            s=source(st.lang)[0][i:i+t]
            last=lim.nodes
            z,book=complete.decide(p,s,lim)
            if book:forward(st,book,s,gs)
            rows.append(dict(cell=label(st),panel=j,offset=i,code=z,nodes=lim.nodes-last))
            print(rows[-1],time.process_time()-before,flush=True)
    save('remainder.json',dict(cpu=time.process_time()-before,cells=rows))


if __name__=='__main__':main()
