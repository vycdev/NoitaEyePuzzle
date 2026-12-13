from test import *

def main():
    rows=[list(map(int,x.split())) for x in (B/'merge.out').read_text().splitlines()]
    verify=[list(map(int,x.split())) for x in (B/'mergecheck.out').read_text().splitlines()]
    assert len(rows)==len(verify)==900
    assert all(x[:3]+x[6:8]==y for x,y in zip(rows,verify))
    ref=json.loads((O/'rotation.json').read_text())
    out=[]
    for l in range(2):
        for p in range(9):
            group=[x for x in rows if x[0]==l and x[2]==p]
            counts=[sum(x[j] for x in group) for j in range(3,7)]
            assert sum(counts)==ref[9*l+p]['all']
            out.append(dict(lang=['EN','FI'][l],panel=base.names[p],counts=counts,max_pass=max(x[-1] for x in group)))
    (O/'merged.json').write_text(json.dumps(out,indent=2)+'\n')
    print([sum(x['counts'][j] for x in out) for j in range(4)])
if __name__=='__main__':main()
