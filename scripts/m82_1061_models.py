"""Explicit small-key deck recipes. All coordinates and source names are paid/fixed."""
from m82_1061_common import *
DECKS=['FOLD4','RAIL3','SD_SWAP']
def keys(model, n=83, a=27):
    if model=='FOLD4':
        return itertools.product(range(a),(s for s in range(1,a) if math.gcd(s,a)==1),range(n))
    if model=='RAIL3': return itertools.product(range(a),range(a-2),range(n))
    if model=='SD_SWAP': return itertools.product(range(a),range(a),range(n))
    raise ValueError(model)
def domain(model,n=83,a=27):
    return a*(sum(math.gcd(s,a)==1 for s in range(1,a)) if model=='FOLD4' else a-2 if model=='RAIL3' else a)*n
def permutation_parity(p):
    return sum(p[i]>p[j] for i in range(len(p)) for j in range(i+1,len(p)))%2
def permutation_unrank(n,rank,even=False):
    if even: rank*=2
    pool=list(range(n)); p=[]
    for j in range(n,0,-1):
        f=math.factorial(j-1);d,rank=divmod(rank,f);p.append(pool.pop(d))
    if even and permutation_parity(p):p[-2],p[-1]=p[-1],p[-2]
    return p
def action(model,key,a,n=83,A=27):
    """Site pull map U=T o C: Dnew[i]=Dold[U(i)]."""
    u,v,q=key; t=list(range(n)); bank=[3*i for i in range(A)]
    def swap(i,j):t[bank[i]],t[bank[j]]=t[bank[j]],t[bank[i]]
    if model=='SD_SWAP': swap((a+u)%A,(2*a+v)%A)
    elif model=='RAIL3':
        if a:
            x,y,z=[bank[(a+u+d)%A] for d in (0,1,v+2)]
            t[x],t[y],t[z]=y,z,x
    elif model=='FOLD4':
        if a:
            c=(a+u)%A
            swap(c,(c+v)%A);swap((c+2*v)%A,(c+3*v)%A)
    else:raise ValueError(model)
    return [t[(i+1)%n] for i in range(n)]
def encode(model,key,text,n=83,A=27):
    actions=[action(model,key,a,n,A) for a in range(A)];ans=[]
    for row in text:
        deck=[(i+key[2])%n for i in range(n)];out=[]
        for a in row:
            out.append(deck[3*a]);deck=[deck[x] for x in actions[a]]
        ans.append(out)
    return ans
def decode(model,key,cipher,n=83,A=27):
    actions=[action(model,key,a,n,A) for a in range(A)];ans=[]
    for row in cipher:
        deck=[(i+key[2])%n for i in range(n)];plain=[]
        for y in row:
            matches=[a for a in range(A) if deck[3*a]==y]
            if len(matches)!=1:return None
            a=matches[0];plain.append(a);deck=[deck[x] for x in actions[a]]
        ans.append(plain)
    return ans
