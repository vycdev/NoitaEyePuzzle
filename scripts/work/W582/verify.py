"""Audit support bounds by direct extension of all windows."""
from audit import *
import subprocess
from pattern import row


def independent(lang,sep):
    name = "english_pg5186" if lang=="EN" else "finnish_pg7000"
    lines = Path("data/reference_texts/kalevala_"+name+".txt").read_text(encoding="utf-8-sig")
    parts = []
    skip = False
    for line in lines.splitlines():
        if line=="EPILOGUE" or line.startswith("*** END OF THE PROJECT GUTENBERG"):
            break
        if lang=="EN":
            if re.fullmatch("RUNE [IVXL]+[.]",line.rstrip()):
                parts.append([])
                skip = True
                continue
            if skip:
                assert line.strip()
                skip = False
                continue
        elif (len(line)-len(line.lstrip()) in (2,3,4) and line.strip().endswith(" runo")
              and len(line.split())==2 and line.split()[0].istitle()):
            parts.append([])
            continue
        if parts:
            text = unicodedata.normalize("NFC",line).upper()
            parts[-1].extend("".join(g) for k,g in itertools.groupby(text,str.isalpha) if k)
    return [[A.find(ch) for ch in sep.join(words)] for words in parts]


def tiny():
    # Every binary length-5 string, two windows of two pairs each.
    checks = 0
    for x in itertools.product(range(2),repeat=5):
        sets = [{x[j:j+2] for j in (s,s+2)} for s in (0,1)]
        opt = max(len(a|b) for a,b in itertools.product(sets,repeat=2))
        for weights in itertools.product(range(3),repeat=4):
            w = dict(zip(itertools.product(range(2),repeat=2),weights))
            upper = sum(weights)+2*max(sum(2-w[v] for v in group) for group in sets)
            assert upper>=2*opt
            checks += 1
    return checks


def main():
    start = time.perf_counter()
    proofs = json.loads((OUT/"cover.json").read_text())
    source = {}
    for lang in ["EN","FI"]:
        for sep in [""," "]:
            x = independent(lang,sep)
            assert x==list(books(lang,sep))
            source[lang+str(len(sep))] = x
    source["mixed"] = sum(source.values(),[])
    output = dict(tiny=tiny())
    for key,rows in source.items():
        data = str(len(rows))+"\n"+"".join(row(x) for x in rows)
        output[key] = []
        for s,record in enumerate(proofs[key]):
            per = [set(zip(x[s::2],x[s+1::2])) for x in inputs()]
            distinct = len(set().union(*per))
            sizes = [(len(x)-s)//2 for x in inputs()]
            lengths = sorted(set(sizes))
            w = record["w"]
            text = row(lengths)+" ".join(map(str,w))+"\n"+data
            res = subprocess.check_output(["generated/work_W582/verify"],input=text,text=True)
            result = list(map(int,res.split()))
            m = len(lengths)
            assert result[:m]==record["maxima"]
            assert [v*10000 for v in result[m:]]==record["unweighted"]
            nums = dict(zip(lengths,result[m:]))
            obj = sum(w)+sum(result[lengths.index(n)] for n in sizes)
            assert obj==min(record["history"])
            lower = distinct-obj//10000
            local = [max(0,len(v)-nums[n]) for v,n in zip(per,sizes)]
            print(key,s,obj,lower,local)
            output[key].append(dict(numerator=obj,distinct=distinct,gap=lower,local=local))
    output["seconds"] = time.perf_counter()-start
    print(output["seconds"])
    (OUT/"verified.json").write_text(json.dumps(output,indent=1)+"\n")


if __name__=="__main__":
    main()
