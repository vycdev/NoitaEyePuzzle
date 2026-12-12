"""Rebuild source, draws and statistics without importing the producer."""
from collections import Counter
import itertools
import json
import math
from pathlib import Path
import random
import re

import numpy as np
from scipy.stats import binom

BASE = Path("results/work/W489")
TEMP = Path("generated/work_W489")
LOG = np.log2(np.arange(1, 200001))
MM = math.log2(math.e)/2


def occupancy(counts):
    # f[k] is the number of bins with occupancy k.
    f = np.bincount(counts)[1:]
    k = np.arange(1,len(f)+1)
    n = k @ f
    return LOG[n-1] - ((k*f) @ LOG[:len(k)])/n, f.sum()


def replay(x):
    h,w = occupancy(np.bincount(x))
    hp,p = occupancy(np.bincount(x[:-1]))
    hj,j = occupancy(np.bincount(41*x[:-1]+x[1:]))
    return np.array([h,h+MM*(w-1)/len(x),hj-hp,hj-hp+MM*(j-p)/(len(x)-1)])


def pair_pmf(n, a, b, same):
    """DFT evaluations of the exact probability generating polynomial of N_ab.
    State indicates that last token is a. Mark every a->b edge with z.
    The two-state transfer has trace 1+[a=b]a(z-1);
    det=-ab(z-1) off diagonal, a(1-a)(z-1) on diagonal.
    Hence F0=F1=1, Fk=trace F(k-1)-det F(k-2).
    """
    t = np.fft.fft(np.eye(1,n,1)[0])-1
    trace = 1+np.outer(same*a,t)
    det = np.outer(a*(same-b),t)
    disc = np.sqrt(trace**2-4*det)
    assert np.min(np.abs(disc)) > 1e-6
    r,s = (trace+disc)/2, (trace-disc)/2
    pgf = ((1-s)*r**n - (1-r)*s**n)/disc
    law = np.fft.ifft(pgf)
    assert np.max(np.abs(law.imag)) < 1e-12 and law.real.min() > -1e-12
    assert np.max(np.abs(law.real @ np.arange(n)-(n-1)*a*b)) < 1e-8
    return law.real


def exact(n, p):
    def expected(law):
        m = law.shape[1]-1
        k = np.arange(1,m+1)
        return (law[:,1:].sum(axis=0) @ (k/m*np.log2(m/k)), (1-law[:,0]).sum())
    h,w = expected(binom.pmf(np.arange(n+1),n,p[:,None]))
    hp,prev = expected(binom.pmf(np.arange(n),n-1,p[:,None]))
    a,b = np.indices((len(p),len(p))).reshape(2,-1)
    hj,edges = expected(pair_pmf(n,p[a],p[b],a==b))
    return np.array([h,h+(w-1)*MM/n,hj-hp,hj-hp+(edges-prev)*MM/(n-1)])


def tiny():
    diff = 0
    for p in (np.array([.31,.69]),np.array([.17,.23,.60])):
        for n in range(2,9):
            avg = sum(replay(np.array(x))*np.prod(p[list(x)])
                      for x in itertools.product(range(len(p)),repeat=n))
            diff = max(diff,max(abs(avg-exact(n,p))))
    assert diff < 1e-11
    return diff


def read_source(lang):
    name = "english_pg5186" if lang=="EN" else "finnish_pg7000"
    raw = Path(f"data/reference_texts/kalevala_{name}.txt").read_bytes().decode()
    run = 0
    title = False
    body = False
    words, verse = [], []
    pos = 0
    for line in raw.splitlines(True):
        text = line.strip()
        if text.startswith("*** END"):
            break
        if not body:
            body = text.startswith("*** START")
            pos += len(line)
            continue
        tokens = [(x.group().lower(),pos+x.start(),pos+x.end()) for x in
                  re.finditer("[a-zA-Z]+" if lang=="EN" else "[ÄÖÅäöåA-Za-z]+",line)]
        words.extend(x[0] for x in tokens)
        if text=="EPILOGUE" and run==50:
            run = -100
        elif (lang=="FI" and text.endswith(" runo") and len(text.split())==2
              or lang=="EN" and re.fullmatch("RUNE [A-Z]+[.]",text)):
            run += 1
            title = lang=="EN"
        elif title:
            title = False
        elif run>0 and text!="BOOK II":
            verse.extend((w,run,l,r) for w,l,r in tokens)
        pos += len(line)
    assert max(x[1] for x in verse)==50
    return words, verse