def catalogue():
    # NEW is narrowly the complete recipe relative to the pinned local ledger.
    rows=[
      ('SD_SWAP','square-dance caller','NEW','S83',60507,
       'u,v=0..26,q=0..82. Swap reader sites3(a+u mod27),3(2a+v mod27), then pull T o C; reset translation q.',
       'Near-class single swaps are prior; unlike M69 there is no seeded shuffle/table and unlike M62 D1 no keyword deck or fixed paired swap rack. The two explicit letter slopes are the paid recipe.'),
      ('SD_TRIT','square-dance caller','EXTENSION','AGL1_81+1+1',6480,
       'Key enumerates all affine resets x->b*x+c over F81,6480 keys. Updates cycle through primitive multiplication,translation by1,identity. Fix81,82; readers0..24,81,82.',
       '1058 affine machines extended to an81-point orbit; same sharp-two obstruction principle, no new abstract family.'),
      ('SD_TRIPLE','square-dance caller','NEW','S3wrS27+1+1',2**24,
       'Key is24-bit mixed-factoradic wreath reset. Updates cycle through within-first-triple cycle/swap and whole-triple cycle/swap; fix81,82. Readers0..24,81,82.',
       '1058 W13C5 has max orbit78; this uses full transitive81-point block wreath and explicit factorial rank, not seeded naming.'),
      ('RAIL3','railway shunting-yard dispatcher','NEW','A83',56025,
       'u=0..26,v=0..24,q=0..82. For a>0 cycle reader indices(a+u),(a+u+1),(a+u+v+2)mod27; a=0 uses identity T. Pull T o C; reset q.',
       'Near-class short cycles are prior; this exact three-site letter-offset construction differs from M62/M69 and974 keyword naming.'),
      ('RAILPAIR','railway shunting-yard dispatcher','NEW','S2wrS41+1',2**24,
       'Key is24-bit mixed-factoradic wreath reset. Updates first-pair flip plus whole-pair cycle/swap; fix82. Readers0..25,82.',
       'Full82-point imprimitive pair action replaces1058 orbit42/78 recipes; the24-bit factoradic reset is fixed, not a free naming table.'),
      ('RAILRING','railway shunting-yard dispatcher','EXTENSION','D82+1',164,
       'Key enumerates82 rotations and two orientations. Updates alternate rotation+1 and reflection on0..81,fix82; readers0..25,82.',
       '1058 D83 changed to82+1; dihedral mechanism is explicitly inherited.'),
      ('WALL9','mahjong wall builder','NEW','S9wrS9+1+1',2**24,
       'Key is24-bit mixed-factoradic wreath reset. Updates cycle through first-nine cycle/swap and whole-nine block cycle/swap; fix81,82; readers0..24,81,82.',
       'A full81-point9x9 wreath is distinct from1058 W13C5 and from keyword/seeded83-card naming.'),
      ('WALL81','mahjong wall builder','EXTENSION','S81+1+1',2**24,
       'Key is first2^24 lex factoradic81-permutations. Updates alternate81-cycle and(0,1),fix81,82; readers0..24,81,82.',
       'Bounded initial-deck prior inherited from M62/M69; factoradic prefix rather than PRNG is only a disclosed extension.'),
      ('WALL82','mahjong wall builder','NEW','S82+1',2**24,
       'Key is first2^24 lex factoradic82-permutations. Updates cycle through82-cycle,(0,1),and reversed even/odd wall deal; fix82; readers0..25,82.',
       'Explicit82-point parity-wall deal with one fixed visible marker differs from full83-card keyword/seeded machines; no abstract-group novelty.'),
      ('FOLD4','bookbinder imposing folded signatures','NEW','A83',40338,
       'u=0..26,v in unitsmod27,q=0..82. For a>0 swap reader-index pairs(c,c+v),(c+2v,c+3v),c=a+u mod27; a=0 identity. Pull T o C; reset q.',
       'Double swaps are prior, including near-class k2. The unit-stride four-page letter-controlled imposition, numeric reset and whole-domain consumer are this scoped-new recipe.'),
      ('FOLDMOB','bookbinder imposing folded signatures','EXTENSION','PGL2_81+1',531360,
       'Key enumerates normalized nonsingular2x2 matrices over F81 modulo scalars. Updates x+1,primitive*x,1/x on P1(F81),fix82; readers0..25,82.',
       'Projective/Mobius group register is inherited;82+1 orbit is a focused extension.'),
      ('FOLDA81','bookbinder imposing folded signatures','EXTENSION','A81+1+1',2**24,
       'Key is first2^24 even lex factoradic81-permutations. Updates81-cycle and(0,1,2),fix81,82; readers0..24,81,82.',
       'Parity-restricted factoradic reset is an extension of initial-deck priors, not a new deck principle.')]
    return [dict(id=i,persona=p,novelty=new,group=g,whole_keys=k,bits=math.log2(k),recipe=r,nearest_prior=prior) for i,p,new,g,k,r,prior in rows]

