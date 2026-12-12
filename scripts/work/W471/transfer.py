"""Paired sensitivity of number of pairs and number of covered cells."""
from coverage import curve
from power import *


def main():
    start=time.monotonic()
    rows=load_corpus()
    rep=Replay()
    raw=json.loads((OUT/"primary.json").read_text())["reference"]
    plants=json.loads((OUT/"power.json").read_text())["data"]
    mat=[]
    for case in range(999):
        packet=draw(rows,"N",case)
        _,hits=rep.check(packet)
        stats=curve(hits)[6]
        assert stats[:2]==raw[case][:2]
        mat.append(stats)
    ref=[Counter(map(str,column)) for column in zip(*mat)]
    result=dict(reference=ref)
    for arm,table in plants.items():
        counts=Counter()
        amounts=[]
        for case,line in enumerate(table):
            packet=plant(rows,arm,case)[0]
            _,hits=rep.check(packet)
            stats=curve(hits)[6]
            assert stats[:2]==line[3:5] and call(stats[:2],ref[:2])==line[5]
            union=call(stats[2:],ref[2:])
            counts[str(line[5])+str(int(union))]+=1
            amounts.append(stats[2:])
        result[arm]=dict(calls=counts,mean=list(map(statistics.mean,zip(*amounts))))
        print(arm,result[arm],flush=True)
    rep.close()
    result["seconds"]=time.monotonic()-start
    print(result["seconds"])
    (OUT/"transfer.json").write_text(json.dumps(result)+"\n")


if __name__=="__main__":
    main()
