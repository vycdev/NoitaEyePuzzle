"""Generate W811 practice panels, always choosing the source before the bits."""
from collections import Counter
import numpy as np
from shared import B, F, V, book
from words import Lexicon, windows

P,CLOCK = np.array([(j,t) for j,n in enumerate(B.LEN) for t in range(1,n)]).T
FIRST = F['FIRST']
TREE = F['TREE']
SPLICE = F['SPLICE']


class Source:
    def __init__(self,lang,arm,lex=None,panels=None):
        self.lang,self.arm = lang,arm
        counts,self.right,self.alpha = book(lang)
        self.space = bytes([len(self.alpha)-1])
        self.lex = lex
        self.windows = panels
        if arm!='span' and panels is None:
            self.lex = lex or Lexicon(counts,self.alpha)
            self.windows = windows(self.lex)
        if self.windows:
            assert all(p.suffix[17] for p in self.windows), 'empty support'
        self.stats = [0,0]
        self.clear()
        self.pairs = {c:Counter() for p,q,c,w in B.EDITS}
        self.splits = Counter()

    def clear(self):
        self.stats = [0,0]

    def packet(self,g,record=False):
        right = self.right
        end = len(right)
        draw = g.randrange
        cut = {}
        if self.windows:
            for (p,q),panel in zip(((0,1),(6,8)),self.windows):
                log = [] if record else None
                cut[p],cut[q] = panel.draw(g,log)
                if record:
                    for i,j,u,v in log:
                        for c,w in panel.edits:
                            if i<=c+w-1<j:
                                self.pairs[c][u,v]+=1
                                self.splits[c] += int(i>c)
        for _ in range(200):
            rows = []
            for j,(p,s) in enumerate(TREE):
                width = B.LEN[j]-1
                prefix = rows[p][:s] if j else b''
                for _ in range(50):
                    if not cut and j in SPLICE:
                        q,r,edits = SPLICE[j]
                        ref = rows[q]
                        sub = bytearray(ref[:r])
                        for c,w in edits:
                            while True:
                                start = draw(end-w)
                                if right[start]!=ref[c-1] and right[start+w-1]!=ref[c+w-2]:
                                    break
                            sub[c-1:c+w-1] = right[start:start+w]
                        prefix = bytes(sub)
                    start = draw(end-width-1)
                    row = prefix+right[start+len(prefix):start+width]
                    if j in cut:
                        row = row[:15]+self.space+cut[j]+row[16+len(cut[j]):]
                    elif j in (0,6):
                        row = row[:15]+self.space+row[16:]
                    if all(row[d] != rows[i][d] for i,d in FIRST[j]):
                        if not (cut and j==7 and row[20]==cut[8][4]):
                            rows.append(row)
                            break
                    self.stats[0]+=1
                else:
                    break
            else:
                return rows
            self.stats[1]+=1
        raise RuntimeError('packet redraw cap')

    def draws(self,g,n,record=False):
        return grid([self.packet(g,record) for _ in range(n)],len(self.alpha)-1)

    def usage(self):
        out = {}
        for e,h in self.pairs.items():
            n = h.total()
            assert n>1
            out[e]=dict(n=n,distinct=len(h),top=[[self.lex.labels[u],self.lex.labels[v],k]
                              for (u,v),k in h.most_common(5)],top10=sum(k for key,k in h.most_common(10)),
                        prob_repeat=sum(k*(k-1) for k in h.values())/(n*(n-1)))
        return dict(by_edit_start=out,split=dict(self.splits))


def grid(rows,sp):
    buf = b''.join(b''.join(a) for a in rows)
    x = np.full((len(rows),9,B.NCLK),-1,np.int16)
    x[:,P,CLOCK] = np.frombuffer(buf,np.uint8).reshape(len(rows),-1)
    B.validate(x)
    if sp is not None:
        assert (x[:,[0,1,2,6,7,8],16]==sp).all()
    return x


def graph(x,m):
    """The union of positions tested by the return histories is the edited suffixes."""
    pos = sorted({(int(p),int(q),t) for p,q,c in zip(B.CP,B.CQ,B.CC) for t in range(c-m,c)})
    edited = {(p,q,c+j) for p,q,c,k in B.EDITS for j in range(k)}
    wanted = {(p,q,c+k-j) for p,q,c,k in B.EDITS for j in range(1,min(k,m)+1)}
    assert set(pos)&edited == wanted
    p,q,c = np.array(sorted(wanted)).T
    return x[:,p,c],x[:,q,c]


def components(a,b,size,verify=0):
    """Simultaneous equality probability 2^(-number of independent merges)."""
    groups = np.tile(np.arange(size,dtype=np.int16),(len(a),1))
    steps = np.zeros(len(a),np.int16)
    index = np.arange(len(a))
    for u,v in zip(a.T,b.T):
        i,j = groups[index,u],groups[index,v]
        steps += i!=j
        np.copyto(groups,i[:,None],where=groups==j[:,None])
    for u,v,d in zip(a[:verify],b[:verify],steps):
        k,labels,rules = V(size,list(zip(u,v)),[])
        assert k==size-d and all(labels[i]==labels[j] for i,j in zip(u,v))
        # GF(2) elimination of e_i + e_j.
        pivots = {}
        for i,j in zip(u,v):
            row = (1<<int(i))^(1<<int(j))
            while row:
                lead = row.bit_length()
                if lead not in pivots:
                    pivots[lead]=row
                    break
                row ^= pivots[lead]
        assert len(pivots)==d
    return steps


def bit_stats(x,h,b,m,verify):
    idx = np.arange(len(x))[:,None]
    last = x[:,B.EP,B.EC],x[:,B.EQ,B.EC]
    all_edges = graph(x,m)
    same = b[idx,last[0]]==b[idx,last[1]]
    keep = (b[idx,all_edges[0]]==b[idx,all_edges[1]]).all(1)
    assert np.array_equal(keep,(h[:,B.CP,B.CC]==h[:,B.CQ,B.CC]).all(1))
    d,e = [components(*edges,b.shape[1],verify) for edges in (last,all_edges)]
    assert (d<=e).all() and (e>0).all()
    return np.column_stack((d,e,same.all(1),keep,same)).astype(np.int16)
