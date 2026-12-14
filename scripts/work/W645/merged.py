"""Remove interword boundaries, auditing every newly joined vowel group."""
from prepare import *
from replay import source

def main():
    sections=book()
    independent=list(source())
    rows=[]
    joined=Counter()
    for words,alt in zip(sections,independent):
        groups=re.findall('['+V+']+',''.join(w for w,_ in words))
        pieces=[]
        prev=''
        for w in alt:
            parts=[''.join(g) for vowel,g in groupby(w,lambda c:c in V) if vowel]
            if prev and prev[-1] in V and w[0] in V:
                joined[prev[-1]+w[0]]+=1
                pieces[-1]+=parts.pop(0)
            pieces.extend(parts)
            prev=w
        assert pieces==groups
        rows.append(groups)
    assert len(rows)==50
    counts=Counter(len(s) for row in rows for s in row)
    assert sum(counts.values())+sum(joined.values())==176235
    assert sum(k*v for k,v in counts.items())==215147
    print(counts)
    text=(TMP/'tapes').read_text().split('-1 -1\n')
    assert len(text)==2
    with (TMP/'merged').open('w') as f:
        f.write(text[0]+'-1 -1\n')
        write(f,rows,read_eyes())
    (OUT/'merged.json').write_text(json.dumps(dict(lengths=counts,joins=joined),indent=1)+'\n')

if __name__=='__main__':
    main()
