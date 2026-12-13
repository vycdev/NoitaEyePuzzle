from audit import *
import subprocess


def cases():
    for n in (5,7,9,83):
        for order in itertools.permutations("ABCD"):
            for mask in range(16 if n==83 else 1):
                key = [KEYS[ord(c)-65][::-1] if mask>>i&1 else KEYS[ord(c)-65]
                       for i,c in enumerate(order)]
                yield n,"".join(order),mask,key


def block(x,y,key,n):
    t = [x,y]
    for r,c in key:
        t.append((t[-2]+pow(t[-1]+r,2,n)+c)%n)
    return tuple(t[-2:])


def direct(s,key,n,mode):
    pairs = {(x,y):block(x,y,key,n) for x,y in itertools.product(s,repeat=2)
             if not mode or x!=y}
    for (a,b),(c,d) in itertools.product(pairs,repeat=2):
        if mode and b==c: continue
        x,y = pairs[a,b]
        z,w = pairs[c,d]
        if x==y or y==z or z==w:return False
    return True


def main():
    start = time.perf_counter()
    args = list(cases())
    data = "".join(str(n)+" "+" ".join(str(x) for pair in key for x in pair)+"\n"
                   for n,o,m,key in args)
    lines = subprocess.check_output(["generated/work_W582/domain"],input=data,text=True).splitlines()
    assert len(lines)==2*len(args)
    proof = {}
    for j,(n,o,m,key) in enumerate(args):
        for mode in [0,1]:
            k,*a = map(int,lines[2*j+mode].split())
            counts,wit = a[:k+1],a[k+1:]
            assert len(set(wit))==len(wit)==k and direct(wit,key,n,mode)
            if n<83:
                observed = [sum(direct(s,key,n,mode) for s in itertools.combinations(range(n),t))
                            for t in range(n+1)]
                assert counts+[0]*(n-k)==observed
            else:
                proof[f"{o}-{m}-{mode}"] = [counts,wit]
    print([Counter(len(w) for k,(c,w) in proof.items() if k.endswith(str(mode))) for mode in [0,1]])
    print(time.perf_counter()-start)
    (OUT/"domain.json").write_text(json.dumps(dict(seconds=time.perf_counter()-start,proof=proof))+"\n")


if __name__=="__main__":
    main()
