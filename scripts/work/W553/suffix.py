"""Private rules with arbitrary subsets of surviving flags after clock 23."""
from fault import contents
from pairs import *


def make(row,cut,tag):
    path=BIN/f'suffix_{tag}.bin'
    stats=[]
    for rev in range(2):
        proc=subprocess.run([BIN/'suffix',str(rev),str(cut),'30',path],
                            input=' '.join(map(str,[len(row)]+list(row))),text=True,
                            stdout=subprocess.PIPE,timeout=600,check=True)
        a,b,c,d,e,t=proc.stdout.split()
        dig=hashlib.sha256(path.read_bytes()).hexdigest()
        assert int(a)==len(set(row[:cut])&set(row[cut:])) and int(b)==256<<int(a)
        stats.append(dict(flags=int(a),cases=int(b),passing=int(c),minimum=int(d),
                          distinct=int(e),sha256=dig,seconds=float(t)))
    assert all(stats[0][k]==stats[1][k] for k in stats[0] if k!='seconds')
    return path,stats


def legal(row,cut,tab,state,seen):
    ends=''
    for g in row[cut:]:
        v=tab[2*state+(g in seen)]
        state=v&1
        ends+='FB'[v//2]
        seen.add(g)
    return reduce_rows(w539.piles([row[cut:]],ends))[0]


def check():
    for row in ([1,2,3,1,3,4,3,2,1],[1,1,2,3,2,3,1],[1,2,3,4,5,4,3]):
        cut=3
        path,_=make(row,cut,'tiny')
        labels=set(row[:cut])
        expect={legal(row,cut,t,0,set(sub)) for t in TABLES for j in range(len(labels)+1)
                for sub in it.combinations(labels,j)}
        assert contents(path)==expect
    for i in range(24):
        packet,_,tab,starts,bank=plant(i)
        p=i%9
        row=packet[p]
        cut=9
        s=starts[p]
        for j,g in enumerate(row[:cut]):s=tab[2*s+(g in row[:j])]%2
        path,_=make(row,cut,'test')
        mask=legal(row,cut,tab,s,set(row[:cut]))
        assert mask in contents(path) and not mask&~sum(1<<j for j in bank)
    print('suffix checks passed',flush=True)


def run_suffix():
    check()
    packet=w539.eyes()
    data,paths={},{}
    for p in (4,5,6,2):
        path,data[p]=make(packet[p],24,p)
        print(p,data[p],flush=True)
        for q in paths:
            pair=match(paths[q],path,30,[0,1])
            data[f'{q}-{p}']=pair
            print(q,p,pair,flush=True)
            if pair[0][1]==0:return data
        paths[p]=path
    return data


if __name__=='__main__':
    data=run_suffix()
    if '4-6' in data:
        dedicated=match(BIN/'suffix_4.bin',BIN/'suffix_6.bin',27,[0,1])
        (OUT/'suffix27.json').write_text(json.dumps(dedicated)+'\n')
    (OUT/'suffix.json').write_text(json.dumps(data)+'\n')
