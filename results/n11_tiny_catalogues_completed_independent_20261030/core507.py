"""Exact physical catalogue integration; independent priors and scatter replay."""
import hashlib, importlib, itertools as it, json, math, os, subprocess, sys, time
from collections import defaultdict
from fractions import Fraction as Q
from pathlib import Path
ROOT=Path(__file__).resolve().parent
C=Q(7836693,500000000)
ADAPTER='''import model as old\ndef openings(p):\n    out=[0]*9;k=0\n    for i in range(9):\n        for j in range(i+1,9):\n            out[i]=max(out[i],p['prefix'][k]);out[j]=max(out[j],p['prefix'][k]);k+=1\n    return out\n'''
def dump(path,v):
    path.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def canon(t):
    seen={};return tuple(seen.setdefault(x,len(seen)) for x in t)
def distance(x,y,a):
    assert len(x)==len(y)
    return min(sum(u!=p[v] for u,v in zip(x,y)) for p in it.permutations(range(a)))
def primary(weights,a,radius):
    if not weights:return {},[],None
    balls={t:sum((v for u,v in weights.items() if distance(t,u,a)<=radius),Q()) for t in weights}
    best=max(balls.values());centres=sorted(t for t,v in balls.items() if v==best)
    return balls,centres,centres[0]
def ambient(weights,a,radius):
    if not weights:return {},[]
    length=len(next(iter(weights)));domain={canon(t) for t in it.product(range(a),repeat=length)}
    balls={t:sum((v for u,v in weights.items() if distance(t,u,a)<=radius),Q()) for t in domain}
    best=max(balls.values());return balls,sorted(t for t,v in balls.items() if v==best)
def source_loader(dest):
    from packets507 import load_factory
    load_factory(dest);(dest/'deps/source_bounds.py').write_text(ADAPTER)
    # These are the full executed nonstdlib recursive imports. No common shim.
    sys.path.insert(0,str(dest/'deps'))
    for name in ['source_probability','source_bounds','model']:sys.modules.pop(name,None)
    return importlib.import_module('source_probability').probability

def split_text(p,flat):
    rows=[];k=0
    for length in p['lengths']:rows.append(list(flat[k:k+length]));k+=length
    assert k==len(flat);return rows

def frozen_flat_likelihood(dest):
    probability=source_loader(dest)
    return lambda p,flat:probability(p,split_text(p,flat))

def input_text(packet):
    p=packet['params'];return ' '.join(map(str,[p['n'],p['a'],len(packet['ciphertext'])]))+'\n'+'\n'.join(' '.join(map(str,[len(row),*row])) for row in packet['ciphertext'])+'\n'
def pair_distribution(n,F):
    F=set(F);f=len(F);g=n-f;assert min(f,g)>=2
    pairs=list(it.combinations(range(n),2));out=[]
    for x,y in pairs:
        if (x in F)!=(y in F):w=C/n*(Q(1,f)+Q(1,g))
        else:w=(1-C)*Q(2,n*((f if x in F else g)-1))
        out.append(w)
    assert sum(out)==1;return pairs,out

def effective_distribution(n,F,m):
    """Every ordered sequence of unordered endpoint pairs, summed by permutation."""
    pairs,weights=pair_distribution(n,F);out=defaultdict(Q)
    for recipe in it.product(range(len(pairs)),repeat=m):
        t=list(range(n));w=Q(1)
        for k in recipe:
            x,y=pairs[k];t[x],t[y]=t[y],t[x];w*=weights[k]
        out[tuple(t)]+=w
    assert sum(out.values())==1;return out

def shuffle_mass(S,F):
    F=set(F);f=len(F);g=len(S)-f;k=sum(S[x] not in F for x in F)
    assert k==sum(S[x] in F for x in range(len(S)) if x not in F)
    return Q(math.factorial(k),math.factorial(f)*math.factorial(g)*math.perm(max(f,g),k))*C**k*(1-C)**(min(f,g)-k)

