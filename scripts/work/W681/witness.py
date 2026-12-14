"""Generate a short one-row obstruction check, independent of the cycle census."""
from common import P,A,S,save
from imports import load


def run():
    rows = []
    retry = load('retry')['per_setup']
    for n in (27,30,74,82,83):
        for nearest in (False,True):
            def bin_at(offset):
                x = S*pow(A,-offset,P) % P
                j = ((n-1)*x+P//2)//P if nearest else (n*x)//P
                return x,j
            _,last = bin_at(0)
            seen = set()
            j = 1
            while True:
                x,b = bin_at(j)
                if b==last:
                    break
                seen.add(b)
                j+=1
                assert j<P
            assert pow(A,j,P)*x%P==S
            for item in retry:
                size,r,force,k = item['rule']
                if (size,r,k)==(n,nearest,1):
                    assert (len(seen)>=n-force-1)==bool(item['preimage_count'])
            rows.append(dict(n=n,kind='R' if nearest else 'F',last=last,
                             previous=x,distance=j,intervening_distinct=len(seen)))
    save('witness.json',rows)
    for row in rows:
        print(*row.values())


if __name__ == '__main__':
    run()
