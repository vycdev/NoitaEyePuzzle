"""Noncommuting puzzle action words with reversible nonliteral inner layers.

No 1216 atlas, TC/K0 host, public entrance chart or released-copy fit is used.
If H updates by RIGHT composition with A[z], repeating z emits H'(H^-1(c))
throughout the repeated action word, with an arbitrary permutation transport.
This statement needs no literal plaintext copy and no commuting transports.
"""
from m111_1233_common import *
from m111_1233_calibration import corpus,raw_source,windows
from functools import lru_cache
PERSONAS=['organ-stop voicing conservator','otolith increment ecologist','papermaking watermark examiner','historical inflection lexicographer','lichen metabolite chromatographer','Jacquard card perforation inspector','radiolarian spine morphologist','oral-formulaic epic annotator']
SPECS=[
 ('WORD_EVENT_FAN','WORD_EVENT','FAN3',0,True,'a','A word event changes the inner rank relabelling; equal inner words, rather than equal surface words, are copied. A FAN3 right action carries each occurrence state.'),
 ('REPEAT_EVENT_HUB','REPEAT_EVENT','HUB5',1,True,'a','A repeated latent letter changes the next surface relabelling. The shared inner sequence repeats under a noncommuting five-card hub action.'),
 ('SUFFIX_REFRAIN','SUFFIX','TAIL57',3,False,'b','Whole natural equal-length words sharing a stem cycle among corpus-attested endings. The normalized inner refrain drives the stateful outer action.'),
 ('BLANK_WORD_PARADIGM','BLANK','TAIL57',2,True,'d','Repeated fixed text contains whole-word blanks. A body-role permutation cycles same-length corpus words in each blank; the inner fixed text repeats.'),
 ('DELAY2_REFRAIN','DELAY2','TAIL57',4,True,'c','An inner two-letter additive feedback layer decrypts identical inner passages to different surface letters. Outer right-action isomorphs occur after that inner encryption.'),
 ('ALTERNATING_CARRY','CARRY','HUB5',5,True,'c','A mod27 affine inner accumulator has different body-entry states; the outer copied action sequence is identical while plaintext continuations differ.'),
 ('LETTER_CONJUGATE','CONJUGATE','TAIL57',6,True,'c','A rotating 27-letter inner permutation changes on each inner letter. Equal inner passages need not have equal plaintext under different entry permutations.'),
 ('DIGRAPH_TRIANGLE','DIGRAPH','TAIL57',5,True,'c','Invertible determinant-one mod27 digraph mixing precedes the copied inner layer. Different alignment relative to a copy boundary changes surface positions.'),
 ('WORD_BACKREAD','BACKREAD','FAN3',7,False,'e','Alternate body roles read each complete inner word backwards; the repeated ordered inner text is produced before that reversal.'),
 ('TRIPLE_ORBIT','TRIPLE','HUB5',0,True,'e','Three-cell blocks are cyclically read in a body-role direction. A repeated action word is copied between the reordering and outer encryption.'),
 ('TWO_LANE_PLOIT','WEAVE','OUTSIDE56',6,True,'e','Six-cell plaintext blocks interleave even and odd positions before the inner copy. The outer order is shared, the surface read order is not.'),
 ('REFRAIN_WORD_WHEEL','WHEEL','OUTSIDE56',7,False,'d','Corpus words of each length form a permutation wheel, shifted by the speaker role. Common inner words are rendered as different attested words.'),
]
def designs():
    bits=math.lgamma(84)/math.log(2)
    return [dict(name=n,kind=kind,action=act,index=i,persona=PERSONAS[pi],new=new,route=route,mechanism=mechanism,keys=list(range(16)),mechanical_bits=4,naming_bits=bits,total_bits=4+bits,framing='Nine c0-dropped bodies; 1027 A27 cells. Outer reset at0,28,36. Inner layer identity before49; thereafter reversible transform. Body roles [0,1,2,3,4,5,6,5,8].',copy_origin='Copy latent z at the published S3 cells, not surface plaintext p. H <- H o A[z]; emit H(site[z]) before updating. An uninterrupted repeated inner action word is related by H_target o inv(H_source). Reset crossings are tested, never assumed.',nonliteral='Measure 17/18 nonliteral old aligned spans and each S3 span separately. No design gets admission solely for having some repeats.',unknown_key='16 joint mechanical orientations, one arbitrary 83! initial output naming; inner parameters and word wheels follow that orientation and body role. No independent per-window key or naming.',source_prior='Natural source windows segmented at the public opening/mask coordinates, then joint latent copy equalities; surface rendering may change letters/order. This is a specified constructed source prior, not unedited natural prose.',falsifier='Failure of frozen numeric and strict span admission withholds entry. A naming-invariant prefix/copy-pattern contradiction is an exact necessary-root death only; a root survivor is not full encoder feasibility.')for i,(n,kind,act,pi,new,route,mechanism)in enumerate(SPECS)]
