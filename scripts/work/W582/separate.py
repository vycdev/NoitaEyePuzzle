from audit import *
from cover import streams
from pattern import row
from edit import price
from verify import independent
import subprocess


def main():
    start = time.perf_counter()
    sources = [x for lang in ["EN","FI"] for sep in [""," "] for x in streams(lang,sep)]
    w = json.loads((OUT/"cover.json").read_text())["mixed"][1]["w"]
    text = str(len(sources))+"\n"+"".join(row(x) for x in sources)
    seed = " ".join(map(str,w+[3750,32500,65106]))+"\n"
    history = []
    with subprocess.Popen(["generated/work_W582/separate"],stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE,text=True) as proc:
        proc.stdin.write(text+seed)
        proc.stdin.close()
        for line in proc.stdout:
            it,k,bound,b,h,H,total,*w = map(int,line.split())
            assert sum(w)==total and min(w)>=0 and max(w)<=10000 and len(w)==900
            history.append([it,k,bound,b,h,H,total])
            print(history[-1],time.perf_counter()-start)
        assert proc.wait()==0
    assert h>=10000 and b>0
    assert bound==(4290000-total-507*b-9*H+h-1)//h
    assert price(sources,[(w,[(b,h)])])==[H]
    check = [list(g) for lang in ["EN","FI"] for sep in [""," "]
             for x in independent(lang,sep) for valid,g in itertools.groupby(x,lambda v:v>=0) if valid]
    assert check==sources
    data = f"{b} {h} {H}\n"+" ".join(map(str,w))+"\n"+text
    peak,work = map(int,subprocess.check_output(
        ["generated/work_W582/edit_replay"],text=True,input=data).split())
    assert peak==H
    result = dict(history=history,w=w,work=work,seconds=time.perf_counter()-start)
    print(work,result["seconds"])
    (OUT/"separate.json").write_text(json.dumps(result)+"\n")


if __name__=="__main__":
    main()
