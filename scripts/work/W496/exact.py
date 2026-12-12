"""Enumerate size-13 or size-14 sets not excluded by the cover-price bound."""
from union_bound import t,OUT,Counter,perf_counter,BIN,subprocess
from nodes import NODES
from transfer import kills
from replay import read,np
import sys
import struct


def run(which,size):
    start=perf_counter()
    d=t.load(OUT/('nodes_'+which+'.json'))
    slack=d['rounds'][-1]['residual']
    target=((9*d['D']+9)//10)*1000000-slack
    c=Counter()
    for line in (OUT/(which+'.tsv')).read_text().splitlines():
        i,v,m=line.split()
        c[int(m,0)]+=int(v)
    loads=[sum(v for m,v in c.items() if m>>j&1) for j in range(116)]
    assert sum(sorted(loads,reverse=True)[:12])<target
    lines=[f'116 {len(c)} {size} {size} {target}']
    for mask,price in c.items():
        vertices=[j for j in range(116) if (mask>>j)&1]
        lines.append(' '.join(map(str,[price,len(vertices),*vertices])))
    head=('\n'.join(lines)+'\n').encode()
    blocks=[]
    a,b=np.array(NODES)[np.array(np.triu_indices(116,1))]
    cases=[]
    for r in t.load(OUT/(which+'.json'))['records']:
        _,src,rows=read(r['index'])
        cases.append((src,rows))
        bits=np.packbits((src[a,None]==src[b,None])!=(rows[:,a].T==rows[:,b].T),axis=1)
        blocks.append(np.pad(bits,((0,0),(0,(-bits.shape[1])%8))))
    wire=struct.pack('<12H',*(len(rows) for src,rows in cases))+np.hstack(blocks).tobytes()
    # Also grade the original price-only example using direct partitions.
    example=t.load(OUT/('union_'+which+'.json'))['rows'][0]['cells']
    def direct(indices):
        vals=[kills(src,rows,[NODES[i] for i in indices]) for src,rows in cases]
        good=sum(10*v>=9*len(rows) for v,(_,rows) in zip(vals,cases))
        return dict(values=vals,good=good,hits=sum(vals))
    records=[]
    binary='exact' if size==13 else 'fourteen'
    limit=598 if size==13 else 718
    for direction in (b'F',b'R'):
        proc=subprocess.run([BIN.with_name(binary),str(limit-(perf_counter()-start))],
                            input=head+direction+wire,capture_output=True,check=True)
        report=proc.stdout
        leaves,status,k,visits,seconds,*nodes=report.decode().split()
        out=dict(leaves=int(leaves),status=status,visits=int(visits),seconds=float(seconds))
        if size==13:
            survivors=sorted(sorted(map(int,line.split()[1:])) for line in proc.stderr.splitlines())
            assert len(survivors)==int(leaves)==len(set(map(tuple,survivors)))
            tests=[]
            for g in survivors:
                mask=sum(1<<j for j in g)
                payment=sum(price for bits,price in c.items() if mask&bits)
                assert payment>=target
                dcheck=direct(g)
                assert dcheck['good']<9 or 10*dcheck['hits']<9*d['D']
                tests.append(dict(indices=g,payment=payment,**dcheck))
            out['direct']=tests
            if records:
                assert records[0]['direct']==tests
        if nodes:
            out['nodes']=list(map(int,nodes))
            out.update(direct(out['nodes']))
            assert out['good']>=9 and 10*out['hits']>=9*d['D']
        print(which,{k:v for k,v in out.items() if k!='direct'},flush=True)
        records.append(out)
        t.save(OUT/(binary+'_'+which+'.json'),dict(records=records,example=direct(example),
                                                  seconds=perf_counter()-start))
        if status!='unsat' or perf_counter()-start>limit/2:
            break
    if len(records)==2:
        assert records[1]['status']!='sat'
        if size==13 and records[-1]['status']=='unsat':
            assert records[0]['leaves']==records[1]['leaves']>0


if __name__=='__main__':
    assert sys.argv[2] in ("13","14")
    run(sys.argv[1],int(sys.argv[2]))
