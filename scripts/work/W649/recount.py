"""Third route for the full reading and matched controls."""
from screen import (ALPHABET, KEYS, LENGTHS, NAMES, OUT, Path, draw, eyes, evaluate,
                    json, tables, time)
from collections import Counter


def anchors(packet):
    a=json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
    assert len(a['rows'])==18
    keep=[set(range(23)) for row in packet]
    for pair in a['rows']:
        sides=[]
        for name,(u,v) in zip(pair['bodies'],pair['coordinates']):
            i=NAMES.index(name)
            assert 24<=u<v<=LENGTHS[i]
            keep[i].update(range(u-1,v-1))
            sides.append(packet[i][u-1:v-1])
        assert sorted(set(zip(*sides)))==list(map(tuple,pair['forward_map']))
    assert sum(map(len,keep))==363+9*23
    return keep


def build(key):
    # Each input basis vector has one final destination before cycle walking.
    values=[2,1,3,11,7,18,15,21,14,4]
    if key[0]=='B':
        values.reverse()
    total=0
    cols=[]
    for t in range(max(LENGTHS)-1):
        m=values[t%len(values)]
        indices=list(range(7))
        if key[1]!='P':
            m=int(f'{m:05b}'[::-1],2)
        for j,c in enumerate(f'{m:05b}'):
            if c=='1':
                indices[j:j+3]=indices[j:j+3][::-1]
        if key[2]=='M':
            indices=[6-x for x in indices[::-1]]
        basis=[2**indices.index(i) for i in range(7)]
        perm=[sum(weight for bit,weight in enumerate(basis) if u & (1<<bit))
              for u in range(128)]
        total+=m if key[1]=='V' else values[t%10]
        inv=[None]*83
        for i,x in enumerate(perm[:83]):
            while x>=83:
                x=perm[x]
            inv[(x+total)%83]=ALPHABET[i]
        cols.append(inv)
        if key[-1]=='C':
            total=0
    return cols


def replay(packet,cols):
    lines=[''.join(col[x] for col,x in zip(cols,row)) for row in packet]
    longest=0
    for line in lines:
        cuts=[-1]+[i for i,c in enumerate(line) if c not in ALPHABET[:30]+'abcdefghijklmno']+[len(line)]
        longest=max(longest,max(b-a-1 for a,b in zip(cuts,cuts[1:])))
    return longest,lines


def main():
    start=time.perf_counter()
    orig=json.loads((OUT/'screen.json').read_text())
    packet,head,_=eyes()
    fixed=anchors(packet)
    columns={k:build(k) for k in KEYS}
    tabs={k:tables(k) for k in KEYS}
    upper=[]
    for k,obj in zip(KEYS,orig['actual']):
        n,lines=replay(packet,columns[k])
        assert (n,lines)==(obj['best'][0],obj['lines'])
        upper.append(sum(c in ALPHABET[:30] for c in ''.join(lines)))
    for arm in ['N','M']:
        maxima=[]
        highest=0
        for i in range(1,200):
            fake=draw(packet,head,i,arm,fixed if arm=='M' else None)
            if arm=='M':
                assert all(row[t]==copy[t] for row,copy,mask in zip(packet,fake,fixed) for t in mask)
            peak=0
            for k,cols in columns.items():
                n,lines=replay(fake,cols)
                if arm=='M':
                    check=evaluate(fake,k,tabs[k])
                    assert check['best'][0]==n and lines==check['lines']
                peak=max(n,peak)
                if n>highest:
                    highest=n
                    control=dict(key=k,lines=lines,rep=i)
            maxima.append(peak)
        if arm=='N':
            assert maxima==orig['maxima']
            assert all(orig['control'][k]==v for k,v in control.items())
        print(arm,Counter(maxima),sum(x>=18 for x in maxima),control['key'],control['rep'])
    result=dict(upper=upper,fixed=list(map(len,fixed)),maxima=maxima,control=control,
                seconds=time.perf_counter()-start)
    print(min(upper),max(upper),result['seconds'],*control['lines'],sep='\n')
    (OUT/'recount.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')

if __name__=='__main__':
    main()
