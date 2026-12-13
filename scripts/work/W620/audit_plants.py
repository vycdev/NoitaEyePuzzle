"""Recount legal windows by short-circuiting in wire order and replay language diagnostics."""
from check import *
import subprocess
from collections import defaultdict


def audit(lang,book,results):
    alphabet=A[:26 if lang=='EN' else 29]
    # Inverted index of actual upper-case strings; tag sole source or multiple.
    vocab={}
    for i,b in book.items():
        text=render(b)
        for pos in range(len(text)-5):
            token=text[pos:pos+6]
            if token not in vocab:
                vocab[token]=i
            elif vocab[token]!=i:
                vocab[token]=0
    def count(packet,exclude):
        value=0
        for p in packet:
            line=render(p).upper()
            for j in range(len(line)-5):
                if vocab.get(line[j:j+6],exclude)!=exclude:
                    value+=1
        return value

    w=labels()
    actual=[count([decode(x,a) for x in w],-1) for a in MENU]
    assert actual==results['actual']
    inp=[]
    for row in results['rows']:
        i,mode=row['i'],row['mode']
        a=mode,1,0
        b=book[i]
        g=rng('plain-'+lang+'-'+mode,i)
        packets=[[],[]]
        edits=0
        for n,c in zip(SIZES,row['legal']):
            order=sorted(range(n),key=lambda j:rebuild(n,a)[j][0])
            route=[(j,rebuild(n,a)[j][1]) for j in order]
            inp.append(' '.join(map(str,[n,c,len(b),*(x for pair in route for x in pair)])))
            inp.append(b.hex())
            j=g.randrange(len(b)-n+1)
            raw=[(b[j+pos]+l)%83 for pos,l in route]
            fixed=[]
            for x,(_,l) in zip(raw,route):
                if x==(fixed[-1] if fixed else 66):
                    x=l+(x-l+1)%len(alphabet)
                    edits+=1
                fixed.append(x)
            packets[0].append(raw)
            packets[1].append(fixed)
        assert edits==row['changed']
        for tag,packet in zip(('plain','fixed'),packets):
            ties=0
            values=[]
            for arm in MENU:
                pp=[decode(x,arm) for x in packet]
                ties+=int(bool(RUN.fullmatch(render(pp[4]))))
                values.append(count(pp,i))
            truth=values.pop(MENU.index(a))
            assert [ties,truth,max(values)]==row[tag]
    subprocess.run([BULK/'census'],input='\n'.join(inp)+'\n',text=True,check=True)
    print(lang,'legal',sum(all(r['legal']) for r in results['rows']),
          'windows',sum(sum(r['legal']) for r in results['rows']),
          'denom',sum(len(b)-n+1 for b in book.values() for n in SIZES)*2,
          'edits',sum(r['changed'] for r in results['rows']),'actual',max(actual))
    for mode in ('len','sum'):
        for tag in ('plain','fixed'):
            rows=[r[tag] for r in results['rows'] if r['mode']==mode]
            print(mode,tag,'ties',min(x[0] for x in rows),max(x[0] for x in rows),
                  'wins',sum(x[1]>x[2] for x in rows),
                  'min margin',min(x[1]-x[2] for x in rows))


if __name__=='__main__':
    before=time.monotonic()
    t=json.loads((OUT/'plants.json').read_text())
    for lang,b in audit_books().items():
        audit(lang,b,t[lang])
    print(time.monotonic()-before)
