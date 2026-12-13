from audit import *
from math import isqrt
import subprocess


def row(x):
    return str(len(x))+" "+" ".join(map(str,x))+"\n"


def main():
    start = time.perf_counter()
    eyes = inputs()
    results = {}
    for s in [0,1]:
        pairs = [list(zip(x[s::2],x[s+1::2])) for x in eyes]
        distinct = len(set(itertools.chain(*pairs)))
        stats = dict(blocks=sum(map(len,pairs)),distinct=distinct,
                     required=1+isqrt(distinct-1),repeats=[len(x)-len(set(x)) for x in pairs])
        results[str(s)] = stats
        print(s,stats)
    for lang in ["EN","FI"]:
        for sep in [""," "]:
            verses = list(books(lang,sep))
            for filtered in range(1+(lang=="EN")):
                if filtered:
                    verses = [[v for v in x if v>=0] for x in verses]
                name = lang+("space" if sep else "joined")+("filtered" if filtered else "")
                data = "".join(map(row,eyes+verses))
                output = subprocess.check_output(["generated/work_W582/pattern"],text=True,input=data)
                tab = [list(map(int,x.split())) for x in output.splitlines()]
                assert len(tab)==18 and all(x[2]>0 for x in tab)
                for j,(_,n,_,b,i) in enumerate(tab):
                    if n:
                        w = eyes[j%9]
                        text = verses[b-1][i:i+len(w)]
                        def code(x):
                            pairs = list(zip(x[j//9::2],x[j//9+1::2]))
                            return [pairs.index(p) for p in pairs]
                        assert code(w)==code(text)
                results[name] = tab
                print(name,[x[1] for x in tab])
    results["seconds"] = time.perf_counter()-start
    print(results["seconds"])
    (OUT/"patterns.json").write_text(json.dumps(results,indent=1)+"\n")


if __name__=="__main__":
    main()