ROLES=[0,1,2,3,4,5,6,5,8]
OLD_COPIES=[(i,54+3*i,j,54+3*j,34)for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34)for i,j in itertools.combinations(range(3,9),2)]
class DSU:
    def __init__(self):self.p={}
    def find(self,x):
        x=tuple(x);self.p.setdefault(x,x)
        if self.p[x]!=x:self.p[x]=self.find(self.p[x])
        return self.p[x]
    def join(self,a,b):
        a,b=self.find(a),self.find(b)
        if a!=b:self.p[max(a,b)]=min(a,b)
    def classes(self):
        cc=collections.defaultdict(list)
        for c in self.p:cc[self.find(c)].append(c)
        return list(cc.values())
@lru_cache(None)
def geometry():
    x=read(ROOT/'results/famdiv2_1148_20261106/OPENINGTREE1148.json');names=x['names'];forks={(names.index(q['a']),names.index(q['b'])):q['length']for q in x['pairwise_common_prefix']};return names,forks
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
@lru_cache(None)
def source_classes(old=True):
    d=DSU()
    for cl in read(G/'pins/SKELETON1225.json')['classes']:
        for c in cl[1:]:d.join(cl[0],c)
    if old:
        for a,s,b,t,n in OLD_COPIES:
            for q in range(n):d.join((a,s+q),(b,t+q))
    return d.classes()
@lru_cache(None)
def word_tables(lang,suffix=False):
    groups=collections.defaultdict(set)
    for bid,s in corpus(lang):
        for w in re.findall(r'\b[a-z]{2,12}\b',s):
            group=(len(w),w[:-2])if suffix and len(w)>=5 else (len(w),)if not suffix else None
            if group is not None:groups[group].add(w)
    groups=[sorted(g)for _,g in sorted(groups.items())if len(g)>1]
    return {w:(group,i)for group in groups for i,w in enumerate(group)}
def transform(d,k,z,lang='EN',inverse=False):
    """z->surface p by default; inverse=True is p->z. Both are exact."""
    out=[];kind=d['kind']
    for b,row in enumerate(z):
        arr=row.copy();q=row[49:];role=ROLES[b];seed=(k+1)*role%27;u=[]
        if kind in ('WORD_EVENT','REPEAT_EVENT','DELAY2','CARRY','CONJUGATE'):
            h=seed;hist=[seed,(seed+role)%27];prev=-1
            for v in q:
                if kind=='DELAY2':
                    w=(v-hist[0])%27 if inverse else (v+hist[0])%27;plain=v if inverse else w;hist=[hist[1],plain]
                else:
                    w=(v+h)%27 if inverse else (v-h)%27;latent=w if inverse else v
                    if kind=='WORD_EVENT':h=(h+role+1)%27 if latent==26 else h
                    elif kind=='REPEAT_EVENT':h=(h+role+1)%27 if latent==prev else h
                    elif kind=='CARRY':h=(2*h+latent+1)%27
                    elif kind=='CONJUGATE':h=(h+(latent+1)*(role+1))%27
                    prev=latent
                u.append(w)
        elif kind in ('SUFFIX','BLANK','WHEEL'):
            s=''.join(ABC[v]for v in q);tab=word_tables(lang,kind=='SUFFIX')
            def sub(m):
                w=m[0]
                if w not in tab:return w
                group,i=tab[w];shift=(k+1)*role
                if kind=='BLANK' and m.start()%3!=0:return w
                return group[(i+(-shift if inverse else shift))%len(group)]
            u=[ABC.index(c)for c in re.sub('[a-z]+',sub,s)]
        elif kind=='DIGRAPH':
            for j in range(0,len(q),2):
                block=q[j:j+2]
                if len(block)<2:u+=block;continue
                x,y=block
                if role%2:u += [((2*x-y)%27),((y-x)%27)] if inverse else [(x+y)%27,(x+2*y)%27]
                else:u+=block
        elif kind=='BACKREAD':
            s=''.join(ABC[v]for v in q);s=re.sub('[a-z]+',lambda m:m[0][::-1]if role%2 else m[0],s);u=[ABC.index(c)for c in s]
        elif kind in ('TRIPLE','WEAVE'):
            n=3 if kind=='TRIPLE' else 6
            for j in range(0,len(q),n):
                block=q[j:j+n];nn=len(block)
                if kind=='TRIPLE':per=[(i+role)%nn for i in range(nn)]
                else:per=list(range(0,nn,2))+list(range(1,nn,2));per=per if role%2 else list(range(nn))
                if inverse:
                    qq=[0]*nn
                    for i,a in enumerate(per):qq[a]=block[i]
                    u+=qq
                else:u += [block[i]for i in per]
        else:raise ValueError(kind)
        arr[49:]=u;out.append(arr)
    return out
@lru_cache(None)
def actions(action,k):
    out=[]
    for z in range(27):
        site=(z+k)%27
        if action=='FAN3':cycle=[site,27+(2*z+k)%56,27+(2*z+k+1)%56]
        elif action=='HUB5':cycle=[site,27+z,54+z,81,82]
        elif action=='TAIL57':
            step=[1,3,5,9,11,13,15,17,19,23,25,27,29,31,33,37][k]
            while math.gcd(step,56)!=1:step+=2
            cycle=[site]+[27+(z+j*step)%56 for j in range(56)]
        elif action=='OUTSIDE56':cycle=[site]+[27+(j*(2*z+1)+k)%56 for j in range(56)if math.gcd(2*z+1,56)==1]
        else:raise ValueError(action)
        if len(cycle)==1:cycle=[site,27+(z+k)%56,27+(z+k+19)%56,27+(z+k+41)%56]
        assert len(set(cycle))==len(cycle)
        out.append((site,tuple(cycle)))
    return tuple(out)
