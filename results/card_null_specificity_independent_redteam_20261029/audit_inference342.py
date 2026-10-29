from inference342 import sign_test, holm, containment
from math import inf
x=sign_test([(1,1),(2,1),(1,2),(None,0),(inf,inf),(inf,2)])
assert (x['positive'],x['negative'],x['ties'],x['missing'])==(2,1,2,1)
assert sign_test([(4,4)]*128)['p']==1
assert holm([.001,.01,1])==[.003,.02,1]
y=containment([None,0,1,inf],1)
assert (y['valid'],y['missing'],y['infinite'],y['below'],y['equal'],y['above'],y['contains'])==(3,1,1,1,1,1,True)
print('sign, Holm, self-pair, missing and infinity smoke checks pass')
