"""Fresh public calibration/pilot/gate books, fixed before puzzle plants."""
from pb1160_common import *
import urllib.request,unicodedata

def fetch():
    res=read(R/'RESERVATIONS1160.json');books=[];attempts=[];prior=set(read(G/'prior_hashes.json'))
    for bid in res['reserved_ids']:
        if len(books)==8:break
        url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8'
        try:
            raw=urllib.request.urlopen(url,timeout=12).read();text=raw.decode('utf-8-sig');meta=text.split('*** START')[0];title=next((s[6:].strip() for s in meta.splitlines() if s.startswith('Title:')),'')
            if not re.search(r'Language:\s*English',meta,re.I) or re.search(r'poem|poetry|sonnet|verse|dictionary|catalogue|index|dramatic|comedy|tragedy|play in',title,re.I):attempts.append(dict(book=bid,status='NON_ENGLISH_OR_NON_PROSE',title=title));continue
            body=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*',text,flags=re.S|re.I)[-1];body=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',body,flags=re.I)[0]
            lines=[s for s in body.splitlines() if s.strip()];fraction=sum(len(s)>55 for s in lines)/max(1,len(lines));normal=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',body).encode('ascii','ignore').decode().lower()).strip()
            if len(normal)<30000 or fraction<.45:attempts.append(dict(book=bid,status='SHORT_OR_LOW_PROSE',characters=len(normal),fraction=fraction));continue
            rp=G/f'books/PG{bid}.txt';np=G/f'books/A27_{bid}.txt';rp.write_bytes(raw);np.write_text(normal);assert pin(rp)['sha256'] not in prior and pin(np)['sha256'] not in prior
            books.append(dict(book=bid,title=title,url=url,characters=len(normal),longline_fraction=fraction,raw=pin(rp),normalized=pin(np)));print('BOOK',bid,title,flush=True)
        except Exception as e:attempts.append(dict(book=bid,status='FETCH_FAILED',error=str(e)))
    assert len(books)==8,('NOT_ENOUGH_PUBLIC_BOOKS',len(books))
    res['used_ids']=[b['book'] for b in books];res['roles']=dict(calibration=res['used_ids'][:2],pilot=res['used_ids'][2:4],gate=res['used_ids'][4:8]);write(R/'RESERVATIONS1160.json',res)
    write(R/'SOURCES1160.json',dict(books=books,attempts=attempts,rule='First8reservedEnglishprose>=30000charactersand>.45longlinefraction. First2 calibration only; next2pilot; last4gate. No puzzle solver outcome enters selection.'))
    import numpy as np
    texts=[(ROOT/b['normalized']['path']).read_text() for b in books[:2]];grams=[]
    for n in range(1,5):
        counts=np.zeros(27**n,np.int64)
        for s in texts:
            seq=np.fromiter((ABC.index(c) for c in s),np.int64);ix=np.zeros(len(seq)-n+1,np.int64)
            for j in range(n):ix=ix*27+seq[j:j+len(ix)]
            counts+=np.bincount(ix,minlength=27**n)
        grams.append(counts.reshape((27,)*n))
    prob=(grams[0]+.1)/(grams[0].sum()+.1*27)
    for n in range(2,5):prob=(grams[n-1]+10*np.expand_dims(prob,0))/(grams[n-1].sum(axis=-1,keepdims=True)+10)
    np.save(G/'calibration_lm.npy',np.log(prob).ravel());write(R/'LANGUAGE1160.json',dict(table=pin(G/'calibration_lm.npy'),frequencies=[float(x)/float(grams[0].sum()) for x in grams[0]],books=[b['book'] for b in books[:2]],selection='Frozen 4gram prior from calibration books only. Orders search branches and chooses residual legal names; never changes a physical clock rank without rechecking the key. A27v3 remains report-only.'))
    # Unchanged A27v3 training. Public-source normalizations reproduced only.
    for bid in [11,84]:
        raw=urllib.request.urlopen(f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8',timeout=15).read().decode('utf-8-sig')
        body=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*',raw,flags=re.S|re.I)[-1];body=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',body,flags=re.I)[0]
        text=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',body).encode('ascii','ignore').decode().lower()).strip();(G/f'books/TRAIN{bid}.txt').write_text(text)
    from pb1160_readability import model,features,independent_features
    model();text=(G/'books/TRAIN11.txt').read_text();off=[sum(L[:i]) for i in range(9)];pt=[[ABC.index(c) for c in text[1000+o:1000+o+n]] for o,n in zip(off,L)];a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 for k in a)
    write(R/'READABILITY1160.json',dict(table=pin(G/'lm27.npy'),control=a,independent=b,report_only=True,normalization='Fresh public11/84; same immutable v3 equations and thresholds.'))
if __name__=='__main__':fetch()