def encode_latent(d,k,sigma,z):
    aa=actions(d['action'],k);out=[]
    for row in z:
        h=list(sigma);rr=[]
        for t,v in enumerate(row):
            if t in (0,28,36):h=list(sigma)
            site,cycle=aa[v];rr.append(h[site]);first=h[cycle[0]]
            for x,y in zip(cycle,cycle[1:]):h[x]=h[y]
            h[cycle[-1]]=first
        out.append(rr)
    return out
def encode(d,k,sigma,p,lang='EN'):return encode_latent(d,k,sigma,transform(d,k,p,lang,inverse=True))
def replay(d,k,sigma,p,lang='EN'):
    z=transform(d,k,p,lang,inverse=True);out=[];aa=actions(d['action'],k)
    for row in z:
        h=list(sigma);rr=[]
        for t,a in enumerate(row):
            if t==0 or t==28 or t==36:h=list(sigma)
            site,cycle=aa[a];rr.append(h[site]);mapping=list(range(83))
            for j,x in enumerate(cycle):mapping[x]=cycle[(j+1)%len(cycle)]
            h=[h[mapping[x]]for x in range(83)]
        out.append(rr)
    return out
def draw(seed):
    r=random.Random(seed);return r.randrange(16),r.sample(range(83),83)
def source(d,lang,seed,tied=True):
    """Fixed segmented latent prior; projection is not a natural-text claim."""
    strings,prov=raw_source(lang,seed);z=[[ABC.index(c)for c in s]for s in strings];rng=random.Random(seed);_,forks=geometry()
    if tied:
        # Joint classes, not sequential copy assignments that overwrite ties.
        classes=source_classes();owner={(b,t):(b,t)for b,n in enumerate(L)for t in range(n)}
        for cl in classes:
            for c in cl:owner[c]=min(cl)
        neq=set()
        for (a,b),f in forks.items():neq.add(tuple(sorted((owner[a,f],owner[b,f]))))
        for t,want in enumerate(MASK):
            if not want:neq.add(tuple(sorted((owner[0,t],owner[1,t]))))
        if any(a==b for a,b in neq):raise ValueError('SOURCE_CLASS_FORK_CONFLICT')
        vals={x:z[x[0]][x[1]]for x in set(owner.values())};adj=collections.defaultdict(set)
        for a,b in neq:adj[a].add(b);adj[b].add(a)
        # Fixed order repair only required first-fork/mask inequalities.
        for x in sorted(adj):
            if any(vals[x]==vals[y]for y in adj[x]):
                legal=[v for v in range(27)if all(v!=vals[y]for y in adj[x])];assert legal;vals[x]=rng.choice(legal)
        assert all(vals[a]!=vals[b]for a,b in neq)
        z=[[vals[owner[b,t]]for t in range(n)]for b,n in enumerate(L)]
    else:
        # Realizable nulls keep opening/mask source relationships, free all copies.
        sk=read(G/'pins/SKELETON1225.json');ds=DSU()
        for cl in sk['classes']:
            sub=[c for c in cl if c[1]<49]
            # Full S3 classes include transitive copy paths: do not inherit them.
        for (a,b),f in forks.items():
            for t in range(f):ds.join((a,t),(b,t))
        for t,v in enumerate(MASK):
            if v:ds.join((0,t),(1,t))
        for cl in ds.classes():
            v=z[min(cl)[0]][min(cl)[1]]
            for b,t in cl:z[b][t]=v
    k,sig=draw(seed+7000000);p=transform(d,k,z,lang)
    assert transform(d,k,p,lang,True)==z
    return dict(plaintext=p,latent=z,key=k,sigma=sig,source=prov,language=lang,seed=seed)
def uninterrupted(w):
    a={x-w['start']for x in (28,36)if w['start']<x<w['end']};b={x-w['other_start']for x in (28,36)if w['other_start']<x<w['other_end']};return a==b
def span_metrics(ct,p):
    old=[pattern(ct[a][s:s+n])==pattern(ct[b][t:t+n])for a,s,b,t,n in OLD_COPIES]
    lit=[ct[a][s:s+n]==ct[b][t:t+n]for a,s,b,t,n in OLD_COPIES]
    surf=[p[a][s:s+n]==p[b][t:t+n]for a,s,b,t,n in OLD_COPIES]
    ss=[pattern(ct[w['i']][w['start']:w['end']])==pattern(ct[w['j']][w['other_start']:w['other_end']])for w in windows()]
    return dict(old_isomorphs=sum(old),old_per_span=old,old_cipher_nonliteral=sum(not x for x in lit),old_surface_nonliteral=sum(not x for x in surf),S3_isomorphs=sum(ss),S3_per_span=ss)
