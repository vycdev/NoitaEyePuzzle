from audit import *
from cover import streams
from pattern import row
import subprocess


def frames():
    options = [[list(zip(x[s::2],x[1+s::2])) for s in [0,1]] for x in inputs()]
    return [(len(set(itertools.chain(*blocks))),sum(map(len,blocks)))
            for blocks in itertools.product(*options)]


def price(rows,queries):
    data = str(len(rows))+"\n"+"".join(row(x) for x in rows)+str(len(queries))+"\n"
    for w,menu in queries:
        data += " ".join(map(str,w))+"\n"+str(len(menu))+"\n"
        data += "".join(f"{b} {h}\n" for b,h in menu)
    result = subprocess.check_output(["generated/work_W582/edit"],input=data,text=True)
    return list(map(int,result.split()))


def main():
    start = time.perf_counter()
    sources = {lang+str(len(sep)):list(streams(lang,sep))
               for lang in ["EN","FI"] for sep in [""," "]}
    sources["mixed"] = sum(sources.values(),[])
    certs = json.loads((OUT/"cover.json").read_text())
    choices = frames()
    print("frames",min(choices),max(choices))
    result = {}
    for key in ["mixed","EN0","EN1","FI0","FI1"]:
        records = []
        # Coarse prices centered below mean certified clean-window rates.
        center = {"mixed":3500,"EN0":2500,"EN1":2000,"FI0":1000,"FI1":1250}[key]
        for idx in [0,1]:
            w = certs[key][idx]["w"]
            if idx==0:
                menu = list(itertools.product(range(max(500,center-1000),center+1001,500),
                                              [10000,15000,20000,25000,30000]))
            else:
                _,_,b0,h0,_ = max(records)
                menu = [(b0+v,h0+t) for v in [-250,0,250] for t in [-2500,0,2500]
                        if h0+t>=10000 and b0+v>0]
            vals = price(sources[key],[(w,menu)])
            assert len(vals)==len(menu)
            for (b,h),H in zip(menu,vals):
                need = min(u*10000-b*n for u,n in choices)-sum(w)-9*H
                records.append(((need+h-1)//h,idx,b,h,H))
            print(key,idx,max(records),time.perf_counter()-start)
        result[key] = dict(best=max(records),trials=records)
    result["seconds"] = time.perf_counter()-start
    (OUT/"edit.json").write_text(json.dumps(result,indent=1)+"\n")


if __name__=="__main__":
    main()
