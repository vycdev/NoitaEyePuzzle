"""Reconcile E via W532. Emit K as one ASCII-coded word sequence per printed line."""
from pathlib import Path
import hashlib, json, random, re, sys, unicodedata
sys.path.insert(0,'scripts/work/W532')
import prepare as prior

D=Path('generated/work_W610')
O=Path('results/work/W610')
names=prior.names
def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W610|{arm}|{i}'.encode()).digest(),'big'))

def books(alt=False):
    for row in reversed(json.loads(Path('data/reference_texts/kalevala_manifest.json').read_text())):
        raw=Path(row['path']).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==row['sha256']
        en=row['language']=='English'
        stop=('THE END' if alt else 'EPILOGUE') if en else '*** END OF THE PROJECT GUTENBERG'
        runs=[]
        title=False
        for line in raw.decode('utf-8-sig').splitlines():
            if line.startswith(stop) and runs: break
            if re.fullmatch(r'RUNE [IVXL]+\.[ \t]*' if en else r' {2,4}[A-ZÄÖÅ][a-zäöå]+ runo[ \t]*',line):
                runs.append([])
                title=en
            elif title:
                assert line.strip()
                title=False
            elif runs and not (alt and line.strip()=='BOOK II'):
                words=re.findall(r'[^\W\d_]+',unicodedata.normalize('NFC',line).upper())
                if words: runs[-1].append(words)
        assert len(runs)==50
        yield ('EN' if en else 'FI'), runs

def encode(runs,alpha):
    table=str.maketrans(alpha,''.join(chr(65+i) for i in range(len(alpha))))
    return [[[w.translate(table) for w in line] for line in run] for run in runs]

def flat(run):
    return ''.join(w for line in run for w in line)

def emit(f,runs):
    for run in runs:
        print(len(run),file=f)
        print('\n'.join(' '.join(line) for line in run),file=f)

def transform(run,d,word):
    # Independent random access, no reversing strings. Flag using full run length.
    ref=flat(run)
    out=[]; ids=[]; tok=[]; k=0; a=0
    for l,line in enumerate(run,1):
        for j,w in enumerate(line,1):
            k+=1
            rev=d and (k,j,l)[(d-1)//2]%2==d%2
            for b in range(len(w)):
                i=a+(len(w)-1-b if rev else b)
                c=ref[i]
                count=1 if (not out or (word and not b) or out[-1]!=c) else count+1
                ids.append(i);out.append(c);tok.append((c,count%2==0))
            a+=len(w)
    return out,ids,tok

def main():
    chart,targets=prior.eyes()
    head=chart.index(66)
    attempts=[]
    with (D/'packets').open('w') as f:
        for i in range(100):
            g=rng('N',i); trials=0
            for y in targets:
                z=y.copy()
                if i:
                    while True:
                        trials+=1
                        g.shuffle(z)
                        if prior.legal(z,head):break
                assert sorted(y)==sorted(z)
                print(''.join(chr(33+x) for x in z),file=f)
            attempts.append(trials)
    meta=dict(chart=chart,names=names,lengths=prior.lens,head=head,N_trials=attempts)
    old=dict(prior.books())
    plants=[]
    for alt in (False,True):
        with (D/('alt' if alt else 'books')).open('w') as f:
            for h,(lang,runs) in enumerate(books(alt)):
                texts=list(map(flat,runs))
                alpha=''.join(sorted(set(''.join(texts))))
                assert len(alpha)<=32
                check=old[lang].copy()
                if not alt and not h:
                    check[23]+='BOOKII'
                    check[49]=check[49].split('EPILOGUE')[0]
                assert texts==check
                rs=encode(runs,alpha)
                emit(f,rs)
                meta[lang+('_alt' if alt else '')]=dict(alpha=alpha,letters=sum(map(len,texts)),
                    lines=sum(map(len,runs)),words=sum(len(line) for run in runs for line in run),
                    lengths=list(map(len,texts)))
                if alt:continue
                for d in range(1,7):
                    for mode in range(2):
                        t=len(plants);g=rng('plant',t);n=prior.lens[t%9]
                        for attempt in range(1000):
                            r=g.randrange(50);run=rs[r]
                            x,ids,tok=transform(run,d,mode)
                            a=(0,len(x)-n)[(t//2)%2]
                            if mode:
                                bounds=set();b=0
                                for line in run:
                                    for w in line:bounds.add(b);b+=len(w)
                                bad=-1
                                picks=[]
                                for b in range(1,len(x)-1):
                                    if tok[b]==tok[b-1]:bad=b
                                    if b>=n and b-n+1>=bad and b-n+1 not in bounds and b+1 not in bounds:
                                        picks.append(b-n+1)
                                if not picks:continue
                                a=g.choice(picks)
                            keys=tok[a:a+n]
                            if any(i==j for i,j in zip(keys,keys[1:])):continue
                            codes=dict(zip(sorted(set(keys)),g.sample(range(83),len(set(keys)))))
                            y=[codes[c] for c in keys]
                            if not prior.legal(y,head):continue
                            break
                        else: raise AssertionError
                        for j in reversed(range(2,n)):
                            for i in range(j-1):
                                if x[a+i]==x[a+j]:continue
                                z=y.copy();z[j]=y[i]
                                if prior.legal(z,head):break
                            else:continue
                            break
                        else:raise AssertionError
                        plants.append([h,r,d,mode,a,i,j,*(''.join(chr(33+v) for v in q) for q in (y,z))])
    with (D/'plants').open('w') as f:
        for p in plants:print(*p,file=f)
    meta['plants']=[p[:7] for p in plants]
    (O/'inputs.json').write_text(json.dumps(meta,indent=1)+'\n')
    print([(k,v['letters'],v['alpha']) for k,v in meta.items() if isinstance(v,dict)])

def stream():
    base=[]
    for lang,runs in books():
        alpha=''.join(sorted(set(''.join(map(flat,runs)))))
        base.append(encode(runs,alpha))
    for i in range(1,100):
        g=rng('line',i)
        for rs in base:
            for run in rs:
                print(len(run))
                lines=[]
                for src in run:
                    line=src.copy();g.shuffle(line)
                    lines.append(' '.join(line))
                print('\n'.join(lines))

if __name__=='__main__':
    stream() if len(sys.argv)>1 else main()
