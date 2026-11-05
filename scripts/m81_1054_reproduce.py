"""Reproduce synthetic packets only, never consumed Eye inputs or searches.

Use --sources to retrieve missing public books with the recorded hashes; otherwise
the six approved novels must already be in the task's ignored books directory.
This writes new comparisons in generated/reproduction, preserving original packets.
"""
import sys;sys.dont_write_bytecode=True
from m81_1054_model import *
from m81_1054_nulls import null
import urllib.request,unicodedata,argparse
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--sources',action='store_true');args=ap.parse_args()
    reservations=read(R/'RESERVATIONS1054.json');books=[b for b in reservations['books'] if b['book'] in [1095,430]]+reservations['gate_books']
    for b in books:
        rawpath=G/f'books/pg{b["book"]}.txt';normpath=G/f'books/A27_{b["book"]}.txt'
        if not normpath.exists() or not rawpath.exists():
            assert args.sources,'Use --sources to retrieve missing public corpora'
            raw=urllib.request.urlopen(b['url'],timeout=30).read();text=raw.decode('utf-8-sig')
            s=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n',text);e=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',text);assert s and e
            body=unicodedata.normalize('NFKD',text[s.end():e.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',body).strip()
            assert hashlib.sha256(raw).hexdigest()==b['raw_sha256'] and hashlib.sha256(norm.encode()).hexdigest()==b['normalized_sha256'],'Public source changed; do not silently substitute'
            rawpath.write_bytes(raw);normpath.write_text(norm)
        assert sha(rawpath)==b['raw_sha256'] and sha(normpath)==b['normalized_sha256']
    dest=G/'reproduction';dest.mkdir(exist_ok=True);receipt=[]
    for phase,models,sourcebase,keybase in [('screen',MODELS,1054100000,1054110000),('pilot',['QROW','TRIROW'],1054300000,1054310000),('gate',['QROW','TRIROW'],1054400000,1054410000)]:
        records=read(R/'SCREEN1054.json')['models'] if phase=='screen' else read(R/f'{phase.upper()}_INPUT_SEAL1054.json')['entries']
        for m,model in enumerate(models):
            bs=[1095,430] if phase=='screen' else ([1095,430,1095,430] if phase=='pilot' else read(R/'GATE_FREEZE1054.json')['books'])
            for i,book in enumerate(bs):
                rng=random.Random(keybase+100*m+i);key=[rng.randrange(1,83),rng.randrange(82),rng.randrange(82),rng.randrange(83)]
                p,source=plant(book,model,key,sourcebase+100*m+i);c,_=encode(model,key,p,True)
                entry=next(x for x in records if x['model']==model)['cases'][i] if phase=='screen' else next(x for x in records if x['model']==model and x['case']==i)
                out=dest/f'{phase}_{model}_{i}.json';ans=dest/f'{phase}_{model}_{i}_answer.json';write(out,dict(ciphertext=c));write(ans,dict(plaintext=p,key=key,source=source))
                assert sha(out)==entry['input']['sha256'] and sha(ans)==entry['answer']['sha256'],('REPRODUCTION_MISMATCH',phase,model,i)
                receipt.append(dict(phase=phase,model=model,case=i,input=pin(out),answer=pin(ans)))
                ni=entry.get('null',entry.get('null_input'))
                if ni:
                    seed=(1054120000 if phase=='screen' else 1054320000 if phase=='pilot' else 1054420000)+100*m+i
                    child,cert=null(c,seed);out=dest/f'{phase}_{model}_{i}_null.json';write(out,dict(ciphertext=child));assert sha(out)==ni['sha256']
    write(dest/'REPRODUCTION.json',dict(status='PASS',packets=receipt,eye_reads=0,eye_calls=0,qualification='Exposed deterministic synthetic regeneration only; no new recovery-gate credit. Timing/clock fields and native binary bytes depend on platform; scientific packet bytes must match.'))
    print('PASS synthetic packet reproduction',len(receipt),'parents; no Eye access')
if __name__=='__main__':main()
