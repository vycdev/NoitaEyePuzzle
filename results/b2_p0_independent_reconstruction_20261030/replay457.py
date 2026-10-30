"""Input-only replay; no producer driver, answer or origin file is read."""
import hashlib,json,random,re,unicodedata
from pathlib import Path
from key457 import make_key,encode
from latent457 import opening_lengths,prefix_tree

ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]
LANE=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')
DESIGN=LANE/'results/language_prior_rung_c_v2_n9_20261030/SOURCE_DESIGN.json'

def book(row):
    # Every public book is independently pinned; use only the specified path.
    for root in (LANE,REPO):
        p=root/row['path']
        if p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']:break
    else: raise FileNotFoundError('pinned public book unavailable: '+row['path'])
    raw=p.read_bytes(); text=unicodedata.normalize('NFC',raw.decode('utf-8-sig')).upper()
    start=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',text)
    if start: text=text[start.end():]
    end=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',text)
    if end: text=text[:end.start()]
    text=re.sub('[^A-ZÄÖÅ]+',' ',text).strip()
    tokens=[2 if c==' ' else 0 if c in 'AEIOUYÄÖÅ' else 1 for c in text]
    return tokens[int(len(tokens)*.8):]

def replay(tag, p, design, books):
    r=random.Random(tag); row=r.choice(design['books']); tokens=books[row['book']]
    key=make_key(p,r); opens=opening_lengths(p)
    def window(n):
        s=r.randrange(len(tokens)-n+1);return tokens[s:s+n]
    for _ in range(10000):
        base=window(max(p['lengths']));text=[base[:n] for n in p['lengths']]
        for t,_,children in p['forks']:
            for child,v in zip(children,r.sample(range(3),len(children))):
                for b in child: text[b][t]=v
        for b in range(9):
            for t in range(opens[b]+1,len(text[b])):
                if r.random()<.12:
                    v=r.randrange(2);text[b][t]=v+(v>=text[b][t])
        m=r.randint(p['motif_min'],p['motif_max']); motif=window(m)
        for b,off in zip((1,2),p['motif_offsets']):
            at=r.randint(opens[b]+1,len(text[b])-m-off)
            for s in (at,at+off): text[b][s:s+m]=motif
        for t,_,children in p['forks']:
            child=r.randrange(len(children)); token=window(p['block_length'])
            for b in children[child]: text[b][t+1:t+1+len(token)]=token
        if prefix_tree(text)==p['prefix']:break
    else: raise RuntimeError('rejection limit')
    return {'tag':tag,'params':p,'ciphertext':encode(key,text)},text
