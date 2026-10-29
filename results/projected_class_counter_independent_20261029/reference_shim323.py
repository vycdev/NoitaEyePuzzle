from counter323 import bank
def actions(n,reads,a):return [list(t) for t in bank(n,len(reads),a)]
def inv(t):return [t.index(i) for i in range(len(t))]
def reader(p,h,a):return p['reads'][a if p['mode']=='K0' else (sum(h)-a)%len(p['reads'])]
