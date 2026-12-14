"""Independent check: encode named values and equalities as bits, update in place."""
from collections import Counter,defaultdict
from time import process_time as cpu
import trial,transport
from inputs import out,save
from solve import timed,change
from screen640 import data

# First 54 bytes identify prefix labels (zero = anonymous), then 54 rows
# of 54 bits record equality between anonymous positions, including diagonals.
def identity(raw):
    labels=0
    idx=defaultdict(int)
    for i,x in enumerate(raw):
        if x>=83: idx[x]|=1<<i
        else: labels|=(x+1)<<(8*i)
    for i,x in enumerate(raw):
        if x>=83: labels|=idx[x]<<(432+54*i)
    return labels,idx

def reverse_rows(p,m):
    text=p['crib']
    wire=[r[:30] for r in p['glyphs']]
    tab=transport.tables(text,m)
    out=[]
    for sites,deck in transport.fits(text,wire,m,tab):
        roots=[deck.get(i,83+i) for i in range(83)]
        sig=[roots[tab[i][j][sites[t]]] for i,r in enumerate(text) for j,t in enumerate(r) if j>=30]
        x,idx=identity(sig)
        out.append((x,idx,roots,sites))
    return out,tab

def check(p,r,ref):
    work=[]
    clean=defaultdict(set)
    times=[]
    for rank,m in enumerate(r['offers'],1):
        (rows,tab),t=timed(reverse_rows,p,m)
        times.append(t)
        sigs={x for x,*_ in rows}
        assert [len(rows),len(sigs)]==ref['runs'][rank-1][:2]
        for x in sigs: clean[x].add(rank)
        work.append((rows,tab))
    single={x:min(v) for x,v in clean.items() if len(v)==1}
    assert [len(clean),len(single)]==[ref['clean'],ref['single']]
    totals=Counter()
    cross=Counter()
    for i,r0 in enumerate(p['crib']):
        for j in range(30,36):
            t=r0[j]
            if t==26: continue
            z=6*i+j-30
            mask=255<<(8*z)
            for u in range(54):
                mask|=(1<<(432+54*u+z))|(1<<(432+54*z+u))
            # Requirement encoded by the label byte or the equality row.
            idx=defaultdict(dict)
            shift=432+54*z
            for x in single:
                code=(x>>(8*z))&255
                if not code: code=-((x>>shift)&((1<<54)-1))
                idx[x&~mask][code]=x
            found=defaultdict(set)
            for rank,(rows,tab) in enumerate(work,1):
                perm=tab[i][j]
                for x,eq,deck,sites in rows:
                    match=idx.get(x&~mask)
                    if match is None: continue
                    for u,s in sites.items():
                        if u in (t,26): continue
                        label=deck[perm[s]]
                        code=label+1 if label<83 else -(eq.get(label,0)|(1<<z))
                        if code in match: found[match[code],u].add(rank)
            totals['empty']+=len(single)*(len(set(sum(p['crib'],[])))-2)-len(found)
            for (x,u),ranks in found.items():
                source=single[x]
                if source in ranks: totals['survives']+=1
                totals['tie' if len(ranks)>1 else 'true' if source in ranks else 'wrong']+=1
                for rank in ranks-{source}: cross[source,rank,i,j,u]+=1
    assert totals==Counter(ref['counts'])
    assert [[*k,v] for k,v in sorted(cross.items())]==ref['cross']
    return times,totals

def main():
    start=cpu()
    allrows=trial.read(out/'continuations.json')['rows']
    assert len(allrows)==7
    checks={}
    for i,a in allrows.items():
        p,r=data()[4 if i=='control' else int(i)-1]
        if i=='control':
            for u,v,_,t in trial.read(out/'correction.json')['pair5']['edits'][0]:
                p=change(p,(u,v,t))
        checks[i]=check(p,r,a)
        print(i,checks[i][1],cpu()-start,flush=True)
    assert cpu()-start<600
    save('verify_wire.json',dict(cpu=cpu()-start,rows=checks))
if __name__=='__main__': main()
