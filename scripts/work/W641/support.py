"""Aggregate occupancy bounds for all supplied clocks."""
import json
from itertools import combinations
import subprocess
import time
from main import eyes, TMP, OUT, menu, transform, books, ALPHABET


def reference(rows):
    masks = list(map(set,rows))
    return tuple([len(s) for s in masks]+[
        min(len(set.union(*t)) for t in combinations(masks,3)),len(set.union(*masks))])


def measure(packet, check):
    src="".join(" ".join(map(str,[len(row)]+row))+"\n" for row in packet)
    p=subprocess.Popen([str(TMP/"support")],text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    p.stdin.write(src)
    p.stdin.close()
    bounds={}
    for line in p.stdout:
        swap,X,printed,*counts=map(int,line.split())
        if printed:
            check.remove((X,tuple(counts)))
        for name in (["all","printed"] if printed else ["all"]):
            d=bounds.setdefault(name+("X" if X else "Y"),dict(n=0,mins=[83]*11))
            d["n"]+=1
            d["mins"]=list(map(min,d["mins"],counts))
    assert p.wait()==0 and not check
    assert sum(r["n"] for r in bounds.values())==4*16**2*14**2+16
    return bounds


def main():
    start=time.monotonic()
    keys=[(i,k) for i,k in enumerate(menu()) if i<32 and all(k[:2])]
    packet=eyes()[2]
    text=(TMP/"read.txt").read_text().splitlines()
    check=[(int(k[2]=="X"),reference(text[10*i+1:10*i+10])) for i,k in keys]
    reports={"actual":measure(packet,check)}
    for (lang,book),(_,selected) in zip(books(),keys[:2]):
        source=[[ALPHABET.index(c) for c in s[:len(row)]] for s,row in zip(book,packet)]
        wire=[transform(row,selected,False)[0] for row in source]
        check=[(int(k[2]=="X"),reference([transform(y,k,True)[0] for y in wire])) for _,k in keys]
        assert (int(selected[2]=="X"),reference(source)) in check
        reports[lang]=measure(wire,check)
        assert reports[lang]["printed"+selected[2]]["mins"][-1]<=30
    reports["seconds"]=time.monotonic()-start
    print(reports)
    (OUT/"support.json").write_text(json.dumps(reports)+"\n")


if __name__=="__main__":
    main()