class Prior:
    def __init__(self,p,named=False):
        self.n,self.a,self.f,self.m=(p[k] for k in ('n','a','f','m'));assert self.m==1
        self.named=named;self.cache={};self.distributions={}
    def mass(self,R,S,T):
        n,a,f=self.n,self.a,self.f;R=tuple(R);S=tuple(S);T=tuple(T)
        # Canonical-first representatives have all unused readers sorted. Their
        # full named-key orbit has A! elements even when only k labels occur.
        divisor=math.perm(n,a) if self.named else math.comb(n,a)
        total=Q();extension_terms=[]
        for extra in it.combinations([x for x in range(n) if x not in R],f-a):
            F=tuple(sorted((*R,*extra)));cachekey=(F,S,tuple(sorted(R)))
            if cachekey not in self.cache:
                pairs,ws=self.distributions.setdefault(F,pair_distribution(n,F))
                normals=[]
                for r in R:
                    z=Q()
                    for (x,y),w in zip(pairs,ws):
                        if all(S[y if v==x else x if v==y else v]!=r for v in R):z+=w
                    assert z>0;normals.append((r,z))
                self.cache[cachekey]=(shuffle_mass(S,F),dict(normals))
            sm,normals=self.cache[cachekey];pairs,ws=self.distributions[F]
            term=sm/Q(divisor*math.comb(n-a,f-a))
            for r,t in zip(R,T):term*=ws[t]/normals[r]
            assert term>0;total+=term;extension_terms.append((F,term))
        assert len(extension_terms)==math.comb(n-a,f-a)
        return total,extension_terms

def scatter_decode(packet,R,S,T):
    """Track card->position, scattering old positions through inverse action."""
    n=packet['params']['n'];a=len(R);pairs=list(it.combinations(range(n),2));inverses=[]
    for t in T:
        x,y=pairs[t];tr=list(range(n));tr[x],tr[y]=tr[y],tr[x];u=[S[z] for z in tr]
        assert all(u[r]!=R[len(inverses)] for r in R)
        inv=[0]*n
        for new,old in enumerate(u):inv[old]=new
        inverses.append(inv)
    flat=[];replayed=[]
    for ct in packet['ciphertext']:
        positions=list(range(n));out=[]
        for card in ct:
            if positions[card] not in R:return None
            letter=R.index(positions[card]);flat.append(letter)
            emitted=next(c for c,pos in enumerate(positions) if pos==R[letter]);out.append(emitted)
            positions=[inverses[letter][pos] for pos in positions]
        replayed.append(out)
    assert replayed==packet['ciphertext'];return tuple(flat)

