"""Audit only the one sealed text using rational probability products."""
import json
import re
import unicodedata
from decimal import Decimal, localcontext
from fractions import Fraction
from time import perf_counter
from physical import ROOT, OUT, LABELS, load, sha

STARTS = {
    'EN':[1238,1516,1950,2645,3272,3559,3831,4260,4570,5195,5787,6268,6835,7159,7692,8451,8953],
    'FI':[95,447,831,1418,1943,2190,2430,2804,3092,3684,4200,4608,5118,5394,5860,6516,6934],
}
BOOKS = dict(EN='english_pg5186',FI='finnish_pg7000')


def overlap(s,q):
    return sum(1 for _ in re.finditer('(?='+q+')',s))


def audit(lang,text,freeze):
    abc = freeze['alphabet'][:26 if lang=='EN' else 29]
    path = 'data/reference_texts/kalevala_'+BOOKS[lang]+'.txt'
    f = ROOT/path
    assert sha(f.read_bytes())==freeze['files'][path]['sha256']
    lines = f.read_text(encoding='utf-8-sig').splitlines()
    passages = []
    for a,b in zip(STARTS[lang],STARTS[lang][1:]):
        verse = ''.join(lines[a+int(lang=='EN'):b-1])
        passages.append(''.join(c for c in unicodedata.normalize('NFC',verse).upper() if c in abc))
    good = []
    n = 0
    for s in text:
        for i in range(len(s)-3):
            n += 1
            q = s[i:i+4]
            if set(q)<=set(abc):
                good.append(q)
    assert n==1000
    product = Fraction(1,10**(9*(n-len(good))))
    hits = 0
    for q in good:
        k = sum(overlap(s,q) for s in passages)
        ctx = sum(overlap(s[:-1],q[:3]) for s in passages)
        hits += k>0
        product *= Fraction(k+1,ctx+len(abc))
    with localcontext() as context:
        context.prec = 50
        avg = (Decimal(product.numerator)/Decimal(product.denominator)).ln()/n
    return dict(mean=str(avg),penalty=n-len(good),seen=hits,unseen=len(good)-hits,
                training=sum(len(s)-3 for s in passages))


def main():
    start = perf_counter()
    seal = load(OUT/'seal.json')
    spent = load(OUT/'spent.json',seal['spent'])
    path = 'results/work/W533/freeze.json'
    freeze = load(ROOT/path,spent['record']['pins'][path])['pins']
    offer = load(OUT/'sealed.json',seal['output'])['offer']
    text = [''.join(freeze['alphabet'][x] for x in b) for b in offer['text']]
    report = {}
    counts = load(OUT/'bounds.json')['totals']
    for lang,y in offer['scores'].items():
        result = audit(lang,text,freeze)
        assert abs(float(result['mean'])-y)<1e-12
        assert result['penalty']==1000-counts[lang]['terms']
        assert result['training']==spent['record']['gate']['training'][lang]['tokens']
        report[lang]=result
    report['seconds'] = perf_counter()-start
    with (OUT/'selected.json').open('x') as f:
        print(json.dumps(report),file=f)
    print(report)
    note = ROOT/'notes/work/WORK_W551.md'
    block = '\n'.join(label+' '+s for label,s in zip(LABELS,text))
    with note.open('a') as f:
        f.write('\n## Results\n\n### Sealed selection in full\n\n```text\n'+block+'\n```\n')
    lines = note.read_text().split('```text\n')[1].split('\n```')[0].splitlines()
    assert [line[:2] for line in lines]==LABELS
    assert [[freeze['alphabet'].index(c) for c in line[3:]] for line in lines]==offer['text']


if __name__=='__main__':
    main()
