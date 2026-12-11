"""Exact conditional probability of passing the count screen under linked flips."""
from evaluate import *
from fractions import Fraction as Q
from math import comb

def passes_count(matrix,missing):
    # Discard absorbing failures, keeping exact integer weights.
    n=len(matrix[0][0])
    dp={(0,)*n:1}
    denominator=1
    for choices in matrix:
        weights=Counter(tuple(missing if x is None else int(x) for x in row) for row in choices)
        denominator*=sum(weights.values())
        after=Counter()
        for state,v in dp.items():
            for inc,mass in weights.items():
                dest=tuple(x+y for x,y in zip(state,inc))
                if max(dest)<=3:after[dest]+=v*mass
        dp=after
    return Q(sum(dp.values()),denominator)

def bracket(matrix):
    return [float(passes_count(matrix,m)) for m in (1,0)]

def marginal(matrix,j):
    single=[[(v[j],) for v in group] for group in matrix]
    bounds=bracket(single)
    counts=[sum(x[0] is True for x in choices) for choices in single]
    missing=sum(choices[0][0] is None for choices in single)
    n=sum(v>0 for v in counts)
    if max(counts)<=1 and all(len(choices)==8 for choices in single):
        direct=[float(Q(sum(comb(n,k)*7**(n-k) for k in range(min(n+1,4-m))),8**n)) for m in (missing,0)]
        assert bounds==direct
    return dict(pass_bounds=bounds,called_assignments=sum(counts),active=n,missing=missing,
                atoms=[i for i,row in enumerate(single) if sum(bool(x[0]) for x in row)>1])

def run(dense):
    prefix='dense_' if dense else ''
    key=load(G/(prefix+'key.json'))
    flat=load(G/('dense.json' if dense else 'flat.json'))
    fits=load(G/(prefix+'fit.json' if dense else 'fits.json'))
    table={tuple(k):(t,f[1 if k[2]=='clean' else 2]) for k,t,f in zip(key['index'],flat,fits)}
    out={}
    for book in ['EN','FI','GR']:
        matrix=[]
        observed=Counter()
        cells=list(product(['.11','.20'] if dense else [''],['clean','omit'],['reset','stagger']))
        for packet in range(24):
            events=[]
            for j,(suffix,profile,mode) in enumerate(cells):
                tag=f'{book}{packet:02}'+suffix
                rec=key['records'][tag]
                t,fit=table[tag,mode,profile,'plant']
                c,comp=table[tag,mode,profile,'cluster']
                assert all(t[i]==c[i] for i in TRAIN)
                assert (fit is None)==(comp is None)
                if fit:assert fit['roles']==comp['roles']
                if j==0:coins=rec['signs']
                assert rec['signs']==coins
                pairs=[]
                for h,i in enumerate(TEST):
                    seq=t[i][:]
                    indices=sorted(p for p,x,k in rec['plans'][i]['sites']['plant'] if k>=0)
                    for x,y in zip(indices[::2],indices[1::2]):seq[x],seq[y]=t[i][y],t[i][x]
                    assert c[i]==(seq if coins[h//2] else t[i])
                    if fit:
                        roles=(fit['roles'][:3],fit['roles'][3:])
                        pairs.append((counts(t[i][24:],*roles),counts(seq[24:],*roles)))
                current=[]
                for signs in product([0,1],repeat=3):
                    v=passes([s[signs[u//2]] for u,s in enumerate(pairs)]) if fit else None
                    if list(signs)==coins and comp:
                        assert v==comp['call']
                        observed[j]+=v
                    current.append(v)
                if fit:assert current[0]==fit['call']
                events.append(current)
            matrix.append(list(zip(*events)))
        labels=['.'.join([s[1:] or '06',p,m]) for s,p,m in cells]
        single={label:dict(marginal(matrix,j),observed=observed[j]) for j,label in enumerate(labels)}
        combos={}
        for rate in sorted(set(k.split('.')[0] for k in labels)):
            for mode in ('clean','omit','both'):
                indices=[j for j,label in enumerate(labels) if label.startswith(rate) and (mode=='both' or mode in label)]
                sub=[[tuple(v[j] for j in indices) for v in group] for group in matrix]
                combos[rate+'.'+mode]=bracket(sub)
        out[book]=dict(single=single,combos=combos,all_cells=bracket(matrix),events=matrix)
        print(book,combos,out[book]['all_cells'],flush=True)
    return out

if __name__=='__main__':
    start=time.monotonic()
    out={k:run(k=='dense') for k in ('primary','dense')}
    out['seconds']=time.monotonic()-start
    (R/'cluster.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
