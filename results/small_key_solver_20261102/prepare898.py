from runtime898 import *
import re

def normalize(text,A):
    alphabet='abcdefghijklmnopqrstuvwxyz'+('äöå' if A==30 else '')+' '
    text=text.lower()
    text=re.sub(r'[^'+alphabet[:-1]+']+',' ',text)
    text=' '.join(text.split())
    return np.array([alphabet.index(c) for c in text],np.int32)

def prepare():
    checkpoint('stage2_before');t=time.monotonic()
    bookpath=G/'training_books.json'
    if not bookpath.exists():bookpath=Path('/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json')
    books=json.loads(bookpath.read_text());rows=[]
    for A,ids,plantid in [(27,[1400,1342],1661),(30,[11940,13920],10481)]:
        train=[]
        for bid in ids:
            b=next(b for b in books if b['book']==bid);seq=normalize(b['text'],A);train.append(seq)
            rows.append({'role':'train','book':bid,'A':A,'normalized_sha256':hashlib.sha256(seq.tobytes()).hexdigest(),'characters':len(seq),'input':str(bookpath)})
        text=(G/f'pg{plantid}.txt').read_text(encoding='utf-8-sig')
        match=re.search(r'\*\*\* START OF .*?\*\*\*',text);end=re.search(r'\*\*\* END OF .*?\*\*\*',text)
        assert match and end
        text=text[match.end():end.start()];seq=normalize(text,A);np.save(G/f'plantbook{A}.npy',seq)
        rows.append({'role':'plant','book':plantid,'A':A,'input':str(G/f'pg{plantid}.txt'),'url':f'https://www.gutenberg.org/cache/epub/{plantid}/pg{plantid}.txt','raw_sha256':hashlib.sha256((G/f'pg{plantid}.txt').read_bytes()).hexdigest(),'normalized_sha256':hashlib.sha256(seq.tobytes()).hexdigest(),'characters':len(seq),'sequence_file':f'plantbook{A}.npy'})
        counts=[]
        for n in range(1,5):
            total=np.zeros(A**n,np.int64)
            for s in train:
                ix=np.zeros(len(s)-n+1,np.int64)
                for j in range(n):ix=ix*A+s[j:j+len(ix)]
                total+=np.bincount(ix,minlength=A**n)
            counts.append(total.reshape((A,)*n))
        p=(counts[0]+.1)/(sum(map(len,train))+.1*A)
        for n in range(2,5):p=(counts[n-1]+10*np.expand_dims(p,0))/(counts[n-1].sum(axis=-1,keepdims=True)+10)
        lp=np.ascontiguousarray(np.log(p).ravel());assert np.all(lp<=0);np.save(G/f'lm{A}.npy',lp)
        # Freeze threshold from separate calibration interval, then measure
        # whole-packet FRR on 512 samples in a disjoint held-out interval.
        def samples(seed,count,lo,hi):
            rng=random.Random(seed);out=[]
            for i in range(count):
                start=rng.randrange(int(lo*len(seq)),int(hi*len(seq))-1027)
                score=lm_score(split(seq[start:start+1027].tolist()),lp,A)
                out.append({'offset':start,'score':score})
            return out
        calibration=samples(89803000+A,256,.2,.45)
        threshold=min(r['score'] for r in calibration) # one whole-message floor
        heldout=samples(89803100+A,512,.45,.85)
        dump(f'generated/CALIBRATION{A}.json',{'calibration':calibration,'heldout':heldout})
        dump(f'SCORE{A}.json',{'A':A,'threshold':threshold,'calibration_count':256,'heldout_count':512,'heldout_rejections':sum(r['score']<threshold for r in heldout),'heldout_minimum':min(r['score'] for r in heldout),'model_hash':hashlib.sha256(lp.tobytes()).hexdigest(),'maximum_log_probability':float(lp.max()),'calibration_seed':89803000+A,'heldout_seed':89803100+A})
    dump('generated/SOURCES.json',rows)
    # Native machine controls do not enter the pilot.
    controls=[]
    for A in [27,30]:
        rng=random.Random(89802000+A)
        for i in range(32):
            k=key(rng,A);pt=[[rng.randrange(A) for _ in range(n)] for n in LENGTHS];cipher=encode(pt,**k);e=evaluate(cipher,k,model(A))
            assert e['legal'] and e['plaintext']==pt and abs(e['score']-lm_score(pt,model(A),A))<1e-7
            controls.append({'A':A,'i':i,'native_exact':True,'score_error':abs(e['score']-lm_score(pt,model(A),A))})
    dump('NATIVE_CONTROLS.json',{'pass':True,'rows':controls})
    machine('prepare_and_native_controls',time.monotonic()-t)
    checkpoint('stage2_build_complete',seconds=time.monotonic()-t)

def r0():
    checkpoint('R0_before');t=time.monotonic();rows=[]
    f=(G/'R0_plants.jsonl').open('w')
    for A in [27,30]:
        for i in range(8):
            p=drawplant(A,89802100+A*100+i);f.write(json.dumps(p)+'\n');f.flush()
            s=search(p['ciphertext'],A,[-1]*6,known=p['plaintext']);k=s['best_key']
            s.update(A=A,index=i,seed=p['seed'],source=p['source'],true_key=p['key'],exact_key=k==p['key'],exact_text=s['plaintext']==p['plaintext'],reencrypt=k is not None and encode(s['plaintext'],**k)==p['ciphertext'])
            assert s['found']==1 and s['exact_key'] and s['exact_text'] and s['reencrypt']
            rows.append(s);dump('R0.json',{'complete':False,'rows':rows});print('R0',A,i,s['seconds'],s['tested_words'],len(s['labelset']),flush=True)
    f.close();dump('R0.json',{'complete':True,'success':sum(r['exact_key'] and r['reencrypt'] for r in rows),'rows':rows,'seconds':time.monotonic()-t,'blind':False,'interpretation':'Known-plaintext decomposition rung, no ciphertext-only evidence or gate credit.'})
    machine('R0',time.monotonic()-t);checkpoint('R0_complete',seconds=time.monotonic()-t)
if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    else:r0()
