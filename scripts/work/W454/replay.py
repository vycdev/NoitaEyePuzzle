"""Alternative coordinate and prediction route."""
import csv
import json
from itertools import combinations
from pathlib import Path


def reconstruct():
    root=Path(__file__).resolve().parents[3]/'data/derived'
    msg=json.loads((root/'messages.json').read_text())['messages']
    with (root/'trigrams.csv').open() as f:
        rows=list(csv.DictReader(f))
    out=[]
    for name,m in sorted(msg.items(), key=lambda item:(item[1]['ordinal'],item[1]['side'])):
        b={}
        for g in sorted(m['glyphs'],key=lambda t:(t['row'],t['x2'])):
            r=g['row']
            c=len([1 for rr,_ in b if rr==r])
            assert g['x2']==2*c+r%2
            b[r,c]=g['orientation']
        assert b=={(i,j):v for i,line in enumerate(m['rows']) for j,v in enumerate(line)}
        via_csv={}
        for i,t in enumerate(row for row in rows if row['message']==name):
            assert int(t['index'])==i
            r=2*int(t['row_pair'])
            c=sum(rr==r for rr,_ in via_csv)
            if t['type']=='up':
                coords=[(r,c),(r,c+1),(r+1,c)]
            else:
                coords=[(r+1,c),(r+1,c-1),(r,c)]
            assert int(t['digits_base5'],5)==int(t['value'])
            via_csv.update(zip(coords,map(int,t['digits_base5'])))
        assert b==via_csv
        out.append(b)
    assert len(rows)*3==sum(map(len,out))
    return out


def check(boards,outputs,stats):
    sites=sorted(p for p in boards[0] if all(p in panel for panel in boards))
    totals=[]
    for west in combinations(range(9),4):
        east=tuple(sorted(set(range(9))-set(west)))
        score=0
        for i,panel in enumerate(boards):
            own,opp=(west,east) if i in west else (east,west)
            row=[]
            for p in sites:
                left={boards[j][p] for j in own if j!=i}
                right={boards[j][p] for j in opp}
                if left.intersection(right):
                    row.append('.')
                elif panel[p] in right:
                    score-=1
                    row.append('-')
                elif panel[p] in left:
                    score+=1
                    row.append('+')
                else:
                    row.append('?')
            assert ''.join(row)==outputs[east][i]
        totals.append(score)
        if west==(1,3,5,7):
            assert score==stats['score']
    assert len(totals)==126 and sorted(totals,reverse=True).index(stats['score'])+stats['ties']==stats['rank']
