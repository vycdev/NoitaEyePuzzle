import collections,hashlib,json,math,os,pathlib,random,time,unicodedata
import numpy as np
from audit import train,score,anonymous
ROOT=pathlib.Path(__file__).resolve().parent
PINS=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/lm_source_prior_margin_20261029/BOOK_PINS.json')
OLD=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/lm_source_prior_margin_20261029/generated')
def source():
    books={}
    for b in json.loads(PINS.read_text())['books']:
        data=pathlib.Path(b['path']).read_bytes()
        if len(data)!=b['bytes'] or hashlib.sha256(data).hexdigest()!=b['sha256']: raise ValueError('book corruption')
        alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if b['language']=='fi' else '')
        s=data.decode('utf-8-sig'); start=s.index('*** START OF'); s=s[s.index('\n',start)+1:]; s=s[:s.index('*** END OF')]
        books[b['book']]=''.join(c for c in unicodedata.normalize('NFC',s).upper() if c in alphabet)
    return books

def build(books):
    models={};maps={}
    for lang,ids in [('en',[1400,5186]),('fi',[11940,13691,13920,7000,45046])]:
        quota=500000//len(ids); alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if lang=='fi' else '')
        parts=[books[i][:quota] for i in ids]
        if any(len(x)!=quota for x in parts):raise ValueError('short book')
        counts=collections.Counter(''.join(parts)); rank=sorted(alphabet,key=lambda x:(-counts[x],x))
        for A in range(2,9):
            mp={c:i%A for i,c in enumerate(rank)};maps[lang,A]=mp
            models[lang,A]=train([[mp[c] for c in p] for p in parts],A,3)
    return maps,models

def heldout(books,maps,models):
    out=[]
    for lang,book in [('en',1342),('fi',36190)]:
        for A in range(2,9):
            x=[maps[lang,A][c] for c in books[book]]; m=models[lang,A]
            row={'lang':lang,'A':A,'n':len(x)}
            for o in (2,3): row[str(o)]=-score(m,[x],o)/len(x)/math.log(2)
            out.append(row)
    return out
if __name__=='__main__':
 t=time.monotonic();books=source(); maps,models=build(books)
 out={'heldout':heldout(books,maps,models),'maps':{f'{l}{a}':m for (l,a),m in maps.items()},'seconds':time.monotonic()-t}
 (ROOT/'generated'/'initial.json').write_text(json.dumps(out,indent=2)+'\n')
 print(json.dumps({'heldout':out['heldout'],'seconds':out['seconds']}))
