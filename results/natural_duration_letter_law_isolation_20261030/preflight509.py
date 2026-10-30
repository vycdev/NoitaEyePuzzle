#!/Users/vycdev/eyeloop/venv/bin/python
"""Step 509 pre-pilot exact weighted-injection controls; synthetic only."""
import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'): os.environ[v]='1'
from pathlib import Path
from fractions import Fraction as F
from itertools import permutations, product
from collections import Counter
import json, hashlib, re, datetime, subprocess, math

HERE=Path(__file__).resolve().parent
ROOT=Path('/Users/vycdev/code/NoitaEyePuzzle')
OLD=ROOT/'results/rising_hazard_theory_20261030'
GEN=HERE/'generated'

def sha(b): return hashlib.sha256(b).hexdigest()
def checkpoint(stage):
    row={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    with (HERE/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(row)+'\n')
    print(row,flush=True)
def pin(path):
    b=path.read_bytes(); return {'path':str(path),'bytes':len(b),'sha256':sha(b)}
def esym(p,k):
    e=[F(1)]+[F(0)]*k
    for x in p:
        for j in range(k,0,-1):e[j]+=x*e[j-1]
    return e[k]
def probs(p,g):
    E=esym(p,g); assert E>0
    one=[x*esym(p[:a]+p[a+1:],g-1)/(g*E) for a,x in enumerate(p)]
    two=[[F(0) if a==b else p[a]*p[b]*esym([p[i] for i in range(len(p)) if i not in (a,b)],g-2)/(g*(g-1)*E) for b in range(len(p))] for a in range(len(p))] if g>1 else None
    return one,two
# Suffix dynamic program chooses an unordered g-subset with product weights;
# independent uniform permutation assigns its letters to the fixed class order.
def subset_paths(p,g):
    n=len(p); D=[[F(0)]*(g+1) for _ in range(n+1)];D[n][0]=F(1)
    for i in range(n-1,-1,-1):
        D[i][0]=F(1)
        for k in range(1,g+1):D[i][k]=D[i+1][k]+p[i]*D[i+1][k-1]
    def rec(i,k,chosen,weight):
        if not k:
            for q in permutations(chosen): yield q,weight/F(math.factorial(g))
            return
        if i==n:return
        if D[i+1][k]:yield from rec(i+1,k,chosen,weight*D[i+1][k]/D[i][k])
        if D[i+1][k-1] and p[i]:yield from rec(i+1,k-1,chosen+[i],weight*p[i]*D[i+1][k-1]/D[i][k])
    return dict(rec(0,g,[],F(1)))

def normalize(text,lang):
    m=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',text,re.I)
    if m:text=text[m.end():]
    m=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',text,re.I)
    if m:text=text[:m.start()]
    return re.sub('[^A-Z]+' if lang=='en' else '[^A-ZÄÖÅ]+',' ',text.upper()).strip()

def main():
    checkpoint('start_preflight')
    paths=['THEORY.md','FREEZE.json','KEYS.json','NATURAL_K.json','DIAGNOSTIC_CORRECTIONS.json','model490.py']
    pins=[]
    for name in paths:
        p=OLD/name; raw=p.read_bytes(); committed=subprocess.check_output(['git','-C',str(ROOT),'show','2f2c5f41:results/rising_hazard_theory_20261030/'+name]); assert raw==committed,name
        pins.append(pin(p))
    cat=ROOT/'results/fingerprint_catalogue_20261029/PROTOCOL.json'; frozen=json.loads((OLD/'FREEZE.json').read_text()); assert pin(cat)['sha256']==frozen['book_catalog']['sha256'] and pin(cat)['bytes']==frozen['book_catalog']['bytes']; catalog=json.loads(cat.read_text()); books=catalog['source']['books']; assert len(books)==9
    inherited=json.loads((OLD/'NATURAL_K.json').read_text()); assert [(b['book'],b['sha256']) for b in books]==[(b['book'],b['sha256']) for b in inherited['books']]
    bookrows=[]; language={}
    for b in books:
        path=ROOT/b['path']; raw=path.read_bytes(); assert len(raw)==b['bytes'] and sha(raw)==b['sha256']
        alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if b['language']=='fi' else '')+' '
        txt=normalize(raw.decode('utf8'),b['language']); counts=Counter(txt); assert set(counts)<=set(alphabet)
        vec=[counts[c]/len(txt) for c in alphabet];bookrows.append({'book':b['book'],'language':b['language'],'pin':pin(path),'normalized_length':len(txt),'counts':[counts[c] for c in alphabet],'probabilities':vec})
    for lang in ('en','fi'):
        rows=[b for b in bookrows if b['language']==lang]; language[lang]=[sum(b['probabilities'][i] for b in rows)/len(rows) for i in range(len(rows[0]['probabilities']))]
    (HERE/'INPUTS.json').write_text(json.dumps({'closure_commit':'2f2c5f41','closure_pins':pins,'catalogue_pin':pin(cat),'books':bookrows,'equal_book_probabilities':language,'keys_seed':[490100000,490100001],'duration_mixture':'unchanged NATURAL_K.json equal_book_mixture'},indent=2)+'\n')
    checkpoint('inputs_pinned')
    cases=0; tuples=0
    for n in range(2,6):
        # All strictly positive compositions of denominators n through n+3.
        for den in range(n,n+4):
            for c in product(range(1,den+1),repeat=n):
                if sum(c)!=den:continue
                p=[F(x,den) for x in c]
                for g in range(1,n+1):
                    paths=subset_paths(p,g); E=esym(p,g); assert sum(paths.values())==1
                    one,two=probs(p,g)
                    for tup,w in paths.items():
                        assert len(set(tup))==g and w==math.prod(p[a] for a in tup)/(math.factorial(g)*E)
                    for a in range(n):
                        assert sum(w for tup,w in paths.items() if tup[0]==a)==one[a]
                        if g>1:
                            for b in range(n):assert sum(w for tup,w in paths.items() if tup[:2]==(a,b))==two[a][b]
                    if len(set(p))==1: assert len(set(paths.values()))==1
                    cases+=1;tuples+=len(paths)
    (HERE/'PREFLIGHT.json').write_text(json.dumps({'status':'PARTIAL','exact_rational_probability_vectors_class_counts':cases,'enumerated_ordered_tuples':tuples,'tuple_normalization_and_marginals':'PASS','uniform_reduction':'PASS','still_required':['Serialized stochastic sampler and tagged random coupling','Independent physical two-deck exhaustive comparison and killed first-event table','Full conditional moment and physical paired-report route','Mutation/stop-branch and empty-rebuild checks','Predeclared positive-control power calculation','Freeze before pilot'], 'pilot':'NOT_RUN','main':'NOT_RUN'},indent=2)+'\n')
    checkpoint('exact_subset_preflight_complete')
if __name__=='__main__':main()
