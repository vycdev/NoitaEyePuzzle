"""Exact integer Poisson-binomial polynomial and paired sign test."""
from fractions import Fraction as F
import math,hashlib

def poisson_binomial(probs,wins):
    counts=[1];den=1
    for q in probs:
        a,b=q.numerator,q.denominator;nxt=[0]*(len(counts)+1)
        for i,v in enumerate(counts):nxt[i]+=v*(b-a);nxt[i+1]+=v*a
        counts=nxt;den*=b
    lower=F(sum(counts[:wins+1]),den);upper=F(sum(counts[wins:]),den)
    return dict(expected=float(sum(probs,F(0))),realised=wins,lower=lower,upper=upper,two_sided=min(F(1),2*min(lower,upper)))
def compact_tail(q):return dict(value=float(q),exact_fraction_sha256=hashlib.sha256(str(q).encode()).hexdigest(),numerator_bits=q.numerator.bit_length(),denominator_bits=q.denominator.bit_length())
def compact_calibration(probs,wins):
    x=poisson_binomial(probs,wins)
    for name in ('lower','upper','two_sided'):x[name]=compact_tail(x[name])
    return x
def sign_test(better,worse):
    n=better+worse;q=F(1) if n==0 else min(F(1),2*F(sum(math.comb(n,i) for i in range(min(better,worse)+1)),2**n))
    return dict(better=better,worse=worse,discordant=n,p_two_sided=str(q))
