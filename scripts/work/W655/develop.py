"""Pre-freeze controls and complete pair sweep."""
import time
from draws import *


def compare(row,pair):
    t,u = [],[]
    z = running.stream(row,pair,False,t)
    assert audit.scan(row,*pair,False,u)==z and t==u
    for fn,args in [(running.stream,(pair,)),(audit.scan,pair)]:
        v=[]
        assert fn(z,*args,True,v)==row and t==v
    return z,t


def checks(tables,replay):
    walk = [[(66+i)%83 for i in range(n)] for n in LENGTHS]
    packet_shape(walk)
    from collections import Counter,defaultdict
    signatures=defaultdict(list)
    hits=Counter()
    depths=Counter(len(path) for path in audit.PATHS.values())
    for a,b in running.PAIRS:
        pair = a,b
        signature=bytearray()
        for x in range(82):
            for y in range(82):
                z,states=compare([x,y],pair)
                signature.append(z[1])
                hits[sum((y+a*d+2)%(b+1)==0 for d,_,_ in audit.PATHS[y])]+=1
            compare([x]*135,pair)
        signatures[bytes(signature)].append(pair)
        compare(list(range(82))*3,pair)
        k = a,b,(a*b)%29
        plain = audit.invert(walk,k)
        for row,p in zip(running.ranks(walk),plain):
            assert running.restore(row,pair)==p[1:]
        assert emit(plain,k)==audit.forward(plain,k)==walk
    faults = []
    for name in ['head','length','double','range','support']:
        bad = [b[:] for b in walk]
        if name=='head': bad[0][0]=2
        if name=='length': bad[-1].pop()
        if name=='double': bad[1][1]=66
        if name=='range': bad[2][-1]=83
        if name=='support': bad=[[5 if x==0 else x for x in b] for b in walk]
        try:
            packet_shape(bad)
        except ValueError:
            faults.append(name)
        else:
            raise AssertionError(name)
    rows = [[0]*(n-1) for n in LENGTHS]
    tie = running.decide(rows,{lang:({},running.PENALTY) for lang in tables})
    assert len(tie['winners'])==1856 and tie['distinct']>1 and tie['offer'] is None
    rows=[running.mix([0]*(n-1),(1,1)) for n in LENGTHS]
    single=running.decide(rows,{l:({(2,0,0,0):0,(0,0,0,0):-0.01},-1) for l in tables})
    assert len(single['winners'])>=4 and single['offer']['key']==[1,1,2]
    assert single['offer']['language']=='EN'
    expected=defaultdict(list)
    for a,b in running.PAIRS:
        expected[b,a%(b+1)].append((a,b))
    assert sorted(expected.values())==sorted(signatures.values())
    return dict(repeats=64*82,depths=depths,hits=hits,prefixes=64*82**2,
                walk_cells=64*1027,faults=faults,classes=list(signatures.values()),
                tied_texts=tie['distinct'],duplicate_keys=len(single['winners']))


def aliases(c):
    from collections import defaultdict
    ans={}
    for mode,rows in [('encode',[b[1:] for b in c['plain']]),
                      ('decode',running.ranks(c['wire']))]+[
            ('twin'+str(i),running.ranks(t['wire'])) for i,t in enumerate(c['twins'])]:
        histories,outputs=defaultdict(list),defaultdict(list)
        for pair in running.PAIRS:
            trace=[]
            values=[]
            for row in rows:
                t,u=[],[]
                z=running.stream(row,pair,mode!='encode',t)
                assert audit.scan(row,*pair,mode!='encode',u)==z and t==u
                trace.extend(t)
                values.append(bytes(z))
            histories[b''.join(trace)].append(pair)
            outputs[tuple(values)].append(pair)
        ans[mode]=dict(histories=list(histories.values()),outputs=list(outputs.values()))
    return ans


def main():
    start = time.process_time()
    books,counts,replay = sources()
    tables = running.tables_for(counts)
    report = checks(tables,replay)
    cases = generate(books,'development',False)
    rows = []
    for c in cases:
        results = []
        for wire in [c['wire']]+[t['wire'] for t in c['twins']]:
            out = running.solve(wire,tables)
            audit.verify(wire,out,replay)
            results.append(out)
        rows.append(dict(key=c['key'],distances=verify_case(c,books),results=results,aliases=aliases(c)))
        print(c['language'],c['key'],[(r['winners'][:3],r['minimum']) for r in results],flush=True)
    write(OUT/'development.json',dict(cases=rows,checks=report,cpu=time.process_time()-start))


if __name__=='__main__':
    main()
