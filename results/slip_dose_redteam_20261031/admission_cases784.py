print('784_ADMISSION_CASES_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter784 import *
import independent784 as IN
import ctypes as C
def get(S,library):
    lib=C.CDLL(str(G/library));lib.discover784.argtypes=[C.POINTER(C.c_int),C.POINTER(IN.Hit),C.c_int];h=(IN.Hit*4096)();n=lib.discover784(T.R.ints(sum(S,[])),h,4096);assert n>=0
    return {(a.i,a.j,a.s,a.t,a.u,a.v) for a in h[:n]}
patterns=[('length24',[0,1,2,0,3,4,1,5,6,7,2,8,9,3,10,11,4,12,13,5,14,15,6,16],False,True),('eleven_distinct',list(range(11))*2+[0,1,2],False,True),('literal_over_quarter',[0,1,2,0,3,4,0,5,6,0,7,8,0,9,10,0,11,12,0,13,14,0,15,16,17,18,19,20],True,False)]
rng=T.np.random.default_rng(784095000);out=[]
for name,pattern,wantold,wantnew in patterns:
    S=[]
    for n in T.L:
        b=[int(rng.integers(83))]
        for t in range(1,n):
            x=int(rng.integers(82));b.append(x+int(x>=b[-1]))
        S.append(b)
    mapping={x:(0 if name=='literal_over_quarter' and x==0 else x+37) for x in set(pattern)};start=40;end=start+len(pattern)
    S[0][start:end]=pattern;S[1][start:end]=[mapping[x] for x in pattern]
    S[0][start-1]=pattern[2];S[1][start-1]=mapping[pattern[1]];S[0][end]=pattern[0];S[1][end]=mapping[pattern[1]]
    for body in [0,1]:
        for t in [start-2,end+1]:
            S[body][t]=next(x for x in range(83) if x!=S[body][t-1] and x!=S[body][t+1])
    assert all(a!=b for s in S for a,b in zip(s,s[1:]))
    key=(0,1,start,end,start,end);old=key in get(S,'independent784.dylib');new=key in get(S,'independent784_repaired.dylib');assert (old,new)==(wantold,wantnew),(name,old,new)
    out.append({'case':name,'length':len(pattern),'distinct':len(set(pattern)),'repeated_occurrences':len(pattern)-len(set(pattern)),'literal':sum(x==mapping[x] for x in pattern),'initial_admitted':old,'correct_admitted':new,'pair':[pattern,[mapping[x] for x in pattern]],'boundary':[S[0][start-1],S[1][start-1],S[0][end],S[1][end]],'zero_doubles':True})
write(D/'LATE_ADMISSION_MINIMAL_CASES.json',{'utc':utc(),'status':'LATE_DESCRIPTIVE_COUNTER_FIXTURES','no_new_machine_or_cohort_cipher':True,'cases':out,'all_pass':True})
checkpoint('late_admission_cases',cases=len(out))
