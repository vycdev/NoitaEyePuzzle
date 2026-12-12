import json,time,subprocess,sys
from subseq import controls,CORE,load,OUT,S

def solve(cases):
    lines=[' '.join(map(str,[i,t,len(v),*v])) for i,t,v in cases]
    q=subprocess.run(['generated/work_W556/bands'],input='\n'.join(lines)+'\n',text=True,capture_output=True,check=True)
    rows=[list(map(int,l.split())) for l in q.stdout.splitlines()]
    assert len(rows)==len(cases)
    return rows

def main(full_width=False):
    tic=time.monotonic()
    c,a=controls()
    for i in range(2):
        assert [x[0] for x in solve([(i*2 if full_width else i,*row) for row in c])]==a
    data=load()
    first=json.loads((OUT/'subseq.json').read_text())
    rows=[]
    for size,vals in first['rows'].items():
        s=CORE if size=='102' else S.replace(' ','')
        for n,(_,r) in vals.items():
            for i in range(2):
                if r[3*i]!=-1: continue
                q=solve([(i*2 if full_width else i,s,data[n][1:])])[0]
                rows.append([n,size,i,q])
                print(rows[-1],time.monotonic()-tic,flush=True)
    (OUT/('bands15.json' if full_width else 'bands.json')).write_text(json.dumps(dict(rows=rows,seconds=time.monotonic()-tic))+'\n')
if __name__=='__main__':main('--width15' in sys.argv)
