"""Whole-panel quotation error bounds. Run separately for EN and FI."""
from collections import Counter
import subprocess
import sys
from capacity import rng_for
from screen import R,KEYS,WORD,OUT,books,eyes,it,json,tables,time,walk

def test_packet(rng,samples):
    tests=[]
    for n in range(2,7):
        # Restricted growth strings enumerate equality patterns exactly.
        def generate(prefix):
            if len(prefix)==n:
                yield prefix
                return
            for value in range(max(prefix)+2):
                yield from generate(prefix+[value])
        for labels in generate([0]):
            text=[rng.randrange(4) for x in labels]
            best=next(n-len(s) for k in range(n,-1,-1) for s in it.combinations(range(n),k)
                      if all(labels[i]!=labels[j] or text[i]==text[j] for i in s for j in s))
            tests.append((labels,text,best))
    for i,k in enumerate(KEYS):
        enc=tables(k)[0]
        src=samples[i]
        j=0
        while True:
            text=[enc[t+i%10][x] for t,x in enumerate(src[j:j+48])]
            if max(Counter(text).values())<=6:
                break
            j+=1
            assert j+48<=len(src)
        chart=rng.sample(R,83)
        labels=[chart[x] for x in text]
        tests.append((labels,text,0))
        broken=text[:]
        for j in rng.sample(range(len(text)),5):
            broken[j]=(text[j]+1)%83
        loss=sum(len(group)-max(Counter(group).values()) for group in
                 [[v for l,v in zip(labels,broken) if l==x] for x in set(labels)])
        assert loss<=5
        tests.append((labels,broken,loss))
    data=[len(tests)]
    for labels,text,best in tests:
        b=[(v+17)%83 for v in text]
        data.extend([len(labels),*labels,len(text),*text,len(b),*b,best])
    return data


def main(lang):
    start=time.perf_counter()
    samples=dict(books())[lang]
    data=test_packet(rng_for('distance'),samples)
    packet,_,_=eyes()
    for row in packet+samples:
        data.extend([len(row),*row])
    for k in KEYS:
        enc=tables(k)[0]
        word=WORD[::1 if k[0]=='F' else -1]
        masks=[f'{ord(c)-64:05b}'[::1 if k[1]=='P' else -1] for c in word]
        adds=[int(mask,2) if k[1]=='V' else ord(c)-64 for c,mask in zip(word,masks)]
        data.append(int(k[:2]=='FP'))
        data.extend(it.chain.from_iterable(enc[:10]))
        data.extend([(enc[10][0]-enc[0][0])%83,int(k[-1]=='S'),*adds])
        data.extend(walk(x,mask,k[2]) for mask in masks for x in R)
    proc=subprocess.run(['generated/work_W649/distance'],text=True,check=True,timeout=1200,
                        input=' '.join(map(str,data)),stdout=subprocess.PIPE)
    counts=[list(map(int,l.split())) for l in proc.stdout.splitlines()]
    assert len(counts)==9
    for (n,m,c,f),row in zip(counts,packet):
        windows=sum(len(s)-len(row)+1 for s in samples)
        assert n==240*windows and m==4*windows and 0<=c<=f
    elapsed=time.perf_counter()-start
    print(lang,data[0],counts,elapsed)
    (OUT/('distance_'+lang+'.json')).write_text(json.dumps(dict(bounds=counts,seconds=elapsed))+'\n')

if __name__=='__main__':
    main(sys.argv[1])
