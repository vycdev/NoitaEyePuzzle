from test import *

def main():
    rows=[list(map(int,x.split())) for x in (B/'rotate.out').read_text().splitlines()]
    check=[list(map(int,x.split())) for x in (B/'recheck.out').read_text().splitlines()]
    assert len(rows)==len(check)==900
    for a,b in zip(rows,check):
        assert a[:3]+[sum(a[5::2]),sum(a[7::2])]==b
    ref=json.loads((O/'relax.json').read_text())
    out=[]
    for l in range(2):
        for p in range(9):
            group=[x for x in rows if x[0]==l and x[2]==p]
            record=dict(lang=['EN','FI'][l],panel=base.names[p])
            for i,k in enumerate(['all','local','rotations','ten']):
                v=sum(sum(x[3+2*i::2]) for x in group)
                record[k]=v
            assert record['all']==ref[9*l+p]['starts']
            print(record)
            out.append(record)
    (O/'rotation.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
