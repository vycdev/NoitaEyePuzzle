"""Existence in the full support of the within-word randomization law."""
import itertools, json, time
from collections import Counter
from signs import C,menu,wordmap,base,placements,OUT
from replay import flag


def words(key):
    order,s = key.split('-')
    z = {'A':A[int(s[0])],'B':B[int(s[1])],'C':C[int(s[2])],'R':R[0]}
    return (' # ' if s[3]=='1' else ' ').join(z[k] for k in order).split()


def consecutive(mask):
    return [i for i in range(mask.bit_length()) if (mask>>i)&1]


class Support:
    def __init__(self,w):
        self.words = w
        self.s = ''.join(w)
        self.n = len(self.s)
        self.parts = []
        self.repeat = []
        offset = 0
        starts = {}
        for word in w:
            section = ((1<<len(word))-1)<<offset
            self.parts.append((section,word))
            self.repeat.append((section,offset-starts.setdefault(word,offset)))
            offset+=len(word)
        self.types = sorted(set(self.s),key=lambda c:(-self.s.count(c),c))
        self.classes = {}
        for c in self.types:
            profile = tuple(word.count(c) for word in w)
            self.classes.setdefault(profile,[]).append(c)
        self.counts = set(map(sum,self.classes))
        self.domains = {}

    def evidence(self,y):
        ranks = {}
        for i,v in enumerate(y):
            ranks[v] = ranks.get(v,0)|(1<<i)
        sizes = [(a,bin(a).count('1')) for a in ranks.values()]
        options = {c:[] for c in self.types}
        for a,k in sizes:
            if k not in self.counts and not any(k<s<=2*k for s in self.counts):
                continue
            if a&(a<<1):
                continue
            # Every flagged cell must immediately follow an unflagged one.
            for b in [0]+[v for v,j in sizes if j<=k and j+k in self.counts and not v&~(a<<1)]:
                z = a|b
                if b and a==b:
                    continue
                count = bin(z).count('1')
                if count not in self.counts:
                    continue
                profile = tuple(bin(z&mask).count('1') for mask,_ in self.parts)
                if profile not in self.classes:
                    continue
                if any((z&mask)!=((z<<shift)&mask) for mask,shift in self.repeat if shift):
                    continue
                for c in self.classes[profile]:
                    options[c].append(z)
        return options

    def direct(self,c,y):
        # Choose the letter offsets in each word without referring to ranks.
        if c not in self.domains:
            words = list(dict.fromkeys(self.words))
            choices = [list(itertools.combinations(range(len(w)),w.count(c))) for w in words]
            rows = []
            for ch in itertools.product(*choices):
                chosen = dict(zip(words,ch))
                slots = []
                lo = 0
                for w in self.words:
                    slots.extend(lo+k for k in chosen[w])
                    lo+=len(w)
                even,odd = [],[]
                for i in slots:
                    if odd and odd[-1]+1==i:
                        even.append(i)
                    else:
                        odd.append(i)
                rows.append((odd,even))
            self.domains[c]=rows
        out = []
        for a,b in self.domains[c]:
            if any(y[i]!=y[a[0]] for i in a[1:]) or y.count(y[a[0]])!=len(a):
                continue
            if b and (y[b[0]]==y[a[0]] or any(y[i]!=y[b[0]] for i in b[1:]) or y.count(y[b[0]])!=len(b)):
                continue
            out.append(sum(1<<j for j in a+b))
        return out


def covers(d):
    rows = sorted(d.values(),key=len)
    def visit(i,taken):
        return i==len(rows) or any(not mask&taken and visit(i+1,mask|taken) for mask in rows[i])
    return visit(0,0)


def tiny():
    n = 0
    for w in [['AA','AB'],['AB','AB'],['BA','A','AB'],['AB','#','BA'],['ABA','B','A']]:
        f = Support(w)
        distinct = list(dict.fromkeys(w))
        good = set()
        for ps in itertools.product(*(set(itertools.permutations(s)) for s in distinct)):
            d = dict(zip(distinct,ps))
            t = flag(''.join(''.join(d[s]) for s in w))
            good.add(tuple(base.code(t)))
        for y in itertools.product(range(3),repeat=f.n):
            if any(a==b for a,b in zip(y,y[1:])):
                continue
            options = f.evidence(y)
            assert covers(options)==(tuple(base.code(y)) in good)
            assert all(sorted(v)==sorted(f.direct(c,y)) for c,v in options.items())
            n+=1
    return n


def plants():
    n = runs = 0
    for num in range(1,5):
        d = wordmap(num)
        for key,t,spans in menu(d):
            w = words(key)
            m = spans[-1][0]
            runs+=any(d.get(a,a)[-1]==d.get(b,b)[0] for a,b in zip(w,w[1:]))
            y = base.code(t)
            assert covers(Support(w).evidence(y))
            assert covers(Support(w[:-len(C[int(key[-2])].split())]).evidence(y[:m]))
            n+=1
    assert runs
    return n,runs


def test(xs):
    rows = {}
    for key,t,spans in menu():
        w = words(key)
        tables = []
        for words_here in [w[:-len(C[int(key[-2])].split())],w]:
            f = Support(words_here)
            count = Counter()
            hits = []
            for p,i,x in placements(xs,len(t)):
                y = x[:f.n]
                opt = f.evidence(y)
                count['starts']+=1
                for c in opt:
                    if opt[c]:
                        count[c]+=1
                if all(opt.values()):
                    count['individual']+=1
                    if covers(opt):
                        hits.append([base.names[p],i])
            tables.append([dict(count),hits])
        rows[key]=tables
        print(key,[(r.get('E',0),r.get('individual',0),len(h)) for r,h in tables],flush=True)
    return rows


if __name__=='__main__':
    start = time.monotonic()
    print('tiny',tiny(),'plants',plants())
    tables = test(base.inputs())
    (OUT/'text_support.json').write_text(json.dumps(tables))
    print(time.monotonic()-start)
