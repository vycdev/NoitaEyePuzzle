"""Finite text reference comparison. No statistical inference."""
import json
import re
import subprocess
import time
from pathlib import Path
from routes import KEYS
from test import ABC,OUT,MENU,verse,scatter
from replay import inputs
from bounds import ALLOWED

def training():
    settings = [('english_pg5186',[1950,2645,3272,3559,3831,4260,4570,5195,5787],2),
                ('finnish_pg7000',[831,1418,1943,2190,2430,2804,3092,3684,4200],1)]
    grams = set()
    for file,starts,skip in settings:
        lines = Path(f'data/reference_texts/kalevala_{file}.txt').read_text().splitlines()
        for a,b in zip(starts,starts[1:]):
            assert ('RUNE' in lines[a-1] or 'runo' in lines[a-1])
            s = ' '.join(re.findall('[A-ZÅÄÖ]+',' '.join(lines[a-1+skip:b-1]).upper()))
            grams.update(s[i:i+3] for i in range(len(s)-2))
    return grams

def counts(s,grams):
    plain = ''.join(c.upper() if c.isalpha() else ' ' if c in ALLOWED[54] else '#' for c in s)
    scores = [int(plain[j:j+3] in grams) for j in range(len(s)-2)]
    return [[sum(scores[j:j+w-2]) for j in range(len(s)-w+1)] for w in [24,40]]

def main():
    start = time.perf_counter()
    grams = training()
    reference = {}
    rows,_ = inputs()
    actual = json.loads((OUT/'test.json').read_text())['texts']
    values = [str(len(grams))]
    values.extend(' '.join(str(ABC.index(c)) for c in g) for g in sorted(grams))
    values.append(' '.join(str(ABC.index(c.upper()) if c.isalpha() else
                         29 if c in ALLOWED[54] else 30) for c in ABC))
    values.extend(' '.join(str(k[t%len(k)]%83) for t in range(135)) for k in KEYS)
    checks = []
    def add(a,row,s):
        d,k = MENU[a]
        idx = KEYS.index(tuple(map(ABC.index,k)))
        values.append(' '.join(map(str,[idx,len(row),*row,d])))
        checks.append(list(map(max,counts(s,grams))))
    for a in MENU:
        for r,s in zip(rows,actual[a]):
            add(a,r,s)
    for lang in ['EN','FI']:
        s = verse(lang)
        reference[lang] = [[len(v),min(v),max(v)] for v in counts(s,grams)]
        for a,args in MENU.items():
            if a[2]=='1' or a.endswith('R'):
                continue
            j = 0
            for row in rows:
                text = s[j:j+len(row)]
                add(a,scatter(text,*args),text)
                j += len(row)
    for r in rows:
        values.append(' '.join(map(str,[-1,len(r),*r])))
    output = subprocess.check_output(['generated/work_W529/windows'],text=True,input='\n'.join(values)+'\n')
    results = [list(map(int,x.split())) for x in output.splitlines()]
    assert results[:-9]==checks
    out = dict(grams=len(grams),reference=reference,literal={a:checks[i*9:i*9+9] for i,a in enumerate(MENU)},
               envelope=results[-9:],seconds=time.perf_counter()-start)
    print(len(grams),reference,out['envelope'],out['seconds'])
    (OUT/'windows.json').write_text(json.dumps(out,indent=1)+'\n')

if __name__=='__main__':
    main()
