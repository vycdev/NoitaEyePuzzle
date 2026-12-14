"""Fixed bilingual homophone readings of the four full W683 static packets."""
from collections import Counter
import sys
from time import perf_counter
from fractions import Fraction
from rows import BOOKS,EN,FI,GEN,OUT,PANELS,ROOT,menu,receipt,save,decode
from physical import csv_data,play
from main import header
sys.path.insert(0,str(ROOT/'scripts/work/W672'))
from homophones import allocation


def check(book,lang,chart):
    a=BOOKS['FIlast' if lang else 'ENlast']
    fn='finnish_pg7000' if lang else 'english_pg5186'
    path=ROOT/'data/reference_texts'/('kalevala_'+fn+'.txt')
    counts=Counter(c for c in path.read_text().upper() if c in a)
    order=sorted(a,key=lambda c:(-counts[c],a.index(c)))
    quotas={c:Fraction((82-len(a))*counts[c],sum(counts.values())) for c in order}
    depths={c:1+int(q) for c,q in quotas.items()}
    ranked=sorted(a,key=lambda c:-(quotas[c]%1))
    for c in ranked[:82-sum(depths.values())]:
        depths[c]+=1
    slots=[(order.index(c),i,c) for c in order for i in range(depths[c])]
    if chart=='cycle':
        other=''.join(a[x%len(a)] for x in range(82))
    else:
        slots.sort(key=lambda t:(t[1],t[0]) if chart=='layers' else t[:2])
        other=''.join(t[2] for t in slots)
    assert other==book
    return receipt(path)


def render(book,ranks):
    return ''.join(book[r] for r in ranks),bytes(book.count(book[r],0,r) for r in ranks)


def main():
    before=perf_counter()
    keys=[k for k in menu() if (k.sampler,k.order,k.frame,k.update)==('R','N','c3','keep')]
    variants={}
    sources={}
    for lang in (0,1):
        for chart in ('cycle','group','layers'):
            book,groups=allocation(lang,82,chart)
            name=('FI' if lang else 'EN')+'-'+chart
            sources[lang]=check(book,lang,chart)
            variants[name]=(book,groups)
            text=(FI if lang else EN)
            ranks=[groups[x][i%len(groups[x])] for i,x in enumerate(text)]
            for k in keys:
                wire=play(k,0,header(k,0),ranks)[0]
                assert render(book,decode(k,wire)[0])[0]==text
    count=0
    unique=set()
    with (OUT/'render.txt').open('w') as stream, (GEN/'ordinals.tsv').open('w') as proof:
        for k in keys:
            wires=csv_data()
            for name,(book,groups) in variants.items():
                print(k.name(),name,file=stream)
                packet=[]
                for m,wire in enumerate(wires):
                    ranks=decode(k,wire)[0]
                    text,ordinals=render(book,ranks)
                    packet.append(text)
                    print(PANELS[m],repr(text),file=stream)
                    print(k.name(),name,PANELS[m],ordinals.hex(),sep='\t',file=proof)
                    rebuilt=[groups[c][n] for c,n in zip(text,ordinals)]
                    assert bytes(rebuilt)==ranks and play(k,m,wire[:3],rebuilt)[0]==wire
                    count+=1
                unique.add(tuple(packet))
    info=dict(books={name:value[0] for name,value in variants.items()},inputs=sources,
              controls=len(variants)*len(keys),panels=count,unique=len(unique),
              bulk=receipt(GEN/'ordinals.tsv'),seconds=perf_counter()-before)
    save('render.json',info)
    print(info)


if __name__=='__main__':
    main()
