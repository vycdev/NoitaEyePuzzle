"""Fixed winner, two independent tests of the held opening and single-cell mutations."""
from collections import Counter
from time import process_time
import signal
from itertools import chain
from pysat.solvers import Solver
from pysat.card import CardEnc
from pysat.formula import IDPool
from screen import G,R,read,write,audit,w,utc,digest,pattern
from audit import apply_key,shape_legal
from maps import maps,expire,Expired


def complete(packet,move,sites):
    assert shape_legal(83,move,sites,range(8,17)) and sites[-1]==0
    origins=apply_key(list(range(83)),move,sites,packet['crib'])
    fixed={}
    for path,glyphs in zip(origins,packet['glyphs'],strict=True):
        for slot,glyph in zip(path,glyphs,strict=True):
            assert fixed.setdefault(slot,glyph)==glyph
    assert len(set(fixed.values()))==len(fixed)
    rest=iter(sorted(set(range(83))-set(fixed.values())))
    deck=[fixed[i] if i in fixed else next(rest) for i in range(83)]
    assert audit.forward_wire(deck,move,sites,packet['crib'])==packet['glyphs']
    return dict(deck=deck,sites=sites)


def graph(packet,event):
    sites=next(maps(packet,event),None)
    return complete(packet,event['move'],sites) if sites is not None else None


def sat(packet,event):
    move=event['move']
    v=IDPool()
    slots=range(83)
    tokens=set(chain.from_iterable(packet['crib']))|{26}
    glyphs=set(chain.from_iterable(packet['glyphs']))
    T={t:[v.id(('t',t,s)) for s in slots] for t in tokens}
    Y={g:[v.id(('g',g,s)) for s in slots] for g in glyphs}
    B=[v.id(('b',s)) for s in slots]
    with Solver(name='g4') as f:
        def unique(lits):
            if len(lits)>1:
                f.append_formula(CardEnc.atmost(lits,bound=1,vpool=v))
        for table in (T,Y):
            for row in table.values():
                f.add_clause(row)
                unique(row)
            for column in zip(*table.values()):
                unique(list(column))
        f.add_clause([T[26][0]])
        f.append_formula(CardEnc.atleast(B,bound=27,vpool=v))
        f.add_clause([-B[move.index(82)]])
        for s in slots:
            f.add_clause([-B[s],-B[s-1]])
            for t in tokens:
                f.add_clause([-T[t][s],B[s]])
        # Trace slots back independently, combining ordinary runs into offsets.
        for head,body in zip(packet['crib'],packet['glyphs'],strict=True):
            spaces=[]
            for j,(t,g) in enumerate(zip(head,body,strict=True)):
                for s in slots:
                    pos,clock=s,j
                    for a in reversed(spaces):
                        pos=move[(pos+clock-a-1)%83]
                        clock=a+1
                    f.add_clause([-T[t][s],Y[g][(pos+clock)%83]])
                if t==26:
                    spaces.append(j)
        if not f.solve():
            return None
        model=set(f.get_model())
        chosen={t:next(s for s in slots if T[t][s] in model) for t in tokens}
        left=iter([s for s in slots if B[s] in model and s not in chosen.values()])
        sites=[chosen[t] if t in chosen else next(left) for t in range(27)]
        return complete(packet,move,sites)


def bounded(fn,*args):
    start=process_time()
    previous=signal.signal(signal.SIGPROF,expire)
    signal.setitimer(signal.ITIMER_PROF,5.)
    try:
        witness=fn(*args)
        verdict='SAT' if witness else 'UNSAT'
    except Expired:
        verdict,witness='UNKNOWN',None
    finally:
        signal.setitimer(signal.ITIMER_PROF,0)
        signal.signal(signal.SIGPROF,previous)
    cpu=process_time()-start
    return ('UNKNOWN' if cpu>5 else verdict),cpu,witness


def compare(packet,event):
    a,ta,wa=bounded(graph,packet,event)
    b,tb,wb=bounded(sat,packet,event)
    assert a==b or 'UNKNOWN' in (a,b)
    return dict(graph=a,sat=b,cpu=[ta,tb],witness=wa or wb)


def check_direct(packet,event,deck):
    move=event['move']
    sites=event['witness_sites']
    positions=[]
    for body in packet['glyphs']:
        board=event[deck][:]
        seen=[]
        for g in body:
            s=board.index(g)
            seen.append(s)
            board=board[1:]+board[:1]
            if s==0:
                board=[board[x] for x in move]
        positions.append(seen)
    head=[(t,s) for a,b in zip(packet['crib'],positions) for t,s in zip(a[:24],b[:24])]
    held=[(t,s) for a,b in zip(packet['crib'],positions) for t,s in zip(a[24:],b[24:])]
    assert all((t==26)==(s==0) and all((t==u)==(s==x) for u,x in head) for t,s in head)
    rows=[]
    for t,s in held:
        rows.append(dict(space=(t==26)==(s==0),reader=s in sites,
                         prefix=all((t==u)==(s==x) for u,x in head),
                         internal=all((t==u)==(s==x) for u,x in held)))
    return {k:sum(r[k] for r in rows) for k in rows[0]}|dict(all=sum(all(r.values()) for r in rows),
               panels=sum(all(all(r.values()) for r in rows[i:i+6]) for i in range(0,54,6)))


def analyze(root,out):
    start=process_time()
    reveal=read(root/'reveal.json')
    result={}
    for ticket,a in reveal['answers'].items():
        if a['role']!='plant':
            continue
        box=root/'main'/ticket
        packet=read(box/'packet.json')
        opening=dict(crib=packet['crib'],glyphs=[x[:30] for x in packet['glyphs']])
        offers=read(box/'offers.json')[1]
        named=[r[:30] for r in a['plain']]
        key=a['key']
        assert apply_key(key['physical'],key['row'],key['sites'],named)==opening['glyphs']
        # A change in one relation must be inconsistent with those exact sites.
        names=pattern(named,26)[1]
        original={t:k for k,t in names.items()}
        known=list(dict.fromkeys(t for r in packet['crib'] for t in r[:24] if t!=26))
        row=result[a['group']]=dict(known=len(known),changes=[],original=None,counts=Counter())
        if offers:
            event,=offers
            row['original']=compare(opening,event)
            for d in ['deck','witness_deck']:
                row[d]=check_direct(opening,event,d)
        for i in range(9):
            for j in range(24,30):
                altered=[r[:] for r in packet['crib']]
                old=altered[i][j]
                new=altered[i][j]=next(t for t in known if t!=old)
                mutant=[r[:] for r in named]
                mutant[i][j]=original[new]
                wrong=apply_key(key['physical'],key['row'],key['sites'],mutant)
                assert wrong[i][j]!=opening['glyphs'][i][j]
                if offers:
                    res=compare(opening|dict(crib=altered),event)
                    if res['witness']:
                        res['witness']=digest(res['witness'])
                    row['counts'][('space' if old==26 else 'letter')+'_'+res['sat']]+=1
                    row['changes'].append(dict(panel=i,cell=j,old=old,new=new,**res))
        print(a['group'],row['original'] and row['original']['sat'],row['counts'],flush=True)
    write(out/'held.json',dict(utc=utc(),cpu=process_time()-start,rows=result))


if __name__=='__main__':
    analyze(G,R)