def ranked(words):
    freq = Counter(words)
    first = {w:i for i,w in reversed(list(enumerate(words)))}
    return sorted(freq,key=lambda w:(-freq[w],first[w]))[:41]


def main():
    result = json.loads((BASE/"calibration.json").read_text())
    rows = dict(tiny_max_error=tiny())
    rng = random.Random(20261203489)
    maxerr = 0
    for lang in ("EN","FI"):
        words, verse = read_source(lang)
        for mode in ("split","historical"):
            tag = lang+"_"+mode
            meta = result[tag]
            vocab = ranked(words if mode=="historical" else [x[0] for x in verse if x[1]<26])
            assert vocab == meta["vocabulary"]
            offsets = np.array([(vocab.index(w),i,r,l,h) for i,(w,r,l,h) in enumerate(verse)
                                if w in vocab and r>=26])
            assert np.array_equal(offsets,np.loadtxt(BASE/(tag+".tsv"),skiprows=1))
            x = offsets[:,0]
            assert max(abs(replay(x)[::2]-[meta["H0"],meta["H1"]]))<1e-12
            p = np.bincount(x,minlength=41)/len(x)
            for n in (110,300,1027):
                name = f"{tag}_{n}"
                s = np.array([rng.randint(0,len(x)-n) for _ in range(1000)])
                e = s+n-1
                spans = np.loadtxt(TEMP/(name+".tsv"),dtype=int)
                assert np.array_equal(spans,np.c_[s,offsets[s,1],offsets[e,1]+1,
                                            offsets[s,3],offsets[e,4],offsets[s,2],offsets[e,2]])
                ids = np.fromfile(TEMP/(name+".idx"),dtype="<u2").reshape(1000,n)
                assert all(i==rng.choice(range(len(x))) for i in ids.ravel().tolist())
                values = np.array([replay(sample) for sample in
                                   itertools.chain((x[i:i+n] for i in s),x[ids])])
                saved = np.fromfile(TEMP/(name+".est"),dtype="<f8").reshape(2000,4)
                maxerr = max(maxerr,float(np.abs(saved-values).max()))
                assert maxerr < 1e-11
                for k,kind in enumerate(("contig","iid")):
                    for j,label in enumerate(("H0","H0_MM","H1","H1_MM")):
                        r = meta[str(n)][kind][label]
                        denom = math.log2(41)-values[k*1000:(k+1)*1000,j]
                        assert np.sum(denom<=0)==r["nonpositive"]
                        lens = math.log2(math.factorial(83))/denom[denom>0]
                        a,b,c = np.percentile(lens,[5,50,95])
                        assert max(abs(np.array(r["L"])-[a,b,c])) < 1e-6
                        assert r["material"] == (abs(b/r["Lref"]-1)>=.1 or c/a>=2)
                theory = exact(n,p)
                iid = values[1000:]
                z = (iid.mean(axis=0)-theory)/iid.std(axis=0,ddof=1)*math.sqrt(1000)
                assert np.max(abs(z))<6
                rows[name] = dict(expected=theory.tolist(),delta_se=z.tolist())
                print(name, theory.round(5), z.round(3),flush=True)
    rows["max_error"] = maxerr
    (BASE/"replay.json").write_text(json.dumps(rows,indent=1)+"\n")


if __name__=="__main__":
    main()
