"""Paired edit test for two completions of the first-use rule."""
from collections import Counter
from itertools import product
from statistics import median
from time import process_time
from common import L, IDS, prepare, rng, keyed, base, save, clock, cuts


def emit(c, head, first, pi, rule, js, rows, rand):
    w = list(head)
    used = set()
    a = first
    rr = []
    for t,j in enumerate(js):
        if t:
            g = w[-1]
            if g in used and rows is not None:
                h = tuple(w[c.frame:])
                if h not in rows:
                    rows[h] = rand.randrange(c.A)
                a = rows[h]
            else:
                a = (pi[js[t-1]]+rule*c.tape[t]) % c.A
            used.add(g)
        rr.append(a)
        prev = c.B[0] if len(w)==1 else w[-1]
        z = c.Q[a][c.C[j]]
        w.append(c.B[z+int(c.B.index(prev)<=z)])
    return w, rr


def main():
    prepare()
    t0 = process_time()
    out = dict(start=clock(), results={})
    for lang in base.LANGS:
        book = base.book(lang)
        cells = [L.Cell(i-4 if lang=='EN27' else i) for i in IDS]
        assert all(c.lang==lang for c in cells)
        menu = [(c,k,keyed(c,word)) for word,c,k in product(L.KEYS,cells,(0,1))]
        for length in range(1,5):
            r = rng('edit',lang,length)
            arm = rng('free',lang,length)
            hist = [Counter(),Counter()]
            late = [0,0]
            for i in range(2000):
                c,k,pi = menu[i%len(menu)]
                start = r.randrange(len(book)-63)
                js = L.text_letters(c,book[start:start+64])
                alt = js.copy()
                for j in range(20,20+length):
                    alt[j]=(js[j]+r.randrange(1,c.A))%c.A
                for m,rows in enumerate([None,{}]):
                    w = []
                    for seq in [js,alt]:
                        head = [base.C0[0],66,5][:c.frame]
                        z,rr = emit(c,head,c.A,pi,k,seq,rows,arm)
                        if i < len(menu):
                            y = L.trace(c,z)
                            assert [c.D[b][v] for b,v in zip(rr,y)]==seq
                            ks = cuts(c,z,k)
                            assert rr[0]==c.A and all(b==c.A or rr[t]==(pi[seq[t-1]]+b)%c.A
                                                       for t,b in enumerate(ks) if t)
                        w.append(z[20+c.frame:])
                    a,b = w
                    assert a[0]!=b[0]
                    j = next((p for p in range(1,41) if a[p:p+4]==b[p:p+4]),40)
                    hist[m][j]+=1
                    if j<40 and a[j+4:]!=b[j+4:]:
                        late[m]+=1
            assert late[0]==0
            out['results'][lang+str(length)] = [
                dict(median=median(h.elements()),quick=sum(h[p] for p in range(1,5)),
                     later=late[i],limit=h[40],hist=h) for i,h in enumerate(hist)]
    out.update(end=clock(),cpu=process_time()-t0)
    save('edits',out)
    print(out['cpu'],[(k,[(v['median'],v['quick'],v['later']) for v in x])
                      for k,x in out['results'].items()])


if __name__=='__main__':
    main()
