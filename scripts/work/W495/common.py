import csv, ctypes as ct, hashlib, json, random, re, sys, unicodedata
from pathlib import Path
sys.path.insert(0,'scripts')
import corpus

G=Path('generated/work_W495')
R=Path('results/work/W495')
BOOKS={lang:Path('data/reference_texts/kalevala_'+name+'.txt')
       for lang,name in [('EN','english_pg5186'),('FI','finnish_pg7000')]}
T=(0,2,4,5,7,8)
INF=667
FIELDS='spans whole six nine six_whole nine_whole train forecasts exact exact_whole survivor min_any min_whole min_nine_whole survivor_types6'.split()
def save(name,data):
    (R/name).write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')

def rng(arm,case):
    return random.Random(int(hashlib.sha256(f'W495|{arm}|{case}'.encode()).hexdigest(),16))

def eye():
    data=corpus.load()
    rows=[]
    for name in corpus.NAMES:
        a=data[name]
        tri=corpus.triangles(a['rows'])
        assert tri==a['trigrams'] and [t['value'] for t in tri]==a['values']
        assert a['values'][1]==66
        for t in tri:
            rows.append([name,str(t['index']),str(t['row_pair']),t['type'],
                         ''.join(map(str,t['digits'])),str(t['value'])])
    with open('data/derived/trigrams.csv') as f:
        assert rows==list(csv.reader(f))[1:]
    return bytes(data['east1']['values'][40:77])

def parse(lang):
    text=unicodedata.normalize('NFC',BOOKS[lang].read_text('utf-8-sig'))
    blocks=re.split(r'(?m)^(?:RUNE [IVXL]+\.| +\w+ runo) *$',text)[1:]
    assert len(blocks)==50
    blocks[-1]=blocks[-1].split('EPILOGUE' if lang=='EN' else '*** END OF')[0]
    if lang=='EN':
        assert sum(b.count('\nBOOK II\n') for b in blocks)==1
        blocks=[b.replace('\nBOOK II\n','\n').strip().split('\n',1)[1] for b in blocks]
    words=[re.findall(r'[^\W\d_]+',b.upper()) for b in blocks]
    assert all(w.isalpha() for r in words for w in r)
    return words

def native():
    fn=ct.CDLL(str(G/'scan.dylib')).scan
    fn.argtypes=[ct.c_char_p,ct.c_int,ct.c_int,ct.c_char_p,ct.POINTER(ct.c_int),ct.POINTER(ct.c_int)]
    fn.restype=None
    return fn

def encode(words):
    return [w.encode('latin1') for w in words]

def tally(fn,book,g,record=False):
    totals=[]
    for mode in range(2):
        counts=(ct.c_int*len(FIELDS))()
        for k in (11,12,13): counts[k]=INF
        hits=[]
        for r,words in enumerate(book,1):
            s=b'\0'.join(words)
            buf=(ct.c_int*len(s))() if record else None
            before=counts[2]
            fn(s,len(s),mode,g,counts,buf)
            if record: hits.extend((r,i) for i in buf[before:counts[2]])
        totals.append((list(counts),hits))
    return totals