def enumerate_packet(packet,dest,likelihood,binary=None,named=False,timeout=1200,prior_class=None):
    dest.mkdir(parents=True,exist_ok=True);tag=str(packet['tag']);prefix=dest/f'case{tag}'
    dump(prefix.with_suffix('.packet.json'),packet);inp=input_text(packet);prefix.with_suffix('.input').write_text(inp)
    binary=binary or ROOT/'generated/enumerate507';t0=time.monotonic()
    with prefix.with_suffix('.keys.tsv').open('w') as out,prefix.with_suffix('.stats.json').open('w') as err:
        subprocess.run([str(binary)],input=inp,text=True,stdout=out,stderr=err,check=True,timeout=timeout,env={**os.environ,'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','VECLIB_MAXIMUM_THREADS':'1'})
    stats=json.loads(prefix.with_suffix('.stats.json').read_text());assert stats['complete']
    masses=defaultdict(Q);counts=defaultdict(int);extensions=defaultdict(int);prior=(prior_class or Prior)(packet['params'],named);seen=set();representatives={};lines=0
    for line in prefix.with_suffix('.keys.tsv').read_text().splitlines():
        text,rr,ss,tt=line.split('\t');R=tuple(map(int,rr));S=tuple(map(int,ss));T=tuple(map(int,tt.split(',')))
        flat=tuple(map(int,text));key=(R,S,T);assert key not in seen;seen.add(key)
        decoded=scatter_decode(packet,R,S,T);assert decoded is not None and canon(decoded)==flat
        if not named:
            assert decoded==flat
            used=max(flat)+1;assert list(R[used:])==sorted(R[used:])
        m,ext=prior.mass(R,S,T);masses[flat]+=m;counts[flat]+=1;extensions[flat]+=len(ext);lines+=1
        representatives.setdefault(flat,dict(read=R,S=S,T=T))
    assert lines==stats['survivors'];assert sum(masses.values())<=1
    positive={};sources={}
    for flat in masses:
        source=Q(likelihood(packet['params'],flat));assert source>=0;sources[flat]=source
        if source:positive[flat]=source*masses[flat]
    z=sum(positive.values(),Q());posterior={t:w/z for t,w in positive.items()} if z else {}
    if z:assert sum(posterior.values())==1
    balls,centres,centre=primary(posterior,packet['params']['a'],sum(packet['params']['lengths'])//50)
    rows=[dict(plaintext=''.join(map(str,t)),key_mass=str(masses[t]),source=str(sources[t]),weight=str(positive.get(t,Q())),posterior=str(posterior.get(t,Q())),effective_keys=counts[t],F_terms=extensions[t],witness=representatives[t]) for t in sorted(masses)]
    result=dict(tag=packet['tag'],complete=True,physical_classes=len(masses),positive_classes=len(positive),key_mass_total=str(sum(masses.values(),Q())),source_evidence=str(z),rows=rows,primary_balls={''.join(map(str,t)):str(v) for t,v in balls.items()},primary_centres=[''.join(map(str,t)) for t in centres],centre=''.join(map(str,centre)) if centre is not None else None,physical_replay_keys=lines,stats=stats,named_oracle=named)
    result=json.loads(json.dumps(result))
    dump(prefix.with_suffix('.catalogue.json'),result)
    return result,dict(seconds=time.monotonic()-t0,tag=packet['tag'],physical_classes=len(masses),positive_classes=len(positive),physical_keys=lines,complete=True,keys_sha256=digest(prefix.with_suffix('.keys.tsv')),catalogue_sha256=digest(prefix.with_suffix('.catalogue.json')))

def ref_schema(cat):
    # Literal evaluate463 return schema; tuple keys represented by digit strings
    # only for JSON transport. No producer evaluation code is used here.
    return dict(masses={r['plaintext']:r['key_mass'] for r in cat['rows']},positive={r['plaintext']:r['weight'] for r in cat['rows'] if Q(r['source'])},posterior={r['plaintext']:r['posterior'] for r in cat['rows'] if Q(r['source'])},selected_balls=cat['primary_centres'],centre=cat['centre'])
def transport_ref(ref):
    out={}
    for k in ['masses','positive','posterior']:
        out[k]={''.join(map(str,t)) if not isinstance(t,str) else t:str(v) for t,v in ref[k].items()}
    out['selected_balls']=[''.join(map(str,t)) if not isinstance(t,str) else t for t in ref['selected_balls']]
    v=ref['centre'];out['centre']=''.join(map(str,v)) if v is not None and not isinstance(v,str) else v
    return out

def compare(cat,ref):
    expected=ref_schema(cat);ref=transport_ref(ref);checks={}
    for field in ['masses','positive','posterior']:
        assert len(ref[field])==len(set(ref[field]))
        lhs={k:Q(v) for k,v in expected[field].items()};rhs={k:Q(v) for k,v in ref[field].items()}
        checks[field]=lhs==rhs
        if lhs!=rhs:
            bad=next(k for k in sorted(set(lhs)|set(rhs)) if lhs.get(k)!=rhs.get(k));return dict(match=False,checks=checks,witness=dict(field=field,plaintext=bad,independent=str(lhs.get(bad)),producer=str(rhs.get(bad))))
    checks['all_primary_centres']=expected['selected_balls']==ref['selected_balls'];checks['selected_primary_centre']=expected['centre']==ref['centre']
    return dict(match=all(checks.values()),checks=checks,witness=None if all(checks.values()) else dict(independent_centres=expected['selected_balls'],producer_centres=ref['selected_balls']))
def numerical_prose(cat):
    return f"Case {cat['tag']}: complete physical classes {cat['physical_classes']}; positive-source classes {cat['positive_classes']}; replayed keys {cat['physical_replay_keys']}; exact key mass {cat['key_mass_total']}; evidence {cat['source_evidence']}; maximizing positive-posterior centres {len(cat['primary_centres'])}."
