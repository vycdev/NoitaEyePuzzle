from screen import inputs,KEY,OUT,SIZE,json,hashlib,random,time
from subprocess import check_output
from collections import Counter

def planted(i):
    rng=random.Random(int.from_bytes(hashlib.sha256(f'W650|depth|{i}'.encode()).digest(),'big'))
    rows=[rng.sample(range(83),30) for _ in range(14)]
    order=rng.sample(range(10),10)
    return [[rng.choice(rows[d]) for j in order for d,_ in enumerate(range(j,n,10))] for n in SIZE]

def cost(c,o):
    counts=[Counter() for _ in range(14)]
    for row in c:
        cells=iter(row)
        for j in o:
            for d,_ in enumerate(range(j,len(row),10)):
                counts[d][next(cells)]+=1
        assert not list(cells)
    return [x for limit in (14,9) for x in
            [sum(v for f in counts[:limit] for _,v in f.most_common()[k:]) for k in (30,45)]+
            [max(map(len,counts[:limit]))]]
def main():
    start=time.monotonic()
    order=sorted(range(10),key=lambda j:KEY[j][2])
    packets=[inputs()[1]]+[planted(i) for i in range(1,4)]
    inp=[*order,len(packets)]
    for packet in packets:
        for c in packet: inp.extend([len(c),*c])
    lines=check_output(['generated/work_W650/depth'],input=' '.join(map(str,inp)),text=True).splitlines()
    result=[]
    assert len(lines)==len(packets)
    for packet,line in zip(packets,lines):
        numbers=list(map(int,line.split()))
        assert numbers[:12]==cost(packet,range(10))+cost(packet,order)
        assert numbers[-1]==302400
        if result: assert numbers[12:15]<=[0,0,30]
        result.append(numbers)
    obj=dict(data=result,seconds=time.monotonic()-start)
    print(obj)
    (OUT/'depth.json').write_text(json.dumps(obj)+'\n')

if __name__=='__main__': main()
