import os,sys,hashlib,unicodedata,re,subprocess,csv,json,time,itertools
from pathlib import Path
sys.path.insert(0,'scripts/work/W532')
import prepare as base

B=Path('generated/work_W618')
O=Path('results/work/W618')
legacy=os.environ.get('W618_BOUNDARY','W372')=='W532'
if legacy: O=O/'w532'
else: B=B/'w372'
V='AEIOUYÄÖÅ'
laws=['VC','VCr','CV','CVr','plain']
def books():
    out=[]
    for lang,runs in base.books():
        title='english_pg5186' if lang=='EN' else 'finnish_pg7000'
        path=Path(f'data/reference_texts/kalevala_{title}.txt')
        text=unicodedata.normalize('NFC',path.read_text('utf-8-sig'))
        stop=('THE END' if legacy else '\nEPILOGUE\n') if lang=='EN' else '*** END OF THE PROJECT GUTENBERG'
        text=text.split(stop)[0]
        pat=r'(?m)^RUNE [IVXL]+\.[ \t]*$' if lang=='EN' else r'(?m)^ {2,4}[A-ZÄÖÅ][a-zäöå]+ runo[ \t]*$'
        parts=re.split(pat,text)[1:]
        assert len(parts)==50
        walk=[]
        for line in text.splitlines():
            z=line.strip()
            if not z:continue
            if (lang=='EN' and z.startswith('RUNE ') and z.endswith('.') and set(z[5:-1])<=set('IVXL')) or (
                lang=='FI' and z.endswith(' runo') and len(z.split())==2 and z.split()[0].istitle()):
                walk.append([]);skip=lang=='EN'
            elif walk and not (legacy and z=='BOOK II'):
                if skip:skip=False
                else:
                    word=''.join(re.findall(r'[^\W\d_]',z.upper()))
                    if word:walk[-1].append(word)
        assert len(walk)==50
        for i,(part,run) in enumerate(zip(parts,runs)):
            lines=[s.strip() for s in part.splitlines() if s.strip() and not (legacy and s.strip()=='BOOK II')]
            if lang=='EN': lines=lines[1:]
            lines=[''.join(x for x in s.upper() if x.isalpha()) for s in lines]
            lines=list(filter(bool,lines))
            assert lines==walk[i]
            joined=''.join(lines)
            if legacy or lang=='FI' or i not in (23,49):assert joined==run
            elif i==23:assert joined==run+'BOOKII'
            else:assert run.startswith(joined+'EPILOGUE')
            out.append(lines)
    return out

def indices(s,law):
    if law==4: return list(range(len(s)))
    a=[i for i,c in enumerate(s) if (c in V)==(law<2)]
    b=[i for i in range(len(s)) if i not in a]
    return a+(b[::-1] if law%2 else b)

def stream(lines,law):
    return ''.join(s[i] for s in lines for i in indices(s,law))

def tokens(s):
    return [(v,i%2) for v,g in itertools.groupby(s) for i,_ in enumerate(g)]

def first(seq):
    seen={}
    return [seen.setdefault(v,i) for i,v in enumerate(seq)]

def pairs(x,y):
    a,b=first(x),first(y)
    for i in range(len(y)):
        for j in range(i):
            if (x[i]==x[j])!=(y[i]==y[j]):
                assert a[:i]==b[:i] and a[i]!=b[i]
                return i,j
    assert a==b
    return len(y),None

def main():
    start=time.monotonic()
    runs=books()
    chart,queries=base.eyes()
    letters=sorted(set(''.join(''.join(r) for r in runs)))
    meta=dict(letters=''.join(letters),books=[],plants=[],panels=base.names,lengths=base.lens)
    for block in (runs[:50],runs[50:]):
        meta['books'].append(dict(lines=sum(map(len,block)),letters=sum(len(s) for r in block for s in r)))
    expected=[]
    with (B/'cases').open('w') as f:
        def row(x): print(len(x),*x,file=f)
        row([int(c in V) for c in letters])
        for q in queries: row(q)
        print(48,file=f)
        for i in range(24):
            r=50*(i//12)+i%12
            law=(i//3)%4
            x=tokens(stream(runs[r],law))
            m=base.lens[i%9]
            s=[0,(len(x)-m)//2,len(x)-m][i%3]
            y=first(x[s:s+m])
            y=[sorted(set(y)).index(v) for v in y]
            j=max(j for j in range(m) if y[j] in y[:j])
            bad=y.copy();bad[j]=max(y)+1
            for q,k in [(y,m),(bad,j)]:
                assert pairs(x[s:s+m],q)[0]==k
                row([2*letters.index(v)+flag for v,flag in x]);row(q);print(s,file=f)
                expected.append(k)
            meta['plants'].append([r+1,law,s,m,j])
        for run in runs:
            print(len(run),file=f)
            for s in run:row(list(map(letters.index,s)))
        for i in range(1,100):
            h=hashlib.sha256(f'W618|rails|{i}'.encode()).digest()
            print(*(int.from_bytes(h[j:j+8],'big') for j in range(0,32,8)),file=f)
    t=time.monotonic()
    with (B/'cases').open() as f,(B/'raw').open('w') as g:
        subprocess.run([B/'scan'],stdin=f,stdout=g,check=True)
    meta['scan_seconds']=time.monotonic()-t
    rows=[list(map(int,s.split())) for s in (B/'raw').read_text().splitlines()]
    assert [a for a, in rows[:48]]==expected
    rows=rows[48:]
    assert len(rows)==90+99*72
    with (O/'scan.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('rep lang law panel windows hits prefix ties runo start'.split())
        for rep,l,a,p,*data in rows:
            w.writerow([rep,['EN','FI'][l],laws[a],base.names[p],*data])
    meta['seconds']=time.monotonic()-start
    (O/'inputs.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(meta)
if __name__=='__main__':main()
