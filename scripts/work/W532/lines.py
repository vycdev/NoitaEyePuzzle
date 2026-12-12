import re, json, unicodedata
from pathlib import Path
from prepare import D,O,books,write,steps,legal

counts={}
controls=json.loads((O/'inputs.json').read_text())['controls']
plants=(D/'plants').read_text().splitlines()
with (D/'lines').open('w') as f,(D/'lineplants').open('w') as g:
    for lang,runs in books():
        path='english_pg5186' if lang=='EN' else 'finnish_pg7000'
        text=unicodedata.normalize('NFC',Path(f'data/reference_texts/kalevala_{path}.txt').read_text('utf-8-sig'))
        text=text.split('THE END' if lang=='EN' else '*** END OF')[0]
        parts=re.split(r'(?m)^(?:RUNE [IVXL]+\.| +\w+ runo) *$',text)[1:]
        assert len(parts)==50
        ids=[]
        lengths=[]
        for i,part in enumerate(parts):
            lines=[s.strip() for s in part.splitlines() if s.strip() and s.strip()!='BOOK II']
            if lang=='EN': lines=lines[1:]
            lines=[''.join(x for x in s.upper() if x.isalpha()) for s in lines]
            lines=[s for s in lines if s]
            assert ''.join(lines)==runs[i]
            ids.append([j for j,s in enumerate(lines) for c in s])
            lengths.extend(map(len,lines))
            write(f,ids[-1])
        counts[lang]=dict(lines=len(lengths),shortest=min(lengths),longest=max(lengths))
        for case,row in enumerate(controls):
            if row['lang']!=lang:continue
            r,s,n=row['runo']-1,row['start'],row['n']
            t,m=row['t'],row['m']
            x=runs[r][s:s+n]
            q=ids[r][s:s+n]
            y=list(map(int,plants[9*case+2].split()))
            h=0
            seen={}
            found=False
            for j,c in enumerate(x):
                tag=(q[j],h%m,c)
                if tag in seen:
                    z=y.copy()
                    z[j]=next(v for v in range(83) if v not in y)
                    assert legal(z,66) and y[seen[tag]]==y[j]
                    found=True
                    break
                seen[tag]=j
                h+=steps(c,t)
            if not found:
                # Create a within-line false sign equality instead.
                h=0
                state=[]
                for j,c in enumerate(x):
                    state.append((q[j],h%m))
                    h+=steps(c,t)
                for j in range(1,n):
                    for i in range(j):
                        if state[i]!=state[j] or x[i]==x[j]:continue
                        z=y.copy()
                        z[j]=y[i]
                        if legal(z,66):found=True;break
                    if found:break
            assert found
            write(g,[lang,r,s,n,t,m,*y,*z])
(O/'lines.json').write_text(json.dumps(counts,indent=2)+'\n')
