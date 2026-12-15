"""Smallest shared letter capacity allowing release under arbitrary history."""
from collections import Counter
import model as m
import history


def main():
    pk=m.inputs()[1]
    result={}
    budget=28
    used=[0.,0.]
    for cap in range(37,82):
        if budget-max(used)<0.2:
            break
        jobs=[history.rows_to_text(82,-140,cap,rows) for _,rows in pk.values()]
        records=dict(zip(pk,history.invoke(jobs,budget-max(used),True)))
        for r,q in enumerate(list(records.values())[-1]):
            used[r]+=q[-1]
        print(cap, Counter((a[0],b[0]) for a,b in records.values()),used,flush=True)
        for a,b in records.values():
            if min(a[0],b[0])>=0:
                assert a[0]==b[0]
        result[cap]=records
        m.save("margin.json",dict(cases=result,used=used))
        if any(a[0] or b[0] for a,b in records.values()):
            break


if __name__=="__main__":
    main()
