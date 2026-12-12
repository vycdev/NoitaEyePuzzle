"""Reconstructed independent one-hot projection and joint width replay."""
from collections import defaultdict
from time import process_time
from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Solver
from trial import G,R,read,write,utc,old
from audit import toy_cases,brute_project,apply_key,shape_legal
from factored import FactoredFormula
from mp2130_engine import project
from decide import backward
import sys

class Transport:
    def __init__(self,case,widths):
        self.s=Solver(name='g4')
        self.v=IDPool()
        self.calls=0
        self.n=n=case['n']
        k=case['reader_count']
        slots=range(n)
        add=self.s.add_clause
        append=self.s.append_formula
        def vector():
            return [self.v.id() for _ in slots]
        def distinct(rows):
            for col in zip(*rows):
                if len(col)>1:
                    append(CardEnc.atmost(list(col),bound=1,vpool=self.v))
        def one():
            row=vector()
            append(CardEnc.equals(row,bound=1,vpool=self.v))
            return row
        self.move=[one() for _ in slots]
        distinct(self.move)
        changed=[-self.move[i][i] for i in slots]
        append(CardEnc.atleast(changed,bound=min(widths),vpool=self.v))
        append(CardEnc.atmost(changed,bound=max(widths),vpool=self.v))
        tokens=set(t for r in case['prefixes'] for t in r)|{k-1}
        self.k=k
        self.sites={t:one() for t in sorted(tokens)}
        distinct(self.sites.values())
        add([self.sites[k-1][0]])
        self.bank=vector()
        append(CardEnc.atleast(self.bank,bound=k,vpool=self.v))
        for p,b in enumerate(self.bank):
            add([-b,-self.bank[p-1]])
            add([-b,-self.move[p][n-1]])
            for site in self.sites.values():
                add([-site[p],b])
        obs=defaultdict(list)
        for text,wire in zip(case['prefixes'],case['ciphertext'],strict=True):
            h,r=(),0
            for t,g in zip(text,wire,strict=True):
                obs[h,g].append((t,r))
                for i in range(len(h)):
                    obs[h[:i],g]
                r+=1
                if t==k-1:
                    h=h+(r,)
                    r=0
        boards=defaultdict(dict)
        for (h,g),reads in sorted(obs.items()):
            values=None
            for t,r in reads:
                shifted=[self.sites[t][(x-r)%n] for x in slots]
                if values is None:
                    values=shifted
                else:
                    for x,y in zip(values,shifted):
                        if x!=y:
                            add([-x,y])
                            add([-y,x])
            boards[h][g]=values or one()
        for board in boards.values():
            distinct(board.values())
        self.reset=boards[()]
        for h,board in boards.items():
            if not h:
                continue
            for g,child in board.items():
                parent=boards[h[:-1]][g]
                before=[parent[(p+h[-1])%n] for p in slots]
                for d,arcs in enumerate(self.move):
                    y=child[d]
                    for arc,x in zip(arcs,before):
                        if x!=y:
                            add([-arc,-x,y])
                            add([-arc,-y,x])

    def query(self):
        self.calls+=1
        self.s.conf_budget(420)
        status=self.s.solve_limited()
        if status is not True:
            return status,None
        yes=set(self.s.get_model())
        def selected(row):
            return next(i for i,lit in enumerate(row) if lit in yes)
        occupied={selected(row):g for g,row in self.reset.items()}
        spare=iter(sorted(set(range(self.n))-set(occupied.values())))
        deck=[occupied[i] if i in occupied else next(spare) for i in range(self.n)]
        fixed={t:selected(row) for t,row in self.sites.items()}
        other=iter(i for i,b in enumerate(self.bank) if b in yes and i not in fixed.values())
        bank=[fixed[t] if t in fixed else next(other) for t in range(self.k)]
        return True,(deck,bank,tuple(map(selected,self.move)))

    def block(self,move):
        self.s.add_clause([-row[x] for row,x in zip(self.move,move,strict=True)])
    def close(self):
        self.s.delete()

def solve(p,direct,limit,cap):
    start=process_time()
    f=(Transport if direct else FactoredFormula)(project(p),range(8,17))
    built=process_time()-start
    seen={}
    status='CPU_CAP'
    try:
        while process_time()-start<limit:
            v,w=f.query() if direct else f.query(None,420)
            if process_time()-start>limit: break
            if v is False:
                status='EXHAUSTED'
                break
            if v:
                deck,sites,m=w
                assert m not in seen
                witness=dict(deck=list(deck),sites=list(sites))
                backward(p,m,witness)
                seen[m]=dict(move=m,witness=witness,cpu=process_time()-start)
                if len(seen)==cap:
                    status='COUNT_CAP'
                    break
                if direct: f.block(m)
                else: f.block(sum(x!=i for i,x in enumerate(m)),m)
        return dict(status=status,build=built,cpu=process_time()-start,calls=f.calls,rows=list(seen.values()))
    finally:
        f.close()

def tiny():
    counts=[]
    for n,kind,i,c in toy_cases():
        expected,_=brute_project(c,(2,3,4))
        f=Transport(c,(2,3,4))
        seen=set()
        while f.calls<5000:
            v,w=f.query()
            if v is False: break
            if v:
                deck,sites,m=w
                assert m not in seen and shape_legal(n,m,sites,(2,3,4))
                assert apply_key(deck,m,sites,c['prefixes'])==c['ciphertext']
                seen.add(m)
                f.block(m)
        assert v is False and seen==expected
        counts.append(len(seen))
        f.close()
    write(R/'transport_tiny.json',dict(utc=utc(),counts=counts))

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='tiny':
        tiny()
        sys.exit()
    boxes=[]
    for tape in sorted((G/'tapes').iterdir()):
        pair=tape.name
        for method in (['direct'] if mode=='prefix' else ['direct','factored']):
            box=G/mode/(method+'_'+pair)
            box.mkdir(exist_ok=True,parents=True)
            boxes.append(box)
            if (box/'out.json').exists(): continue
            p=read(tape/'packet.json') if mode=='prefix' else read(G/'filter'/pair/'in.json')[0]['plant']
            write(box/'in.json',p)
            out=solve(p,method=='direct',* ((180,512) if mode=='prefix' else (150,64)))
            write(box/'out.json',out)
            print(utc(),pair,len(out['rows']),out['status'],flush=True)
    if not (G/(mode+'_manifest.json')).exists():
        old.seal(mode,boxes,{})
