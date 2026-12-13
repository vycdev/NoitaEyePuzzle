from damage import *
import subprocess

start=time.monotonic()
data=json.loads((OUT/'damage.json').read_text())
for lang,book in audit_books().items():
    args=[str(x) for a in MENU for n in SIZES for pair in rebuild(n,a) for x in pair]
    args.extend(b.hex() for b in book.values())
    expected=[]
    for mode in ('len','sum'):
        key=mode,1,0
        for i,b in book.items():
            g=rng('damage-'+lang+'-'+mode,i)
            windows=[]
            for n in SIZES:
                j=g.randrange(len(b)-n+1)
                windows.append(b[j:j+n])
            marks=[[(g.random(),g.choice(MARKS)) for _ in row] for row in windows]
            for f,summary in zip(FRACTIONS,data[lang+mode][i-1]):
                args.append(str(i))
                expected.append((MENU.index(key),summary))
                for row,noise in zip(windows,marks):
                    src=bytes(y if u<f else x for x,(u,y) in zip(row,noise))
                    w=bytearray(len(src))
                    offsets=[0]*len(src)
                    for x,(j,k) in zip(src,rebuild(len(src),key)):
                        w[j]=(x+k)%83
                        offsets[j]=k
                    for j,k in enumerate(offsets):
                        if w[j]==(w[j-1] if j else 66):
                            c=(w[j]-k)%83
                            palette=MARKS if c>=30 else range(26 if lang=='EN' else 29)
                            w[j]=(k+palette[(palette.index(c)+1)%len(palette)])%83
                    assert legal(list(w))
                    args.append(w.hex())
    out=subprocess.check_output([BULK/'count6'],input=' '.join(args),text=True)
    assert len(out.splitlines())==len(expected)
    for (idx,summary),line in zip(expected,out.splitlines()):
        nums=list(map(int,line.split()))
        l,k=nums[::2],nums[1::2]
        assert len(l)==len(k)==60
        ls=[j for j,x in enumerate(l) if x==max(l)]
        ks=[j for j,x in enumerate(k) if x==max(k)]
        assert summary[:3]==[int(all(j%30==0 for j in ls)),int(ls==[idx]),int(ks==[idx])]
        assert hashlib.sha256(b''.join(bytes([x])+y.to_bytes(2,'little') for x,y in zip(l,k))).hexdigest()==summary[-1]
    print(lang,len(expected),time.monotonic()-start)
