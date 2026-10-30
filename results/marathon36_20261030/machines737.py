"""Explicit deck gather implementation; fixtures, never natural-source fitting."""
from common737 import *
import random,copy

IDS=[r['id'] for r in load(D/'CATALOG.json')]
def compose(p,q):return [p[q[x]] for x in range(len(p))]
def inv(p):return [p.index(i) for i in range(len(p))]
def shift(n,c):return [(i+c)%n for i in range(n)]
def key(id,n=17,A=2,mode='identity',seed=737000000):
    assert id in IDS and 2<=A<=n//2
    if id=='THREE_BANK_TURNSTILE' and 3*A>n:raise ValueError('INVALID_CHANNEL:3A>N')
    I=list(range(n));deck=I.copy()
    if mode=='active':random.Random(seed).shuffle(deck)
    def table(j):
        v=I.copy()
        if mode=='active' and j:
            if j%2:v[0],v[1]=v[1],v[0]
            else:
                q=[A,A+1,A+2];v[q[0]],v[q[1]],v[q[2]]=q[1],q[2],q[0]
                if A>=3:v[0],v[1],v[2]=1,2,0
        return v
    k=dict(id=id,n=n,A=A,deck=deck,c=n//2,T=[table(j) for j in range(3)],P=[table(j) for j in range(A)],pair=[[table(h*A+a+1) if h>a else I.copy() for a in range(A)] for h in range(A)],q0=0,fixture_mode=mode,fixture_seed=seed)
    if id=='TWO_BANK_INVOLUTION':
        k['P']=[I.copy() for _ in range(A)]
        if mode=='active':
            for j in range(1,A):
                k['P'][j][0],k['P'][j][2]=2,0
                k['P'][j][1],k['P'][j][3],k['P'][j][5]=3,5,1
    if id=='CENTRAL_TRANSLATIONS':k['q0']=0 if mode=='identity' else seed%n;k['deck']=shift(n,k['q0'])
    return k

def initial(k):return dict(D=k['deck'].copy(),u=0,Q=list(range(k['n'])),h=[0,0,0],prev=0,p=0,q=k['q0'])
def read(k,s,a):
    if k['id']=='THREE_BANK_TURNSTILE':return s['p']*k['A']+a
    if k['id']=='TWO_BANK_INVOLUTION':return 2*a
    return a
def emit(k,s,a):return s['D'][read(k,s,a)]
def advance(k,s,a):
    n=k['n'];I=list(range(n));V=I;id=k['id'];L=None;U=None
    if id in ('FRAME_IDLE','FRAME_SUM'):
        s['u']=(s['u']+a)%3
        if a==0:V=k['T'][s['u']];s['u']=0
        U=V if id=='FRAME_IDLE' else compose(shift(n,k['c']),V)
    elif id=='FRAME_PRODUCT':
        if a==0:V=s['Q'];s['Q']=I
        else:s['Q']=compose(s['Q'],k['P'][a])
        U=compose(shift(n,k['c']),V)
    elif id=='SUFFIX_SHUTTER':
        if a==0:V=k['T'][(s['h'][0]+2*s['h'][1]+s['h'][2]+a)%3]
        s['h']=s['h'][1:]+[a];U=compose(shift(n,k['c']),V)
    elif id=='DESCENT_SHUTTER':
        V=k['pair'][s['prev']][a] if s['prev']>a else I
        s['prev']=a;U=compose(shift(n,k['c']),V)
    elif id=='CAGE_COMMUTATOR':
        H=k['P'][s['prev']];P=k['P'][a]
        V=compose(compose(compose(inv(H),inv(P)),H),P)
        s['prev']=a;U=compose(shift(n,k['c']),V)
    elif id=='TWO_BANK_INVOLUTION':
        H=[x^1 if x<n-1 else x for x in range(n)]
        V=k['P'][a];U=compose(H,V)
    elif id in ('LEFT_CYCLIC','LEFT_DIHEDRAL'):
        V=k['P'][a];U=compose(shift(n,k['c']),V)
        L=shift(n,a+1) if id=='LEFT_CYCLIC' else [(a-x)%n for x in range(n)]
    elif id=='CONJUGATE_ONLY':L=shift(n,a+1);U=shift(n,-a-1)
    elif id=='CENTRAL_TRANSLATIONS':s['q']=(s['q']+k['c'])%n;s['D']=shift(n,s['q']);return
    elif id=='THREE_BANK_TURNSTILE':s['p']=(s['p']+1)%3;return
    else:raise AssertionError(id)
    s['D']=compose(s['D'],U)
    if L is not None:s['D']=compose(L,s['D'])

def codec(k,w,decode=False,state=None):
    s=copy.deepcopy(state) if state is not None else initial(k);out=[]
    for x in w:
        if decode:
            bank=[emit(k,s,a) for a in range(k['A'])]
            assert len(set(bank))==k['A'];a=bank.index(x);out.append(a)
        else:a=x;assert 0<=a<k['A'];out.append(emit(k,s,a))
        advance(k,s,a)
    return out,s

def chart(k,s):
    if k['id']!='THREE_BANK_TURNSTILE':return s['D']
    p=s['p'];a=k['A'];n=k['n']
    H=[((x//a+p)%3)*a+x%a if x<3*a else x for x in range(n)]
    return compose(s['D'],H)

def gaps(bodies):
    counts=[sum(s[t]==s[t+g] for s in bodies for t in range(max(0,len(s)-g))) for g in range(2,13)]
    opp=[sum(max(0,len(s)-g) for s in bodies) for g in range(2,13)]
    O=sum(counts[1::2]);V=sum(counts[::2])
    return dict(counts=counts,opportunities=opp,O=O,V=V,Omega=O/(O+V) if O+V else None)
