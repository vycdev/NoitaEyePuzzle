from pc1166_common import *
import urllib.request,unicodedata

def fetch():
    res=read(R/'RESERVATIONS1166.json');books=[];attempts=[];prior=set(read(G/'prior_hashes.json'))
    for bid in res['reserved_ids']:
        if len(books)==8:break
        url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8'
        try:
            raw=urllib.request.urlopen(url,timeout=12).read();s=raw.decode('utf-8-sig');meta=s.split('*** START')[0];title=next((v[6:].strip() for v in meta.splitlines() if v.startswith('Title:')),'')
            if not re.search(r'Language:\s*English',meta,re.I) or re.search(r'poem|poetry|sonnet|verse|dictionary|catalogue|index|dramatic|comedy|tragedy|play in',title,re.I):attempts.append(dict(book=bid,status='NON_ENGLISH_OR_NON_PROSE',title=title));continue
            body=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*',s,flags=re.S|re.I)[-1];body=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',body,flags=re.I)[0]
            lines=[v for v in body.splitlines() if v.strip()];fraction=sum(len(v)>55 for v in lines)/max(1,len(lines));normal=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',body).encode('ascii','ignore').decode().lower()).strip()
            if len(normal)<30000 or fraction<.45:attempts.append(dict(book=bid,status='SHORT_OR_LOW_PROSE',characters=len(normal),fraction=fraction));continue
            rp=G/f'books/PG{bid}.txt';np=G/f'books/A27_{bid}.txt';rp.write_bytes(raw);np.write_text(normal);assert pin(rp)['sha256'] not in prior and pin(np)['sha256'] not in prior
            books.append(dict(book=bid,title=title,url=url,characters=len(normal),longline_fraction=fraction,raw=pin(rp),normalized=pin(np)));print('BOOK',bid,title,flush=True)
        except Exception as e:attempts.append(dict(book=bid,status='FETCH_FAILED',error=str(e)))
    assert len(books)==8,('NOT_ENOUGH_PUBLIC_BOOKS',len(books))
    res['used_ids']=[b['book'] for b in books];res['roles']=dict(calibration=res['used_ids'][:2],pilot=res['used_ids'][2:4],gate=res['used_ids'][4:]);res['status']='EIGHT_DISJOINT_PUBLIC_BOOKS';write(R/'RESERVATIONS1166.json',res)
    write(R/'SOURCES1166.json',dict(books=books,attempts=attempts,rule='First8reservedEnglishprose>=30000charactersand>.45longlinefraction;2calibration,2pilot,4gate. Same1147sourcecontract, no solver-based redraw.'))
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
    np.save(G/'calibration_lm.npy',np.log(prob).ravel());write(R/'LANGUAGE1166.json',dict(table=pin(G/'calibration_lm.npy'),frequencies=[float(x)/float(grams[0].sum()) for x in grams[0]],books=[b['book'] for b in books[:2]],rule='Branching and legal naming only; no hard natural-frequency exclusions. Rank frequency feasibility uses actual domain lower/upper counts.'))
if __name__=='__main__':fetch()
