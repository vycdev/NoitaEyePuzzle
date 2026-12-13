from screen import *


def main():
    start=time.monotonic()
    eyes=physical()[0]
    best=0
    null=[]
    for i in range(199):
        rng=random.Random(int.from_bytes(hashlib.sha256(f'W625|R|{i}'.encode()).digest(),'big'))
        perm=list(range(83))
        perm.remove(66)
        rng.shuffle(perm)
        perm.insert(66,66)
        table=bytes(perm)+bytes(173)
        wire=[row.translate(table) for row in eyes]
        assert all(map(legal,wire)) and len(set(perm))==83
        scores=[]
        for j,key in enumerate(MENU):
            rows=[decode(w,key) for w in wire]
            s=score(rows)
            scores.append(s)
            if s>best:
                best,which,selected=s,[i,j],rows
        null.append(scores)
    with (BULK/'labels.txt').open('w') as fp:
        show(fp,which,selected)
    threshold=max(json.loads((OUT/'screen.json').read_text())['actual'])
    p=(1+sum(max(l)>=threshold for l in null))/200
    elapsed=time.monotonic()-start
    print(Counter(map(max,null)),p,elapsed)
    (OUT/'labels.json').write_text(json.dumps(dict(null=null,best=which,p=p,seconds=elapsed))+'\n')


if __name__=='__main__':
    main()
