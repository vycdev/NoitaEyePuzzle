"""Full nine-message round trips for each fixed literal setting."""
from audit import leaders,generate
from model import *

def run():
    t = time.process_time()
    counts = Counter()
    for lang,(alpha,txt) in enumerate(sources()):
        rand = rng('literal-positive/'+str(lang))
        for cell in settings:
            si,f,r,d = cell
            B = w.decks()[stops[si][0]]
            for (i,chart,word),book in books().items():
                if i!=lang:continue
                q = leaders(si,d,book)
                msgs,requested = [],[]
                for j,L in enumerate(lengths):
                    start = rand.randrange(len(txt)-L+1)
                    text = txt[start:start+L+1-f]
                    z = generate(q,text)
                    msgs.append(physical(B,f,r,z,[b.C0[j],66,5][:f]))
                    requested.append(text)
                rows = observe(B,f,r,msgs)
                for z,text in zip(rows,requested):
                    assert ''.join(book[y] for y in z)==text
                    assert literal(z,book,tables(si)[1-d])==(len(text),'ok')
                    assert check_literal(z,book,tables(si)[d])==(len(text),'ok')
                    counts['panels']+=1
                    counts['events']+=len(z)
                counts['settings']+=1
    assert counts==dict(settings=1944,panels=17496,events=1978992)
    print(counts)
    save('positive',dict(counts=counts,cpu=time.process_time()-t))
if __name__=='__main__':run()
