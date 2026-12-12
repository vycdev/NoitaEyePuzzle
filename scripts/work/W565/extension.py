"""Follow-up 1. Run from repository root with -B."""
import csv
import json
import time
from collections import defaultdict, Counter
from itertools import combinations, product
from screen import OUT, RULES, anchors, code, compile_pair, draw, legal, load, menu, n1, rng, token, windows


def build_index(wires):
    # Every window is indexed by the exact equality partition and its repeated
    # position pairs. Keep all starts, including those ending at the last cell.
    exact, by_pair, allsites = defaultdict(set), defaultdict(set), defaultdict(set)
    for panel,body in wires.items():
        for i in range(1,len(body)-7):
            seen,signature={},[]
            for j in range(i,min(i+20,len(body))):
                signature.append(seen.setdefault(body[j],len(seen)))
                size=j+1-i
                if size in (8,10,12,16,20):
                    exact[tuple(signature)].add((panel,i))
                    allsites[size].add((panel,i))
                    for k in range(size):
                        if signature[k]!=k:
                            for l in range(k):
                                if signature[l]==signature[k]:
                                    by_pair[size,l,k].add((panel,i))
    return exact,by_pair,allsites


def local(index,text):
    exact, by_pair, allsites=index
    target=token(text)
    n=len(text)
    assert n in allsites
    eq=[(i,j) for i,j in combinations(range(n),2) if target[i]==target[j]]
    simple=allsites[n].intersection(*(by_pair[n,i,j] for i,j in eq))
    return exact[code(target)],simple,eq


def count(wires,index,sites,rules,detail=False):
    memo={}
    rows={}
    for key,pair in menu(rules):
        ok,pattern,shape=compile_pair(pair)
        (a,i),(b,j)=pair
        assert ok
        if key[-1]=='1':
            continue  # all ordered panel pairs already include this assignment
        for word in (a,b):
            if word not in memo:
                memo[word]=local(index,word)
        wall,hide=memo[a],memo[b]
        counts={}
        for m,label in enumerate(('exact','weak')):
            w,h=wall[m],hide[m]
            wloc={(p,x+i) for p,x in w}
            hloc={(p,x+j) for p,x in h}
            pairs=sum(p!=q for (p,x),(q,y) in product(wloc,hloc))
            onatlas=sum((p,x) in wloc and (q,y) in hloc for p,x,q,y in sites)
            counts[label]=[len(w),len(h),pairs,onatlas]
        joint=0
        for (p,x),(q,y) in product(wall[0],hide[0]):
            if p!=q:
                seq=windows(wires,(p,x+i,q,y+j),shape)
                joint+=code(seq)==pattern
        counts['joint']=joint
        rows[key[:-2]]=counts
    if detail:
        return rows,memo
    return rows


def replay_gaps(wires,word,record,index):
    # Construct offset sets directly from equal-value positions, with no codes.
    n=len(word)
    chars=list(word)
    for k in range(1,n):
        if word[k]==word[k-1] and word[k]!=' ':
            chars[k]=word[k].lower()
    need={(i,j) for i,j in combinations(range(n),2) if chars[i]==chars[j]}
    exact,weak,constraints=record
    assert need==set(constraints)
    grouped=defaultdict(set)
    for p,s in wires.items():
        for start in range(1,len(s)-n+1):
            grouped[p,start]
        for x,y in combinations(range(1,len(s)),2):
            if s[x]==s[y]:
                for start in range(max(1,y-n+1),min(x,len(s)-n)+1):
                    grouped[p,start].add((x-start,y-start))
    assert set(grouped)==index[2][n]
    assert exact=={k for k,v in grouped.items() if v==need}
    assert weak=={k for k,v in grouped.items() if v>=need}
    singles={f'{i}-{j}':sum((i,j) in v for v in grouped.values()) for i,j in sorted(need)}
    blocks=[]
    if not weak:
        for size in range(1,len(need)+1):
            for subset in combinations(sorted(need),size):
                if not any(set(subset)<=v for v in grouped.values()):
                    assert not set.intersection(*(index[1][n,i,j] for i,j in subset))
                    blocks.append(subset)
            if blocks:
                break
    return dict(starts=len(grouped),exact=sorted(exact),weak=sorted(weak),single=singles,
                minimal=blocks,maxEqualities=max(len(v & need) for v in grouped.values()))


