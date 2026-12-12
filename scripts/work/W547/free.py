from base import *
from time import perf_counter
from itertools import product
import subprocess

def joined():
    result={}
    for item in reversed(json.loads(Path('data/reference_texts/kalevala_manifest.json').read_text())):
        l=item['language'][:2].upper()
        runs=[]
        for line in Path(item['path']).read_text('utf-8-sig').splitlines():
            s=line.strip()
            if runs and (s=='EPILOGUE' or s.startswith('*** END OF')):break
            if re.fullmatch('RUNE [IVXL]+[.]' if l=='EN' else r'\w+ runo',s):
                runs.append([])
                title=l=='EN'
            elif s and runs:
                if title:title=False
                elif s not in ('BOOK II','* * *'):
                    s=unicodedata.normalize('NFC',s).upper()
                    s=re.sub(r"(?<=[^\W\d_])[-'’‘‐‑](?=[^\W\d_])","",s)
                    runs[-1].append(re.findall(r'[^\W\d_]+',s))
        result[l]=runs
    return result

def main():
    start=perf_counter()
    _,y,windows=inputs()
    a,b=books(),joined()
    rows=[]
    with (D/'free.in').open('w') as f:
        for x in y:print(len(x),*x,file=f)
        print(len(windows),file=f)
        for p,j,lo,shape,scopes in windows:print(p,lo,sum(shape),file=f)
        for l in LANG:
            for run1,run2 in zip(a[l],b[l]):
                assert len(run1)==len(run2)
                for x,z in zip(run1,run2):
                    assert ''.join(x)==''.join(z) and len(x)>=len(z)
            for join,rev,k in product([0,1],[0,1],[1,2]):
                ids={}
                total=0
                for run in (a,b)[join][l]:
                    tokens=codes((w for line in run for w in line[::1-2*rev]),k)
                    values=[ids.setdefault(t,len(ids)) for t in tokens]
                    print(len(values),*values,file=f)
                    total+=len(values)
                rows.append(dict(lang=l,join=join,rev=rev,k=k,total=total))
    with (D/'free.in').open() as f:
        out=subprocess.check_output([D/'free'],stdin=f,text=True)
    for row,line in zip(rows,out.splitlines()):
        v=list(map(int,line.split()))
        assert len(v)==16+25*4
        row.update(alignments=v[0],maxima=[v[j:j+5] for j in (1,6,11)],
                   triples=[v[j:j+4] for j in range(16,len(v),4)])
        print(*list(row.values())[:6],[a[0] for a in row['maxima']],
              [sum(t[i] for t in row['triples']) for i in range(4)])
    assert len(out.splitlines())==16
    save('free.json',dict(rows=rows,seconds=perf_counter()-start,
         bulk={s:receipt(D/s) for s in ['free.in','free.bin']}))
if __name__=='__main__':main()
