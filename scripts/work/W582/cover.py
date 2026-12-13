from audit import *
import subprocess
from pattern import row


def streams(lang,sep):
    for x in books(lang,sep):
        for valid,run in itertools.groupby(x,lambda v:v>=0):
            if valid: yield list(run)


def main():
    start = time.perf_counter()
    sources = {lang+str(len(sep)):list(streams(lang,sep))
               for lang in ["EN","FI"] for sep in [""," "]}
    sources["mixed"] = sum(sources.values(),[])
    results = {}
    for key,rows in sources.items():
        data = str(len(rows))+"\n"+"".join(map(row,rows))
        output = subprocess.check_output(["generated/work_W582/cover","32"],input=data,text=True)
        a = [list(map(int,l.split())) for l in output.splitlines()]
        results[key] = []
        for s in [0,1]:
            history,zero,peak,cert = a[4*s:4*s+4]
            assert min(cert)>=0 and max(cert)<=10000 and len(cert)==900
            result = dict(history=history,unweighted=zero,maxima=peak,w=cert)
            results[key].append(result)
            print(key,s,history[:4],min(history),time.perf_counter()-start)
    results["seconds"] = time.perf_counter()-start
    (OUT/"cover.json").write_text(json.dumps(results)+"\n")


if __name__=="__main__":
    main()
