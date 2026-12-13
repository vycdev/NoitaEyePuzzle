from test import *

def summary():
    rows=[list(map(int,x.split())) for x in (B/'switch.out').read_text().splitlines()]
    assert len(rows)==900
    ref=json.loads((O/'relax.json').read_text())
    out=[]
    for l in range(2):
        for p in range(9):
            group=[x for x in rows if x[0]==l and x[2]==p]
            record=dict(lang=['EN','FI'][l],panel=base.names[p])
            for i,k in enumerate(['all','class','capacity','conditional_ten']):
                v=sum(sum(x[3+2*i::2]) for x in group)
                witness=next(([x[1],x[4+2*i]] for x in group if x[3+2*i]),None)
                record[k]=[v,witness]
            assert record['all'][0]==ref[9*l+p]['starts']
            print(record)
            out.append(record)
    (O/'switch.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':summary()
