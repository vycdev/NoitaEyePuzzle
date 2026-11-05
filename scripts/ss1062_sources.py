"""Regenerate public source bytes and1013 order5 model; no research plants."""
from ss1062_common import *
import urllib.request,unicodedata

def fetch(bid):
    p=G/f'books/pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
    if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=25).read())
    raw=p.read_text(encoding='utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert lo and hi
    lang=re.search(r'(?m)^Language:\s*(.*)',raw)[1].strip();assert lang=='English'
    body=unicodedata.normalize('NFKD',raw[lo.end():hi.start()].lower()).encode('ascii','ignore').decode()
    norm=re.sub('[^a-z]+',' ',body).strip();assert len(norm)>25000
    path=G/f'books/A27_{bid}.txt';path.write_text(norm)
    # Map punctuation-delimited runs of nonletters to their exact normalized space.
    clauses=[];pos=0;started=False
    for m in re.finditer('[a-z]+|[^a-z]+',body):
        if m[0][0].isalpha():pos+=len(m[0]);started=True
        elif started and m.end()<len(body):
            if any(c in m[0] for c in '.!?;:,'):clauses.append(pos)
            pos+=1
    clauses=[x for x in clauses if x<len(norm) and norm[x]==' ']
    write(G/f'books/boundaries_{bid}.json',clauses)
    return dict(book=bid,title=re.search(r'(?m)^Title:\s*(.*)',raw)[1],language=lang,url=url,raw_sha256=sha(p),normalized_sha256=sha(path),collapsed_sha256=hashlib.sha256(norm.replace(' ','').encode()).hexdigest(),characters=len(norm),boundaries=len(clauses))

def training():
    import numpy as np
    meta=read(ROOT/'results/fn_beam_977_20261103/MODELS.json');seqs=[];books=[]
    for b in meta['books']:
        if b['A']!=27:continue
        # Historical normalized training bytes if present; otherwise exact public
        # regeneration by977NFC/filter normalization,authenticated against metadata.
        p=ROOT/f'results/fn_beam_977_20261103/generated/books/A27_{b["book"]}.txt'
        if p.exists():text=p.read_text()
        else:
            bid=b['book'];rp=G/f'books/train_pg{bid}.txt'
            if not rp.exists():rp.write_bytes(urllib.request.urlopen(b['url'],timeout=25).read())
            assert sha(rp)==b['raw_sha256'];raw=rp.read_text(encoding='utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw)
            text=''.join(c for c in unicodedata.normalize('NFC',raw[lo.end():hi.start()].lower()) if c in ALPH)
        assert hashlib.sha256(text.encode()).hexdigest()==b['normalized_sha256']
        tp=G/f'books/training_{b["book"]}.txt';tp.write_text(text);books.append(pin(tp));seqs.append(np.fromiter((ALPH.index(c) for c in text),np.int64))
    logs=[];prev=None
    for n in range(1,6):
        count=np.zeros(27**n,np.float64)
        for v in seqs:
            code=np.zeros(len(v)-n+1,np.int64)
            for j in range(n):code=code*27+v[j:j+len(code)]
            count+=np.bincount(code,minlength=27**n)
        if n==1:prob=(count+.1)/(count.sum()+27*.1)
        else:
            mat=count.reshape(-1,27);prob=((mat+10*np.tile(prev.reshape(-1,27),(27,1)))/(mat.sum(axis=1)[:,None]+10)).ravel()
        logs.append(np.log(prob).astype('<f4'));prev=prob
    expected=next(m['sha256'] for m in meta['models'] if m['A']==27)
    assert hashlib.sha256(np.concatenate(logs[:4]).tobytes()).hexdigest()==expected
    path=G/'models/A27_order5.bin';path.parent.mkdir(exist_ok=True);np.concatenate(logs).tofile(path)
    write(R/'P1_MODEL1062.json',dict(model=pin(path),training=books,order4_authenticated=expected,equations=pin(ROOT/'scripts/lg1013_models.py')))

def main():
    clock('stage2_source_precheck');res=read(R/'RESERVATIONS1062.json');old=set(read(G/'reservation_inventory.json')['hashes']);rows=[];errors=[]
    for bid in [35414,49621,47634,75017]+res['candidate_books']:
        try:
            b=fetch(bid);b['hash_overlap_prior']=bool({b[k] for k in ['raw_sha256','normalized_sha256','collapsed_sha256']}&old);rows.append(b);print('SOURCE',bid,b['title'],b['hash_overlap_prior'],flush=True)
        except Exception as e:errors.append(dict(book=bid,error=str(e)));print('SOURCE_REJECT',bid,str(e),flush=True)
    write(R/'SOURCE_PREFLIGHT1062.json',dict(books=rows,errors=errors,plants_generated=0,released_pool=[35414,49621,47634,75017]))
    training();clock('stage2_sources_and_model_ready')
if __name__=='__main__':main()
