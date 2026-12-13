"""Generate line tokens, validating against the primary normalized streams.
Reference masks from explicit segmentations, plus endpoint extensions."""
from prepare610 import *
import struct,itertools

def chunks(row,limited):
    en=row['language']=='English'
    raw=Path(row['path']).read_text(encoding='utf-8-sig')
    raw=raw.split('\nEPILOGUE\n' if en else '\n*** END OF THE PROJECT GUTENBERG')[0]
    sections=re.split(r'^RUNE [IVXL]+\.[ \t]*$' if en else r'^ {2,4}[A-ZÄÖÅ][a-zäöå]+ runo[ \t]*$',raw,flags=re.M)[1:]
    assert len(sections)==50
    for s in sections:
        if en:s=s.lstrip().split('\n',1)[1]
        run=[]
        for line in s.splitlines():
            line=unicodedata.normalize('NFC',line).upper()
            if limited:
                line=''.join(c for c in line if not c.isalpha() or c in ('ABCDEFGHIJKLMNOPQRSTUVWXYZ' if en else 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'))
            token=[re.findall(r'[^\W\d_]+',part) for part in line.split()]
            if any(token):run.append([t for t in token if t])
        yield run

def options(parts,join):
    if not join:yield parts;return
    for split in itertools.product((0,1),repeat=len(parts)-1):
        a=[parts[0]]
        for cut,w in zip(split,parts[1:]):
            if cut:a.append(w)
            else:a[-1]+=w
        yield a

def reference(line,join):
    masks=[];left=[];right=[]
    for parts in line:
        width=sum(map(len,parts))
        a=[0]*width;b=a.copy();c=a.copy()
        for segmentation in options(parts,join):
            i=0
            for w in segmentation:
                for j,(u,v) in enumerate(zip(w,reversed(w))):
                    a[i]|=(1<<(ord(u)-65))|(1<<(ord(v)-65))
                    b[i]=max(b[i],j)
                    c[i]=max(c[i],len(w)-1-j)
                    i+=1
        masks+=a;left+=b;right+=c
    return masks,left,right

def main():
    info=json.loads((O/'inputs.json').read_text())
    manifest=list(reversed(json.loads(Path('data/reference_texts/kalevala_manifest.json').read_text())))
    with (D/'tokens').open('w') as f,(D/'bounds').open('wb') as ref:
        for limited in (False,True):
            for row,(lang,runs) in zip(manifest,books()):
                a=info[lang]['alpha']
                chart=str.maketrans(a,''.join(chr(65+i) for i in range(len(a))))
                n=joins=0
                for run,base in zip(chunks(row,limited),runs):
                    letters=''.join(w for line in run for t in line for w in t)
                    expected=flat(base)
                    if limited:expected=''.join(c for c in expected if c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ')
                    assert letters==expected
                    n+=len(letters)
                    print(len(run),file=f)
                    for line in run:
                        line=[[w.translate(chart) for w in t] for t in line]
                        joins+=sum(len(t)-1 for t in line)
                        print(' '.join('_'.join(t) for t in line),file=f)
                        for join in (False,True):
                            m,l,r=reference(line,join)
                            for reverse in (False,True):
                                ref.write(b''.join(struct.pack('<IBB',
                                    x|m[-i-1] if reverse else x,
                                    max(l[i],r[-i-1]) if reverse else l[i],
                                    max(r[i],l[-i-1]) if reverse else r[i])
                                    for i,x in enumerate(m)))
                print('limited',limited,lang,n,joins)
if __name__=='__main__':main()
