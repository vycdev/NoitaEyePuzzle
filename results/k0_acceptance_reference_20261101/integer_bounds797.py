"""Independent directed decimal mantissa arithmetic using Python integers only.

A pair (m,e) denotes the exact rational m*10**e. Every truncation is directed.
No Decimal exponentiation, logarithm or marginal kernel is called.
"""
P=125
def norm(m,e,up):
    if not m:return (0,0)
    shift=max(0,len(str(m))-P)
    if shift:
        d=10**shift;m=(m+d-1)//d if up else m//d;e+=shift
    return m,e
def mul(x,y,up):return norm(x[0]*y[0],x[1]+y[1],up)
def rational(n,d,up):
    if not n:return 0,0
    e=len(str(n))-len(str(d))-P
    if e<0:n*=10**(-e)
    else:d*=10**e
    return norm((n+d-1)//d if up else n//d,e,up)
def power(n,d,k,up):
    base=rational(n,d,up);out=(1,0)
    while k:
        if k&1:out=mul(out,base,up)
        k>>=1
        if k:base=mul(base,base,up)
    return out
def scientific(v):return str(v[0])+'e'+str(v[1])
def decimal_parts(s):
    from decimal import Decimal
    t=Decimal(s).as_tuple();assert not t.sign
    return int(''.join(map(str,t.digits))),t.exponent
def product_strings(xs,up):
    out=(1,0)
    for x in xs:out=mul(out,decimal_parts(x),up)
    return scientific(out)
