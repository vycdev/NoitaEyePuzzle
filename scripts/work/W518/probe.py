from replay import *
from support import possible

def active(w):
    # Transform five-way tables to binary tables
    return [m for m in sorted(set(w)) if any(len({tuple(sorted((v>=5,v%5==0) for v in table)) for table in possible(w,m,d)})>1 for d in range(3))]

if __name__=='__main__':
    for j,a,w in source():
        M=active(w)
        print(j,a,count(w),M,math.prod(math.factorial(w.count(m)) for m in M))
