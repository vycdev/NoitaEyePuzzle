"""Average matched controls analytically. Conjugate slot coordinates, not maps."""
from benchmark import (ALPH, CUT, D, FAMS, ID, LANG, N, OUT, REST, W,
                       dump, encrypt, inv, perm, read_books, rng_for, trial)
import csv
import itertools as it
import time

import numpy as np


def orbit(matrix,group):
    """Average simultaneous row/column permutations of group. No self edges."""
    n=len(matrix)
    fixed=np.array(sorted(set(range(n))-set(group)),int)
    group=np.array(group,int)
    out=matrix.copy().astype(float)
    cross=matrix[np.ix_(fixed,group)].mean(axis=1)
    out[np.ix_(fixed,group)]=cross[:,None]
    out[np.ix_(group,fixed)]=cross[None,:]
    block=matrix[np.ix_(group,group)]
    out[np.ix_(group,group)]=(block.sum()-np.trace(block))/(len(group)*(len(group)-1))
    # Scores are evaluated only on distinct pairs.
    np.fill_diagonal(out,0.)
    return out


def exhaust():
    n=6
    weights=np.outer(np.arange(n),np.arange(n))+np.arange(n)[:,None]+np.arange(n)[None,:]
    first=list(range(4))
    second=list(range(2,6))
    def perms(s):
        for vals in it.permutations(s):
            p=np.arange(n)
            p[s]=vals
            yield p
    variants=[]
    for p in perms(first):
        for q in perms(second):
            variants.append(weights[np.ix_(p[q],p[q])])
    x=np.mean(variants,axis=0)
    np.fill_diagonal(x,0.)
    assert np.allclose(x,orbit(orbit(weights,first),second))
    # Four slots, two ordered readers and disjoint images. Compare the
    # whole ciphertext multiset on a nonconstant word under all 24 starts.
    k=4
    banks=[]
    for readers in it.permutations(range(k),2):
        for s in it.permutations(range(k)):
            if not set(readers).intersection(s[r] for r in readers):
                banks.append((readers,s))
    def outputs(start):
        out=[]
        for readers,s in banks:
            d=start
            line=[]
            for a in [0,1,1,0,1,0,0]:
                line.append(d[readers[a]])
                d=tuple(d[i] for i in s)
            out.append(tuple(line))
        return sorted(out)
    ref=outputs(tuple(range(k)))
    assert all(outputs(p)==ref for p in it.permutations(range(k)))
    return dict(compound_permutations=len(variants),tiny_banks=len(banks),tiny_starts=24)


def check_conjugate(text,read,rows,ctrl,fi,li,r,path):
    # g maps each old slot to a new one. New deck d'(g(x))=d(x)
    # and new row q'(g(x))=g(q(x)).
    if fi<2:
        n=len(read)+1
        g=ID[:n]+bytes(n+j for j in perm(rng_for(2,fi,li,r),83-n))
    else:
        g=D.translate(inv(ctrl)+REST)
    gi=inv(g)
    translated=[gi.translate(row+REST).translate(g+REST) for row in rows]
    new_read=read.translate(g+REST)
    new_D=gi.translate(D+REST)
    if fi<2:
        assert read==new_read and g[0]==0
        if fi==0:
            # Remove the swap of reader with top. All rows must agree.
            assert len({q.translate(bytes(0 if x==s else s if x==0 else x for x in ID)+REST)
                        for s,q in zip(read,translated)})==1
    else:
        assert new_D==ctrl
    assert encrypt(new_D,new_read,translated,text,fi<2)==[line.translate(D+REST) for line in path]


def analyze():
    start=time.monotonic()
    report={'exhaustive':exhaust(),'cells':{}}
    slots=list(D)
    direct=W[np.ix_(slots,slots)]
    rand=orbit(direct,range(74))
    report['random_label_mean']=817*(W.sum()-np.trace(W)).item()/(83*82)
    books=read_books()
    with (OUT/'pairs.csv').open() as f:
        csvrows=iter(csv.DictReader(f))
        for fi,fam in enumerate(FAMS):
            for li,lang in enumerate(LANG):
                key=fam+'_'+lang
                group=range(83) if fi>=2 else range(len(ALPH[li])+1,83)
                arrays=np.stack([direct,rand,orbit(direct,group),orbit(rand,group)])
                means=[]
                for r in range(N):
                    row=next(csvrows)
                    assert row['mechanism']==fam and row['language']==lang and int(row['replicate'])==r
                    text,read,rows,ctrl=trial(books,fi,li,r)
                    path=encrypt(ID,read,rows,text,fi<2)
                    if r<32:
                        check_conjugate(text,read,rows,ctrl,fi,li,r,path)
                    a=np.frombuffer(b''.join(path[i][k-1:-1] for i,k in CUT.items()),'u1')
                    b=np.frombuffer(b''.join(path[i][k:] for i,k in CUT.items()),'u1')
                    assert len(a)==817 and np.all(a!=b)
                    d,avg,od,oc=arrays[:,a,b].sum(axis=1)
                    assert int(row['D'])==d
                    cards=np.frombuffer(ctrl,'u1')
                    assert W[cards[a],cards[b]].sum()==int(row['control'])
                    means.append([avg,d-avg,od,oc,od-oc])
                vals=np.array(means)
                if fi>=2:
                    assert np.abs(vals[:,-1]).max()<1e-8
                    assert np.allclose(vals[:,2],report['random_label_mean'])
                result={}
                for name,x in zip(['mean_control','raw_minus_mean_control','orbit_D','orbit_control','orbit_delta'],vals.T):
                    result[name]=dict(mean=float(x.mean()),se=float(x.std(ddof=1)/np.sqrt(N)))
                report['cells'][key]=result
                print(key,result['orbit_delta'],flush=True)
        assert not list(csvrows)
    report['seconds']=round(time.monotonic()-start,3)
    dump('symmetry.json',report)


if __name__=='__main__':
    analyze()
