"""Rerun the cut optimizer, streaming terminal proofs directly to check.cpp."""
from screen import *
def from_csv(key):
    groups={}
    for r in csv.DictReader(open('data/derived/trigrams.csv')):
        if int(r['index'])==0: continue
        if key in ('inner','payload') and int(r['index'])==1: continue
        group=(r['message'],r['row_pair'] if key in ('inner','rows') else '')
        groups.setdefault(group,[]).append(int(r['value']))
    values=sorted(set(sum(groups.values(),[])))
    assert len(values)==83
    return [tuple(map(values.index,e)) for p in groups.values() for e in zip(p,p[1:],p[2:])]

def main():
    key=sys.argv[1]; pen=int(sys.argv[2])
    rec=json.load(open(D/f'cut_{key}_{pen}.json'))
    assert rec['complete']
    start=time.monotonic(); E=from_csv(key)
    triples=''.join('%d %d %d\n'%e for e in E)
    # Write verifier input header before connecting the proof producer.
    verifier=subprocess.Popen([G/'check'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    verifier.stdin.write(f"83 {len(E)} {pen} {rec['upper']}\n"+triples)
    verifier.stdin.flush()
    proc=subprocess.Popen([G/'cuttrace','trace'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                          stderr=verifier.stdin,text=True)
    verifier.stdin.close()
    out,_=proc.communicate(f'83 {len(E)} 300 {pen}\n'+triples)
    assert proc.returncode==0
    line=out.splitlines()[-1].split()
    assert line[0:3]==['final','1',str(rec['upper'])]
    b=line[7]
    cost=sum(len(set(b[i] for i in e))==1 for e in E)
    assert cost+pen*((2*b.count('1')-83)**2-1)//8==rec['upper']
    leaves,splits=map(int,verifier.stdout.readline().split())
    assert verifier.wait()==0 and leaves+splits==rec['nodes']
    result=dict(leaves=leaves,splits=splits,cost=cost,minority=min(Counter(b).values()),cpu=float(line[6]),seconds=time.monotonic()-start)
    print(key,pen,result,flush=True)
    (D/f'checked_{key}_{pen}.json').write_text(json.dumps(result)+'\n')
if __name__=='__main__':main()
