"""New exact TC mass aggregation of the shared N7 integer witness stream."""
import collections,itertools,math,json,subprocess
from fractions import Fraction as Q
from check290 import ROOT,legal,encode,decode,align

def coefficient(state):
    # Fixed bank F=read, three F and four G sites. The shuffle law has
    # binomial crossing choices and uniform within-region permutations.
    c=Q(7836693,500000000); k=state//100; nf=state//10%10; ng=state%10; nx=k-nf-ng
    if k not in range(4) or min(nf,ng,nx)<0:raise ValueError('invalid state')
    shuffle=c**k*(1-c)**(3-k)/Q(math.factorial(3)*math.factorial(4)*math.comb(4,k))
    within_f=(1-c)/7;within_g=2*(1-c)/21;cross=c/12
    # Preimage inside: only 4 cross pairs survive; preimage outside:
    # all but three cross pairs survive. Derive both from pair sums.
    z_inside=4*cross; z_outside=3*within_f+6*within_g+9*cross
    assert z_inside==c/3 and z_outside==1-c/4
    return shuffle*(cross/z_inside)**(3-k)*(within_f/z_outside)**nf*(within_g/z_outside)**ng*(cross/z_outside)**nx/Q(math.comb(7,3))

def canonical(seq):
    table={};return tuple(table.setdefault(x,len(table)) for x in seq)

def split(t,lens):
    it=iter(t);r=[list(itertools.islice(it,n)) for n in lens];assert sum(map(len,r))==len(t);return r

def read_stream(path,p,ct,probability,scorer):
    masses=collections.defaultdict(Q);witnesses={};counts=0;maxerr=0.; q=split(canonical(v for row in ct for v in row),p['lengths'])
    for line in path.read_text().splitlines():
        state,encoded,count,ss,rr,pp=line.split('\t');state=int(state);count=int(count)
        if count<1:raise ValueError('bad count')
        text=tuple(map(int,encoded));s=list(map(int,ss.split(',')));read=list(map(int,rr.split(',')));pairs=list(map(int,pp.split(',')))
        acts=[];factors=[]
        for j in range(3):
            x,y=pairs[2*j:2*j+2];u=s[:];u[x],u[y]=u[y],u[x];acts.append(u);factors.append([[x,y]])
        key={'n':7,'a':3,'m':1,'S':s,'read':read,'F':read[:],'deck':list(range(7)),'actions':acts,'pairs':factors}
        assert legal(key) and encode(key,split(text,p['lengths']))==q and decode(key,q)==split(text,p['lengths'])
        masses[text]+=count*coefficient(state);witnesses.setdefault(text,key);counts+=count
    weights={};sources={}
    for text,mass in sorted(masses.items()):
        bodies=split(text,p['lengths']);source=probability(p,bodies);sources[text]=source
        if source:
            expected=math.log(source.numerator)-math.log(source.denominator)
            actual=scorer.score_text(tuple(map(tuple,bodies)))+math.log(6)
            error=abs(expected-actual);maxerr=max(maxerr,error);assert error<1e-9
            weights[text]=mass*source
    z=sum(weights.values(),Q());post={t:w/z for t,w in weights.items()} if z else {}
    balls={x:sum((v for y,v in post.items() if align([x],[y],3)['distance']<=9),Q()) for x in post}
    upper={x:sum((v for y,v in post.items() if align([x],[y],3)['distance']<=18),Q()) for x in post}
    maximum=max(post.values(),default=Q());maptext=min((x for x,v in post.items() if v==maximum),default=None)
    best=max(balls.values(),default=Q());center=min((x for x,v in balls.items() if v==best),default=None)
    return {'masses':masses,'sources':sources,'post':post,'witnesses':witnesses,'counts':counts,'z':z,'map':maptext,'map_mass':maximum,'center':center,'ball':best,'upper':max(upper.values(),default=Q()),'log_error':maxerr}

def compare(result,oracle):
    old={tuple(v['plaintext']):Q(v['posterior']) for v in oracle['normalized_weights']}
    checks={'weights':result['post']==old,'key_count':result['counts']==oracle['physical_census']['complete_keys'],
      'classes':len(result['masses'])==oracle['complete_plaintext_classes'],'marginal':result['z']==Q(oracle['marginal_named_q_probability']),
      'map':result['map_mass']==Q(oracle['Bayes_class_exact']),'center':result['center']==tuple(oracle['selected_center']),
      'ball':result['ball']==Q(oracle['ball_lower_exact']),'upper':result['upper']==Q(oracle['ball_upper_exact'])}
    return checks
