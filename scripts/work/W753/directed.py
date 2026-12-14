"""Directed phase-separation lower bound. Counts only."""
import itertools as it
import json
from collections import Counter
import subprocess
import random
import time
from functools import lru_cache

import frames as F
import floor as D


def tests():
    # Tiny direct. Nonempty words, terminal or unfinished, with one
    # letter value and a space. 0 + phase digit is the separator.
    for gap in (1,2,3):
        allowed=set()
        for letter in (1,2):
            for digits in it.product(range(3),repeat=gap+2):
                menus=[]
                for phase in (0,gap):
                    choices=set()
                    for text in ((1,1,0),(1,0,1)):
                        choices.add(bytes((letter*x+digits[phase+text[:t].count(0)])%3
                                          for t,x in enumerate(text)))
                    menus.append(choices)
                allowed.update(it.product(*menus))
        for packet in it.product(map(bytes,it.product(range(3),repeat=3)),repeat=2):
            yield packet,3,2,2,gap,int(packet in allowed)
    rng=random.Random(753)
    for i,book in enumerate(F.BOOKS):
        a=F.K.ALPHA[i]
        source=F.K.normalize_text(book.read_text(),a)
        for gap in (1,2,3):
            for rep in range(4):
                x=dict(zip(a,rng.sample(range(82),len(a))))
                b=rng.sample(range(82),75)
                packet=[]
                for delay in (0,gap):
                    pos=source.index(" ",rng.randrange(len(source)-150))+1
                    text=source[pos:pos+rng.randint(80,129)]
                    if delay==0:
                        text=text[:text.rindex(" ")+1]
                    packet.append(bytes((x[ch]+b[delay+text[:u].count(" ")])%82 for u,ch in enumerate(text)))
                yield packet,82,len(a),32,gap,1


def open_pair(mode="gap"):
    return [subprocess.Popen([F.BULK/"phases",str(route),mode],text=True,stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE) for route in [0,1]]


def run(pair,block):
    lines=[]
    for rows,n,a,k,gap,_ in block:
        lines.append(f"{n} {a} {k} 2 {gap}")
        lines.extend(" ".join(map(str,[len(row),*row])) for row in rows)
    msg="\n".join(lines)+"\n"
    for proc in pair:
        proc.stdin.write(msg)
        proc.stdin.flush()
    out=[]
    for _ in block:
        rec=[]
        for proc in pair:
            ok,nodes,clock=proc.stdout.readline().split()
            rec.append([int(ok),int(nodes),float(clock)])
        assert min(r[0] for r in rec)<0 or rec[0][0]==rec[1][0]
        out.append([min(r[0] for r in rec),rec[0][1],rec[1][1]])
    return out,[v[2] for v in rec]


def close(pair):
    for proc in pair:
        proc.stdin.close()
        assert proc.wait()==0


def tour(matrix):
    @lru_cache(None)
    def value(i,left):
        if not left:
            return matrix[i][0]
        return min(matrix[i][j]+value(j,left^(1<<j)) for j in range(1,9) if left>>j&1)
    best=value(0,510)
    direct=min(sum(matrix[i][j] for i,j in zip((0,)+seq,seq+(0,)))
               for seq in it.permutations(range(1,9)))
    assert best==direct
    return best


if __name__=="__main__":
    start=time.process_time()
    pk=D.packets()
    proof=json.loads((F.OUT/"fork.json").read_bytes())["bounds"]
    assert all(v==9 for data in proof.values() for v in data.values())
    worker=open_pair()
    samples=list(tests())
    checks=[]
    for i in range(0,len(samples),48):
        block=samples[i:i+48]
        obs,ct=run(worker,block)
        for sample,r in zip(block,obs):
            assert sample[-1]==r[0],(sample,r)
        checks+=obs
    print(len(checks),ct,flush=True)
    links=list(it.permutations(range(9),2))
    bounds={a:{name:[1]*72 for name in pk} for a in (37,30,27)}
    log=[]
    stop=False
    for gap in range(1,4):
        for name,rows in pk.items():
            previous={}
            for a in bounds:
                todo=[]
                for j,(i,h) in enumerate(links):
                    if bounds[a][name][j]!=gap:
                        continue
                    if previous.get(j)==0:
                        bounds[a][name][j]=gap+1
                    else:
                        todo.append(j)
                if not todo:
                    continue
                work=[([rows[i],rows[h]],82,a,32,gap,None) for i,h in (links[j] for j in todo)]
                result,times=run(worker,work)
                for j,item in zip(todo,result):
                    previous[j]=item[0]
                    if item[0]==0:
                        bounds[a][name][j]=gap+1
                log.append([gap,name,a,todo,result,times])
                print(gap,name,a,len(todo),Counter(r[0] for r in result),times,flush=True)
                if max(times)>1420:
                    stop=True
                    break
            if stop:
                break
        if stop:
            break
    close(worker)
    tours={}
    for a,data in bounds.items():
        tours[a]={}
        for name,values in data.items():
            matrix=[[0]*9 for _ in range(9)]
            for (i,j),v in zip(links,values):
                matrix[i][j]=v
            tours[a][name]=tour(matrix)
        print(a,Counter(tours[a].values()),flush=True)
    F.save("directed.json",dict(tiny=len(checks)-24,plants=24,controls=ct,log=log,
                                 bounds=bounds,tours=tours,stopped=stop,python_cpu=time.process_time()-start))
