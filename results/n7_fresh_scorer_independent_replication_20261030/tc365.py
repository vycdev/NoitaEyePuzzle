"""N7 factorized TC key prior, by conditional pair probabilities."""
from fractions import Fraction as Q
from math import factorial,comb

def coefficient(k,nf,ng):
    if k not in range(4) or min(nf,ng,k-nf-ng)<0:raise ValueError('coefficient state')
    c=Q(7836693,500000000)
    pf=(1-c)/7
    pg=2*(1-c)/21
    px=c/12
    shuffle=(c**k*(1-c)**(3-k))/(factorial(3)*factorial(4)*comb(4,k))
    inside=4*px
    outside=3*pf+6*pg+9*px
    return shuffle/Q(35)*(px/inside)**(3-k)*(pf/outside)**nf*(pg/outside)**ng*(px/outside)**(k-nf-ng)