# The other nine recipes are fully specified at the group/action level. Their
# canonical reset enumeration and generator construction are executable here.
def wreath_element(b,k,rank):
    internal=[]
    for _ in range(k): rank,r=divmod(rank,math.factorial(b));internal.append(permutation_unrank(b,r))
    block=permutation_unrank(k,rank)
    return [b*block[j]+internal[j][x] for j in range(k) for x in range(b)]
def wreath_generators(b,k):
    n=b*k;gs=[]
    for kind in range(4):
        p=list(range(n))
        if kind==0:
            for x in range(b):p[x]=(x+1)%b
        elif kind==1:p[0],p[1]=1,0
        elif kind==2:p=[b*((j+1)%k)+x for j in range(k) for x in range(b)]
        else:
            for x in range(b):p[x],p[b+x]=p[b+x],p[x]
        gs.append(p)
    return gs
def gf_add(x,y):return sum(((x//3**i+y//3**i)%3)*3**i for i in range(4))
def gf_mul(x,y):
    p=[0]*7
    for i in range(4):
        for j in range(4):p[i+j]=(p[i+j]+(x//3**i%3)*(y//3**j%3))%3
    # x^4+x+2; field validity and primitive element checked before use.
    for i in range(6,3,-1):
        p[i-4]=(p[i-4]-2*p[i])%3;p[i-3]=(p[i-3]-p[i])%3
    return sum(p[i]*3**i for i in range(4))
def gf_power(x,n):
    z=1
    while n:
        if n&1:z=gf_mul(z,x)
        x=gf_mul(x,x);n//=2
    return z
def other_recipe(model,key):
    row=next(x for x in catalogue() if x['id']==model);g=row['group']
    if 'wr' in g:
        b,k={'SD_TRIPLE':(3,27),'RAILPAIR':(2,41),'WALL9':(9,9)}[model]
        n=b*k;reset=wreath_element(b,k,key);gens=wreath_generators(b,k)
    elif model in ['WALL81','WALL82','FOLDA81']:
        n=82 if model=='WALL82' else 81;even=model=='FOLDA81'
        reset=permutation_unrank(n,key,even);cycle=[(i+1)%n for i in range(n)];p=list(range(n))
        if even:p[:3]=[1,2,0]
        else:p[:2]=[1,0]
        gens=[cycle,p]
        if model=='WALL82':gens.append(list(reversed(list(range(0,n,2))+list(range(1,n,2)))))
    elif model=='RAILRING':
        n=82;rotation,flip=divmod(key,2);reset=[(rotation+(-i if flip else i))%n for i in range(n)]
        gens=[[(i+1)%n for i in range(n)],[(-i)%n for i in range(n)]]
    else:
        primitive=next(x for x in range(2,81) if len({gf_power(x,i) for i in range(80)})==80)
        assert all(gf_power(x,80)==1 for x in range(1,81))
        n=81 if model=='SD_TRIT' else 82
        mul=[gf_mul(primitive,x) for x in range(81)];add=[gf_add(x,1) for x in range(81)]
        if model=='SD_TRIT':
            b,c=divmod(key,81);reset=[gf_add(gf_mul(b+1,x),c) for x in range(81)];gens=[mul,add,list(range(81))]
        else:
            if key<81*81*80:
                bc,e=divmod(key,80);b,c=divmod(bc,81);a=1;d=gf_add(gf_mul(b,c),e+1)
            else:
                cd,d=divmod(key-81*81*80,81);a,b,c=0,1,cd+1
            reset=[]
            for x in range(82):
                top=a if x==81 else gf_add(gf_mul(a,x),b)
                bot=c if x==81 else gf_add(gf_mul(c,x),d)
                reset.append(81 if not bot else gf_mul(top,gf_power(bot,79)))
            gens=[add+[81],mul+[81],[81 if x==0 else 0 if x==81 else gf_power(x,79) for x in range(82)]]
    reset+=list(range(n,83));gens=[p+list(range(n,83)) for p in gens]
    bank=list(range(25))+[81,82] if n==81 else list(range(26))+[82]
    return reset,[gens[a%len(gens)] for a in range(27)],bank
