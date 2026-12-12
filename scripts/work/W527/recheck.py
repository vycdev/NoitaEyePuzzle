"""Reparse by character transitions and suffix dictionary, replay using regex and bit matrices."""
import hashlib, json, random, re, sys, time, unicodedata
from pathlib import Path
from collections import Counter
sys.path.insert(0,'scripts/work/W516')
from replay import rebuild,matrix
out=Path('results/work/W527')

def book():
    allowed=set("N NÄ NA LLE LTÄ LTA LLÄ LLA STÄ STA SSÄ SSA".split())
    lines=unicodedata.normalize("NFC",Path("data/reference_texts/kalevala_finnish_pg7000.txt").read_text().upper()).splitlines()
    runs=[]
    for line in lines[94:]:
        if line.startswith("*** END"):break
        if line.rstrip().endswith(" RUNO"):
            runs.append([])
            continue
        w=''
        for ch in line+' ':
            if ch.isalpha():
                w+=ch
            elif w:
                cut=min([j for j in range(3,len(w)) if w[j:] in allowed]+[len(w)])
                runs[-1].append((w[:cut],w[cut:]))
                w=''
    assert len(runs)==50
    return runs

def atlas():
    bodies=rebuild()
    counts=Counter()
    for a in json.loads(Path("results/eye_passage_context_atlas_20261029/ATLAS.json").read_text())['rows']:
        for label,(s,e) in zip(a['bodies'],a['coordinates']):
            sig=matrix(bodies[label][s:e])
            assert sig==matrix(a['core_signature'])
            counts[sig]+=1
    return counts

def run():
    t=time.monotonic()
    runs=book()
    import main
    assert [[(x,main.ends[-y-1] if y else '') for x,y in row] for row in main.source()]==runs
    codes={s:chr(i+128) for i,s in enumerate(sorted(set(a for row in runs for a,b in row)))}
    tags={s:chr(i+65) for i,s in enumerate(sorted(set(b for row in runs for a,b in row) - {''}))}
    words=[[codes[a]+tags.get(b,'') for a,b in row] for row in runs]
    menu=atlas()
    regex={}
    for sig in menu:
        # A spaced equal pair must occur. Then check all pair relations by bit matrix.
        i,j=max(((i,j) for i,x in enumerate(sig) for j in range(i+1,len(sig)) if x==sig[j]),key=lambda p:p[1]-p[0])
        regex[sig]=(i,re.compile(r'(?=(.).{%d}\1)'%(j-i-1)))
    data=json.loads((out/'main.json').read_text())
    lengths=Counter()
    for sig,m in menu.items():lengths[len(sig)]+=m
    arms={}
    for arm in ['observed','suffix','word']:
        arms[arm]=[]
        for case in range(1 if arm=='observed' else 199):
            rng=random.Random(int(hashlib.sha256(('W527|%s|%d'%(arm,case)).encode()).hexdigest(),16))
            total=exact=0
            for orig in words:
                row=list(orig)
                if arm=='word':rng.shuffle(row)
                if arm=='suffix':
                    slots=[i for i,w in enumerate(row) if len(w)==2]
                    rng.shuffle(slots)
                    dest=iter(slots)
                    row=[w[0]+orig[next(dest)][1] if len(w)==2 else w for w in row]
                s=''.join(row)
                flags=int('1'+re.sub('[A-L]','0',re.sub('[^A-L]','1',s)),2) # sentinel corrected below
                flags=(flags^(1<<len(s))) * 2 + 1
                total+=sum(bin(flags & (flags>>n)).count('1')*m for n,m in lengths.items())
                for sig,(offset,pat) in regex.items():
                    n=len(sig)
                    for hit in pat.finditer(s):
                        a=hit.start()-offset
                        if a<0 or a+n>len(s) or s[a]<'Z' or (a+n<len(s) and s[a+n]<'Z'):continue
                        if matrix(s[a:a+n])==sig:exact+=menu[sig]
            want=[data['observed']['windows'],data['observed']['exact']] if arm=='observed' else data[arm][case][:2]
            assert [total,exact]==want and exact==0,(arm,case,total,exact,want)
            arms[arm].append(total)
    receipt={'seconds':time.monotonic()-t,'rechecked':{k:[len(v),sum(v)] for k,v in arms.items()},'exact':0}
    print(receipt)
    (out/'recheck.json').write_text(json.dumps(receipt,indent=2)+'\n')
if __name__=='__main__':run()
