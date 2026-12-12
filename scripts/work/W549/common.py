"""Directed graph screen for arbitrary shared character sets under printed laws."""
from native import compile_helper
import subprocess
import time
import trial
import count
import audit


def main():
    start=time.perf_counter()
    target = compile_helper('common')
    totals=count.totals()
    results=dict(counts=totals,polynomial_tiny=count.tiny())
    edges=sorted({(a,b) for r in audit.carriers() for a,b in zip(r[2::2],r[3::2])})
    vals=[len(edges)]+[v for t in edges for v in t]
    for k in totals:
        vals+=list(trial.table(('D',k,False),6889)[0])
    for traversal in ('0','1'):
        rows=[]
        with subprocess.Popen([str(target),traversal],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
            proc.stdin.write(' '.join(map(str,vals))+'\n')
            proc.stdin.close()
            results['tiny']=int(proc.stdout.readline())
            for line in proc.stdout:
                k,h,rev,n,visited,cut,grouped,passed,checks=map(int,line.split())
                assert n==totals[k][h] and visited+cut+grouped<=n and passed<=visited+grouped
                left=n-visited-cut-grouped
                print(traversal,k,h,rev,n,visited,cut,grouped,passed,left,flush=True)
                rows.append(dict(step=k,holes=h,reverse=rev,cover_count=n,visited=visited,excluded_subtree=cut,
                                 admitted_subtree=grouped,passes=passed,unvisited=left,endpoint_passes_visited=checks))
        assert proc.returncode==0 and len(rows)==9
        results[traversal]=rows
    for a,b in zip(results['0'],results['1']):
        if a['unvisited']==b['unvisited']==0:
            assert a['passes']==b['passes']
    results['seconds']=time.perf_counter()-start
    trial.save(trial.OUT/'common.json',results)
    print(results['seconds'])


if __name__=='__main__':
    main()
