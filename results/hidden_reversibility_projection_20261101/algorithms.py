"""A enumerates hidden paths. B multiplies emission-filtered state vectors."""
from fractions import Fraction as F
from itertools import product
from recipes import words,fs

def path_law(m,cap=4):
    P=[[F(x) for x in r] for r in m['P']]; rho=list(map(F,m['rho'])); n=len(P)
    out={w:F(0) for w in words() if len(w if w!='~' else '')<=cap}; out['~']=F(1)
    visits=0
    for length in range(1,cap+1):
        count=length+(m['kind']=='edge')
        for path in product(range(n),repeat=count):
            visits+=1; mass=rho[path[0]]
            for i,j in zip(path,path[1:]): mass*=P[i][j]
            if m['kind']=='state': w=''.join(str(m['g'][i]) for i in path)
            else: w=''.join(str(m['e'][i][j]) for i,j in zip(path,path[1:]))
            out[w]+=mass
    return {w:fs(p) for w,p in out.items()},visits

def matrix_law(m,cap=4):
    # No hidden-path list/product, no recurrence or output buffer shared with A.
    n=len(m['P']); kernel=[[F(x) for x in row] for row in m['P']]
    ans={}; operations=0
    for text in words():
        word='' if text=='~' else text
        if len(word)>cap: continue
        if not word: ans[text]='1/1'; continue
        if m['kind']=='state':
            v=[F(m['rho'][i])*int(m['g'][i]==int(word[0])) for i in range(n)]
            for char in word[1:]:
                nxt=[]
                for j in range(n):
                    value=F(0)
                    for i in range(n): value+=v[i]*kernel[i][j]; operations+=2
                    nxt.append(value if m['g'][j]==int(char) else F(0))
                v=nxt
        else:
            v=list(map(F,m['rho']))
            for char in word:
                nxt=[]
                for j in range(n):
                    value=F(0)
                    for i in range(n):
                        if m['e'][i][j]==int(char): value+=v[i]*kernel[i][j]
                        operations+=2
                    nxt.append(value)
                v=nxt
        ans[text]=fs(sum(v))
    return ans,operations
