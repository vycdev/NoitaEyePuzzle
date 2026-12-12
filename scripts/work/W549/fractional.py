"""Generate verifiable source-only bounds for packed pairs from K snippets."""
import itertools
import json
from native import compile_helper
import subprocess
import time
import trial
import audit
import verse


def tiny():
    cases=0
    subsets=[set(i for i in range(3) if v>>i&1) for v in range(8)]
    for w in itertools.product((0,1,512,1023,1024),repeat=3):
        for a,b in itertools.product(subsets,repeat=2):
            assert 1024*len(a|b)<=sum(w)+sum(1024-w[x] for s in (a,b) for x in s)
            cases+=1
    return cases


def controls(book,sizes,w,peaks,total):
    count=0
    maps,_=audit.transforms()
    for corpus in book:
        plain=[verse.blocks(text[:n]) for text,n in zip(corpus,sizes)]
        for row,limit in zip(plain,peaks):
            assert sum(1024-w[x] for x in set(row))<=limit
        for table in maps.values():
            before=set(x for row in plain for x in row)
            after={table[bytes(divmod(x,83))] for row in plain for x in row}
            assert len(before)==len(after)<=total//1024
            count+=1
    return count


def main():
    start=time.perf_counter()
    target = compile_helper('fractional')
    prior=json.loads((trial.OUT/'diversity.json').read_text())['groups']['63']
    sources=[]
    stream=[]
    for i in range(2):
        for runes in zip(*verse.verse(i)):
            records=[]
            for text in runes:
                v=[trial.ABC.index(c) for c in text]
                stream.append(' '.join(map(str,[len(v)]+v)))
                records.append(v)
            sources.append(records)
    sizes={}
    for cut in (0,24):
        sizes[cut]=[len(row)-2-cut for row in audit.carriers()]
        high=set(prior[str(cut//24)+'_0']['selected'])
        stream.append(' '.join(map(str,sizes[cut])))
        stream.append(' '.join('1024' if x in high else '0' for x in range(6889)))
    result={'tiny':tiny(),0:{'curve':[]},24:{'curve':[]}}
    with subprocess.Popen([str(target)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        proc.stdin.write('\n'.join(stream)+'\n')
        proc.stdin.close()
        for line in proc.stdout:
            op,*vals=line.split()
            cut,at,total,*rest=map(int,vals)
            curve=result[cut]['curve']
            if op=='round':
                assert at==len(curve)
                curve.append(total)
                if at%16==0:
                    print(cut,at,min(curve)//1024,flush=True)
                continue
            assert op=='result' and total==min(curve) and at==curve.index(total)
            local,w=rest[:9],rest[9:]
            assert len(w)==6889 and min(w)>=0 and max(w)<=1024
            assert total==sum(w)+sum(local)
            assert curve[0]==1024*prior[str(cut//24)+'_0']['upper']
            result[cut].update(index=at,total=total,local=local,global_part=sum(w),
                               weights={j:x for j,x in enumerate(w) if x},upper=total//1024,
                               plants=controls(sources,sizes[cut],w,local,total))
            print(cut,at,total,local,sum(w),total//1024,flush=True)
    assert proc.returncode==0 and 'upper' in result[24]
    result['seconds']=time.perf_counter()-start
    trial.save(trial.OUT/'fractional.json',result)
    print(result['seconds'])


if __name__=='__main__':
    main()
