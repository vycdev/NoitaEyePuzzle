"""Supply the shared digits of the 8b positive controls, never Eye packets."""
import subprocess
import time
import frames as F
import rejoin


if __name__=="__main__":
    start=time.process_time()
    plain=list(rejoin.plants())
    data=[]
    for i,(rows,a,digits) in enumerate(rejoin.plants(True)):
        assert rows==plain[i][0][-1]
        data.append(" ".join(map(str,[82,9,32,a,8]+[v for r in rows for v in (len(r),*r)]+digits)))
    results=[]
    for route in [0,1]:
        raw=subprocess.check_output([F.BULK/"slip",str(route),"prose"],input="\n".join(data)+"\n",text=True)
        checks=[]
        for line in raw.splitlines():
            *values,cpu=line.split()
            checks.append([*map(int,values),float(cpu)])
        assert len(checks)==8 and all(x[0]==1 for x in checks)
        results.append(checks)
        print(route,checks[-1])
    F.save("witness.json",dict(results=results,python_cpu=time.process_time()-start))
