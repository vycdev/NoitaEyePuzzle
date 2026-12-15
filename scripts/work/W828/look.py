"""Check exactly the four remaining three-start cases with word-two domains."""
import initial
import json
import model as m
import random
import subprocess
import time


def run(jobs,limit):
    text=str(len(jobs))+"\n"+"".join(" ".join(map(str,[len(row),*row]))+"\n"
                                    for pk in jobs for row in pk)
    both=[]
    for i in range(2):
        lines=subprocess.check_output([m.BULK/"look",str(i),str(limit)],input=text,text=True)
        records=[]
        for line in lines.splitlines():
            *nums,cpu=line.split()
            records.append([*map(int,nums),float(cpu)])
        assert len(records)==len(jobs)
        both.append(records)
    pairs=list(zip(*both))
    for a,b in pairs:
        if min(a[0],b[0])>=0:
            assert a[0]==b[0]
            if not a[0]:
                assert a[2:5]==b[2:5],(a,b)
    return pairs


def main():
    t0=time.process_time()
    data,expected=initial.examples()
    jobs=[pk for k,pk in data[:90] if k==3]
    truth=[want for (k,pk),want in zip(data[:90],expected) if k==3]
    rng=random.Random(828131)
    for j in range(12):
        # Four independently scattered values per panel. Three initial
        # effective shifts and a completely new coefficient on each word.
        digits=rng.sample(range(82),5)
        slopes=[2,41,17,6,81]
        code=rng.sample(range(1,82),36)
        rows=[]
        for i in range(9):
            h=i%3
            row=[]
            for w in range(4):
                word=[code[i*4+w]]*32
                b=digits[w]+slopes[w]*h
                row.extend((x+b)%82 for x in word+[0])
                h=sum(word)
            rows.append(bytes(row))
        jobs.append(rows)
        truth.append(1)
    pairs=run(jobs,45)
    assert all(x[0]==y[0]==v for (x,y),v in zip(pairs,truth))
    c=dict(pass_count=sum(truth),fail_count=truth.count(0),
           cpu=[time.process_time()-t0,*(x[-1] for x in pairs[-1])])
    print(c,flush=True)
    pk=m.inputs()[1]
    old=json.loads((m.OUT/"initial.json").read_text())["cases"]["3"]
    keys=[key for key,(a,b) in old.items() if min(a[0],b[0])<0]
    pairs=run([pk[key][1] for key in keys],72)
    result=dict(zip(keys,pairs))
    print(result,flush=True)
    m.save("look.json",dict(controls=c,cases=result))


if __name__=="__main__":
    main()
