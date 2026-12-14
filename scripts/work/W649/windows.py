"""Finite two-book census of length-48 window compatibility."""
from screen import R,KEYS,WORD,OUT,books,eyes,it,json,tables,time,walk
from capacity import rng_for
import subprocess


def brute(a,b):
    return sum(all((a[i+t]==a[i+u])==(b[j+t]==b[j+u]) for t in range(48) for u in range(t))
               for i in range(len(a)-47) for j in range(len(b)-47))


def main():
    start=time.perf_counter()
    rng=rng_for('windows')
    samples=[ps for lang,ps in books()]
    tests=[]
    for i in range(120):
        n=rng.randrange(1,84)
        a=[rng.randrange(n) for _ in range(48+i%7)]
        b=[rng.randrange(n) for _ in range(50+i%13)]
        if i%2==0:
            b[1:49]=a[:48]
        tests.append((a,b,brute(a,b)))
    for i,k in enumerate(KEYS):
        enc=tables(k)[0]
        for j in [0,11,22]:
            src=samples[i%2][i][:70]
            wire=[enc[t+i%10][x] for t,x in enumerate(src)]
            rename=rng.sample(R,83)
            eye=[rename[x] for x in wire[j:j+48]]
            assert brute(eye,wire)>0
            tests.append((eye,wire,brute(eye,wire)))
            corrupted=eye[:]
            corrupted[1]=eye[0] if eye[0]!=eye[1] else (eye[1]+1)%83
            assert brute(corrupted,wire[j:j+48])==0
            tests.append((corrupted,wire[j:j+48],0))
    packet,_,_=eyes()
    data=[len(tests)]
    for a,b,n in tests:
        data.extend([len(a),*a,len(b),*b,n])
    for row in packet+samples[0]+samples[1]:
        data.extend([len(row),*row])
    for k in KEYS:
        enc=tables(k)[0]
        word=WORD[::1 if k[0]=='F' else -1]
        masks=[f'{ord(c)-64:05b}'[::1 if k[1]=='P' else -1] for c in word]
        adds=[int(mask,2) if k[1]=='V' else ord(c)-64 for c,mask in zip(word,masks)]
        data.extend(it.chain.from_iterable(enc[:10]))
        data.extend([(enc[10][0]-enc[0][0])%83,int(k[-1]=='S'),*adds])
        data.extend(walk(x,mask,k[2]) for mask in masks for x in R)
    proc=subprocess.run(['generated/work_W649/windows'],text=True,check=True,
                        timeout=900,input=' '.join(map(str,data)),stdout=subprocess.PIPE)
    counts={}
    for line in proc.stdout.splitlines():
        i,j,n,hits=map(int,line.split())
        assert n==10*sum(len(p)-47 for p in samples[j])
        counts[KEYS[i]+['EN','FI'][j]]=[n,hits]
    assert len(counts)==48
    n_eye=sum(len(row)-47 for row in packet)
    total=sum(n for n,v in counts.values())*n_eye
    elapsed=time.perf_counter()-start
    print(len(tests),n_eye,total,sum(h for n,h in counts.values()),elapsed)
    (OUT/'windows.json').write_text(json.dumps(dict(bounds=counts,total=total,seconds=elapsed))+'\n')

if __name__=='__main__':
    main()
