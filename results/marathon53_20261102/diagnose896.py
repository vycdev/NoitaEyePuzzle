from runtime896 import *
a=source('REAL',896100000,0);wa=CS.literal_windows(a['pt']);b=source('NONE',896200000,0,a);wb=CS.literal_windows(b['pt'])
print('REAL only',set(wa)-set(wb));print('NONE only',set(wb)-set(wa));print('plan counts',len(SB.PLAN['groups']))
print('759 example');p=packet(a,expand(sample('B2',896110000,a['A'])),'B2',0,'diagnostic','REAL',True);q=null759(p,896120000);print(q['row']['geometry_attempts'])