def audit(wires,atlas):
    reverse=anchors(atlas,True)
    wit=defaultdict(list)
    for a,x,b,y in reverse:
        for h in range(2):
            if wires[a][x+h]==wires[b][y+h]:
                wit['IS'[h]].append([a,x,b,y,wires[a][x+h]])
    assert not {tuple(w[:4]) for w in wit['I']}&{tuple(w[:4]) for w in wit['S']}
    missing=set(product(dict(menu()),reverse))
    with (OUT/'conflicts.csv').open() as f:
        for row in csv.DictReader(f):
            key=row['setting']
            pos=(row['a'],int(row['x']),row['b'],int(row['y']))
            missing.remove((key,pos))
            text,wire=[],[]
            for m,(panel,clock) in enumerate((pos[:2],pos[2:])):
                left,right=(RULES[int(key.startswith('ME-'))],RULES[2])[m^int(key[-1])]
                phrase=left+' IS '+right
                if key[-3]=='0':
                    phrase=phrase.replace(' ','')
                start=clock-phrase.index('IS')
                assert start==int(row['start'+'AB'[m]])
                text.extend(c.lower() if h and c==phrase[h-1] else c for h,c in enumerate(phrase))
                wire.extend(wires[panel][start:start+len(phrase)])
            h,g=next((j,i) for j in range(len(text)) for i in range(j)
                     if (text[i]==text[j])!=(wire[i]==wire[j]))
            order=list(dict.fromkeys(text))
            assert [int(row[k]) for k in ('g','h','tokenG','tokenH','rankG','rankH')]==[
                g,h,order.index(text[g]),order.index(text[h]),wire[g],wire[h]]
    assert not missing
    return wit


def separate_controls(wires):
    for case,(key,pair) in enumerate(list(menu())*3):
        gen=rng('split',case)
        ok,pattern,shape=compile_pair(pair)
        labels=gen.sample([k for k in range(83) if k!=wires['E1'][0]],40)
        test={}
        pos=[]
        for m,((s,h),panel) in enumerate(zip(pair,['E1','W1'])):
            start=[1,len(wires[panel])-len(s),35][case//8]
            row=list(wires[panel])
            seq=[labels[20*m+t] for t in code(token(s))]
            row[start:start+len(s)]=seq
            for z in [start-1,start+len(s)]:
                if 0<z<len(row):
                    row[z]=next(k for k in range(83) if k not in row[z-1:z+2])
            assert legal(row)
            test[panel]=tuple(row)
            pos.extend((panel,start+h))
        idx=build_index(test)
        for (s,h),(panel,pivot) in zip(pair,[pos[:2],pos[2:]]):
            assert (panel,pivot-h) in local(idx,s)[0]
        assert ok and code(windows(test,pos,shape))!=pattern


def run():
    start=time.monotonic()
    wires,atlas=load()
    separate_controls(wires)
    sites=list(anchors(atlas))
    sites+= [(b,y,a,x) for a,x,b,y in sites]
    index=build_index(wires)
    rows,memo=count(wires,index,sites,RULES,True)
    report={'observed':rows,'pivots':audit(wires,atlas),
            'local':{w:replay_gaps(wires,w,r,index) for w,r in memo.items()}}
    for arm in ['N1','text']:
        freq=defaultdict(Counter)
        for case in range(999):
            if arm=='N1':
                packet=n1(wires,case)
                data=count(packet,build_index(packet),sites,RULES)
            else:
                data=count(wires,index,sites,draw(case))
            for m in ['weak','exact']:
                for h,name in enumerate(['wall','hide','pairs','atlas']):
                    # HIDE occurs once per spacing and WALL variant, count HIDE once.
                    freq[m+name][sum(r[m][h] for k,r in data.items()
                                    if h!=1 or k.startswith('MELT'))]+=1
            freq['joint'][sum(r['joint'] for r in data.values())]+=1
        report[arm]=dict(freq)
    report['seconds']=time.monotonic()-start
    (OUT/'extension.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)


if __name__=='__main__':
    run()
