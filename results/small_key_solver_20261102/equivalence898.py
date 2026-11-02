import itertools, collections, math, random, time
from independent898 import *

def local(n,a,x,y):
    seen=set();p=list(range(n));count=0
    for j in range(n):
        u=(y+j)%n;v=(a+x-u)%n
        if u==v or u in seen or v in seen:continue
        p[u],p[v]=v,u;seen.update((u,v));count+=1
        if count==3:break
    return p

def run():
    t=time.monotonic();checkpoint('stage1_equivalence_before')
    out={}
    for A in [27,30]:
        pairrows=[]
        for r in range(6):
            groups=collections.defaultdict(list)
            for x in range(A):
                for y in range(A):
                    sig=tuple(v for a in range(r,A,6) for n in [14,13] for v in local(n,a,x,y))
                    groups[sig].append([x,y])
            pairrows.append({'residue':r,'pairs':A*A,'signatures':len(groups),'max_alias':max(map(len,groups.values())), 'collisions':[g for g in groups.values() if len(g)>1][:8]})
        routes=collections.defaultdict(list)
        for cols in itertools.permutations(range(6)):
            r=[x for c in cols for x in range(c,83,6)];inv=pow((r[1]-r[0])%83,-1,83)
            sig=tuple((x-r[0])*inv%83 for x in r)
            routes[sig].append(cols)
        rng=random.Random(89801200+A);k=key(rng,A)
        packet=[[rng.randrange(A) for _ in range(n)] for n in LENGTHS]
        # Exhaustive two-symbol slices. All six positions are covered in turn.
        slices=[]
        for j in [0,2,4]:
            g=collections.defaultdict(list)
            for x in range(A):
                for y in range(A):
                    w=k['w'][:];w[j],w[j+1]=x,y
                    c=encode(packet,A,w,k['mul'],k['off'])
                    g[bytes(sum(c,[]))].append([x,y])
            slices.append({'positions':[j,j+1],'keys':A*A,'ciphertexts':len(g),'max_alias':max(map(len,g.values()))})
        # Affine differences are injective once two different ranks are observed.
        c=encode(packet,**dict(k,mul=1,off=0));ranks=sum(c,[])
        affine=collections.Counter(bytes((m*r+b)%83 for r in ranks[:20]) for m in range(1,83) for b in range(83))
        out[str(A)]={'pair_factor_slices':pairrows,'normalized_route_classes':len(routes),'route_count':720,'max_route_affine_alias':max(map(len,routes.values())), 'packet_slices':slices,'affine_keys':6806,'affine_distinct_20_character_prefixes':len(affine),'all_keyword_positions_read':True,'nominal_bits':6*math.log2(A)+math.log2(6806),'effective_bits_if_pair_factors_injective':6*math.log2(A)+math.log2(6806)}
    dump('EQUIVALENCE.json',{'alphabets':out,'seconds':time.monotonic()-t,'scope':'Exact full factor-table and route-affine enumerations; ciphertext slices use fixed random 1027-character packets, not a universal ciphertext-identifiability proof.'})
    checkpoint('stage1_complete',seconds=time.monotonic()-t)
if __name__=='__main__':run()
