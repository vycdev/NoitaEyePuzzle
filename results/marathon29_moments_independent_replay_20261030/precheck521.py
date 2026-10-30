#!/usr/bin/env python3
"""Independent source authentication and physical conveyor precheck, step 521."""
import hashlib, json, re, datetime
from pathlib import Path

ROOT = Path('/Users/vycdev/code/NoitaEyePuzzle')
HERE = Path(__file__).resolve().parent
CAT = Path('results/fingerprint_catalogue_20261029/PROTOCOL.json')
KFILE = Path('results/rising_hazard_theory_20261030/NATURAL_K.json')

def pin(p):
    b=p.read_bytes(); return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}

def normalize(text, lang):
    start=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',text,re.I)
    if start: text=text[start.end():]
    end=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',text,re.I)
    if end: text=text[:end.start()]
    return re.sub('[^A-Z]+' if lang=='en' else '[^A-ZÄÖÅ]+',' ',text.upper()).strip()

def sources():
    k=json.loads(KFILE.read_text()); catalogue=json.loads(CAT.read_text())['source']['books']; result=[]
    assert pin(CAT)['sha256']==k['catalog_pin']['sha256']
    assert len(catalogue)==len(k['books'])==9
    for book, hist in zip(catalogue,k['books']):
        assert all(book[x]==hist[x] for x in ('book','language','path','bytes','sha256'))
        path=ROOT / book['path']; p=pin(path)
        assert p['sha256']==book['sha256'] and p['bytes']==book['bytes']
        alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if book['language']=='fi' else '')+' '
        text=normalize(path.read_text(encoding='utf8'),book['language'])
        encoded=bytes(alphabet.index(c)+1 for c in text)
        assert len(encoded)==hist['normalized_length']
        assert hashlib.sha256(encoded).hexdigest()==hist['normalized_encoded_pin']['sha256']
        assert len(hist['histogram'])==129 and sum(hist['histogram'])==hist['eligible_fork_pairs']
        result.append(dict(book=book['book'],language=book['language'],path=str(path),raw=p,alphabet=alphabet,counts=[text.count(c) for c in alphabet],histogram=hist['histogram']))
    return result

def witness():
    us=[[1,2,3,4,5,6,7,0],[2,3,4,1,5,6,7,0]]; readers=[0,4]
    assert all(sorted(u)==list(range(8)) for u in us)
    # Physical decks: deck after word D U_a, output before update.
    decks=[list(range(8)),list(range(8))]
    for d,a in zip(decks,[0,1]): d[:]=[d[us[a][i]] for i in range(8)]
    occupancy=[]
    for _ in range(8):
        occupancy.append(int(decks[0][readers[0]]==decks[1][readers[0]]))
        for d in decks: d[:]=[d[us[0][i]] for i in range(8)]
    no_double=all(u[readers[b]] != readers[a] for a,u in enumerate(us) for b in range(2))
    assert occupancy==[0,0,0,0,1,1,1,1] and no_double
    return {'occupancy':occupancy,'injective_readers':len(set(readers))==2,'universal_no_doubles':no_double}

if __name__=='__main__':
    output={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'catalog_pin':pin(CAT),'natural_k_pin':pin(KFILE),'books':sources(),'witness':witness()}
    (HERE/'SOURCE_PRECHECK.json').write_text(json.dumps(output,indent=2)+'\n')
