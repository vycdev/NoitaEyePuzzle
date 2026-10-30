#!/Users/vycdev/eyeloop/venv/bin/python
"""Independent N83 exhaustive injection and literal residual-word reconstruction."""
import collections, hashlib, itertools, json, math, pathlib, sys, time
from fractions import Fraction as Q
sys.set_int_max_str_digits(0)
ROOT=pathlib.Path(__file__).parent

def serial(v):
    s=str(v)
    return s if len(s)<=240 else {'display_approx':float(v),'exact_rational_bytes':len(s),'exact_rational_sha256':hashlib.sha256(s.encode()).hexdigest()}

def main():
    t=time.monotonic(); out=ROOT/'generated'/(sys.argv[1] if len(sys.argv)>1 else 'n83_literal_reconstruction');out.mkdir(exist_ok=False)
    specs=json.loads((ROOT/'SPECIFICATIONS.json').read_text())['N83']
    originals=json.loads((ROOT/'generated'/'n83_own.json').read_text())
    producer=json.loads(pathlib.Path('results/finite_cap_completion_success_bound_20261030/N83_PANEL.json').read_text())['panels']
    records=[]
    for s,previous,published in zip(specs,originals,producer):
        N=s['N']; M=s['M']; mask=[set() for _ in s['S']]
        for h in s['H']:
            mask[h['i']].update(range(h['start'],h['start']+h['length']))
            mask[h['j']].update(range(h['other_start'],h['other_start']+h['length']))
        U=sorted({s['S'][i][j] for i in range(len(mask)) for j in mask[i]})
        domains=[]
        for label in U:
            allowed=set(range(N))
            for i,row in enumerate(s['S']):
                if any(row[t]==label and t>s['OPEN'][i] for t in mask[i]): allowed &= set(row)
                if any(row[t]==label and t<=s['OPEN'][i] for t in mask[i]): allowed &= {label}
            domains.append(sorted(allowed))
        placements=[]
        for image in itertools.product(*domains):
            if len(set(image))!=len(image): continue
            mapq=dict(zip(U,image)); rows=[]; okay=True
            for i,source in enumerate(s['S']):
                row=tuple(v if j<=s['OPEN'][i] else mapq[v] if j in mask[i] else None for j,v in enumerate(source))
                if any(row.count(v)>source.count(v) for v in row if v is not None): okay=False
                if any(a is not None and a==b for a,b in zip(row,row[1:])): okay=False
                rows.append(row)
            if not okay: continue
            counts=[]
            for source,row in zip(s['S'],rows):
                bag=list(source)
                for x in row:
                    if x is not None: bag.remove(x)
                distinct=set(itertools.permutations(bag)); legal=0
                for d in distinct:
                    it=iter(d); whole=tuple(next(it) if x is None else x for x in row)
                    legal+=all(a!=b for a,b in zip(whole,whole[1:]))
                K=legal;D=len(distinct);m=len(bag); u=Q(K,D); rho=Q(1);eta=Q(1);loss=Q(0)
                for n in range(2,m+1):
                    rho*=Q(n*(M//n),M);eta*=Q(n*((M+n-1)//n),M);r=M%n;loss+=Q(r*(n-r),n*M)
                ell=max(Q(0),rho*u,1-eta*(1-u),u-loss)
                counts.append({'K':K,'D':D,'m':m,'u':u,'ell':ell,'rho':rho,'eta':eta,'loss':loss})
            # A finite injection extends by a bijection between equally sized complements.
            assert len(set(range(N))-set(U))==len(set(range(N))-set(image))
            placements.append((image,rows,counts))
        assert len(placements)==previous['placements']==published['feasible_injections']
        assert sum(any(c['K']==0 for c in x[2]) for x in placements)==previous['zero']
        for image,rows,counts in placements:
            p=next(x for x in published['placements'] if x['q']==list(image))
            assert [list(r) for r in rows]==p['base']
            for c,b in zip(counts,p['body_bounds']):
                for k,oldkey in [('K','legal'),('D','orders'),('m','free')]: assert c[k]==b[oldkey]
                for k,oldkey in [('u','uniform'),('ell','lower'),('rho','rho'),('eta','eta'),('loss','loss')]: assert str(c[k])==b[oldkey]
        tracked=U[0] if len(U)==1 else None
        alternatives=sum(image[0]!=tracked for image,_,_ in placements) if tracked is not None else 0
        w=[Q(((j+1)*M+N-1)//N-(j*M+N-1)//N,M) for j in range(N)]
        e=min(Q(1),2*alternatives*w[tracked]*max(w)) if tracked is not None else Q(1)
        ei=min(Q(1),Q(2*alternatives,N*N)) if tracked is not None else Q(1)
        assert str(e)==published['identity_subset_escape_floor'] and str(ei)==published['identity_subset_escape_ideal']
        epsilon=sum((abs(x*y-Q(1,N*N)) for x in w for y in w),Q(0))/2
        vals=[]
        for h in s['h']:
          for C in s['C']:
            prod=lambda cs,k:math.prod((1-(1-c[k])**C for c in cs),start=Q(1))
            fmin=min(prod(cs,'ell') for _,_,cs in placements); imin=min(prod(cs,'u') for _,_,cs in placements)
            ident=[cs for q,_,cs in placements if q==tuple(U)];assert ident
            sub=(1-e)**h*min(prod(cs,'ell') for cs in ident) if tracked is not None else Q(0)
            subi=(1-ei)**h*min(prod(cs,'u') for cs in ident) if tracked is not None else Q(0)
            fa=max(fmin,sub); ia=max(imin,subi); alpha=min(fa,ia)
            loss=sum((c['loss'] for c in placements[0][2]),Q(0));B=min(Q(1),h*epsilon+C*loss)
            upper=min(Q(1),B/alpha) if alpha else Q(1)
            old=Q(1,N**h)
            for c in placements[0][2]:
                for n in range(2,c['m']+1): old*=Q(M//n,M)
            own={'old_alpha':old,'h':h,'C':C,'B':B,'all_placement_floor_min':fmin,'identity_subset_floor_alpha':sub,'certified_floor_alpha':fa,'certified_ideal_alpha':ia,'certified_common_alpha':alpha,'certified_conditional_upper':upper}
            own={k:serial(v) if isinstance(v,Q) else v for k,v in own.items()}
            a=next(x for x in previous['cells'] if x['h']==h and x['C']==C);assert own==a,(s['name'],h,C)
            vals.append(own)
        records.append({'name':s['name'],'placements':len(placements),'cells':vals});print('rebuild N83',s['name'],len(placements),flush=True)
        (out/'partial.json').write_text(json.dumps(records,sort_keys=True,indent=2)+'\n')
    print('N83 reconstructed',len(records)*12,'cells in',time.monotonic()-t,'seconds')
if __name__=='__main__': main()
