"""Re-use only verified width-free window exclusions. No fitted deck search."""
from check import *
from literal import ROOT
from windows import line


def slices(data):
    out=[]
    for p,msg in enumerate(data):
        for i in sorted(set(range(3,len(msg)-43,8))|{len(msg)-44}):
            out.append((p,i,msg[i:i+44]))
    return out


def windows():
    check_deal()
    ref=json.loads((ROOT/'results/work/W671/deck.json').read_text())
    W=slices(eyes())
    B=list(range(83));lines=[]
    for k,j in enumerate(ref['j'],1):
        i=83-k
        B[i],B[j]=B[j],B[i]
        if k<9:continue
        assert B==load.deck(k)[0] and B[74:]==ref['c0_by_id']
        lines.append(line(B,[item[2] for item in W]))
    assert len(lines)==74 and len(W)==89
    rows,t=run('windows',lines)
    results=dict(times=t,offsets=[x[:2] for x in W],rows=[])
    for k,row in enumerate(rows,9):
        results['rows'].append([k,[r[0] for r in row[:-1]],row[-1]])
    (OUT/'stops.json').write_text(json.dumps(results)+'\n')
    print(t,'max nodes',max(max(r[-1][0],r[-1][2]) for r in rows),flush=True)


if __name__=='__main__':windows()
