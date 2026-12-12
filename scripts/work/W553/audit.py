"""Audit compact receipts against generated intermediate lists before cleanup."""
import hashlib
import json
from pathlib import Path
from collections import Counter
import bisect
import mmap
import math
from main import OUT, pop, w539
from memory import BIN


def load(name):
    return json.loads((OUT/(name+'.json')).read_text())


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for buf in iter(lambda:f.read(1024**2),b''):h.update(buf)
    return dict(bytes=path.stat().st_size,sha256=h.hexdigest())


class SortedMasks:
    def __init__(self,path):
        with path.open('rb') as f:self.data=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
    def __len__(self):return len(self.data)//16
    def __getitem__(self,i):
        if i>=len(self):raise IndexError
        return int.from_bytes(self.data[i*16:i*16+16],'little')
    def has(self,x):
        j=bisect.bisect_left(self,x)
        return j<len(self) and self[j]==x


def audit():
    packet=w539.eyes()
    cert=load('eyes')['best']['complete']
    records=[]
    for p,(row,state) in enumerate(zip(packet,cert['starts'])):
        word=''
        for t,g in enumerate(row):
            a=cert['table'][2*state+(g in row[:t])]
            word+='FB'[a//2]
            state=a%2
        records.extend((l,h,p,t,a) for l,h,_,t,a in w539.piles([row],word))
    sol=cert['solution']
    sol['witnesses']=list(map(tuple,sol['witnesses']))
    w539.verify(records,sol)
    assert sol['complete']==59
    hist=Counter()
    for a,b,c in load('eyes')['histogram']:hist[str(a)]+=c
    assert dict(hist)==load('spans')['return_hist']
    assert len(records)==1027 and sum(r[-1]>=0 for r in records)==469
    files={}
    for pattern in ['masks_*.txt','six_?_0.bin','upto6_?.bin','fault_?_?.bin','suffix_?.bin','union_?_?.bin']:
        for path in sorted(BIN.glob(pattern)):files[path.name]=digest(path)
    sizes=[]
    for p in (4,5):
        path=BIN/f'six_{p}_0.bin'
        assert files[path.name]['sha256']==load(f'six_{p}')[0]['sha256']==load(f'six_{p}')[1]['sha256']
        seen=SortedMasks(path)
        small={int(s.split()[0]) for j in range(1,6)
               for s in (BIN/f'masks_{p}_{j}.txt').read_text().splitlines()}
        sizes.append(len(seen)+sum(not seen.has(x) for x in small))
        seen.data.close()
    assert math.prod(sizes)==load('pairs')['checks'][0][0]
    for p,items in load('fault')['panels'].items():
        for j,r in enumerate(items['records']):
            assert files[f'fault_{p}_{j}.bin']['sha256']==r['sha256']
    suffix=load('suffix')
    for key,value in suffix.items():
        if '-' not in key:
            assert files[f'suffix_{key}.bin']['sha256']==value[0]['sha256']==value[1]['sha256']
        elif value[0][0]==-1:
            for j in (0,1):
                a,b,cost=load('witness_'+key.replace('-','_')+'_'+str(j))
                x=0
                for p,(hi,lo) in zip(key.split('-'),[a,b]):
                    seen=SortedMasks(BIN/f'suffix_{p}.bin')
                    y=(hi<<64)|lo
                    assert seen.has(y)
                    seen.data.close()
                    x|=y
                assert pop(x)==cost<=(27 if key=="4-5" else 30)
    runs=[load('unions_'+str(i)) for i in range(2)]
    assert len(runs[0])==len(runs[1])
    for p,r,s in zip([6,2,5],*runs):
        assert r['counts'][:4]==s['counts'][:4] and r['distinct']==s['distinct']
        assert r['sha256']==s['sha256']==files[f'union_0_{p}.bin']['sha256']==files[f'union_1_{p}.bin']['sha256']
    assert load('suffix27')[0][1]==load('suffix27')[1][1]==suffix['4-6'][0][2]==0
    last=list(SortedMasks(BIN/'union_0_2.bin'))
    assert len(last)==2
    triples=[[j for j in range(83) if x>>j&1] for x in last]
    assert len(triples[0])==len(triples[1])==30
    assert triples[0]==sorted(82-j for j in triples[1])
    (OUT/'audit.json').write_text(json.dumps(dict(six_union_sizes=sizes,triples=triples,bulk=files),indent=2)+'\n')
    sizes_out=[p.stat().st_size for p in OUT.iterdir()]
    assert max(sizes_out)<2**20 and sum(sizes_out)<5*2**20
    print(sizes,len(sizes_out),max(sizes_out),sum(sizes_out))


if __name__=='__main__':audit()
