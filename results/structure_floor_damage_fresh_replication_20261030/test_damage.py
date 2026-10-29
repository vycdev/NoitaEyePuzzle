import copy
from damage import kernel,damage,order,protection
h={'i':0,'j':1,'start':0,'end':4,'other_start':0,'other_end':4,'length':4}
p=[[1,2,1,3],[4,5,4,6]]+[[20+i] for i in range(7)]
assert kernel(p,h)
a,l,b=damage(p,[h],12,(1,1));assert b==[0] and l[0]['status']=='broken' and kernel(p,h) and not kernel(a,h)
a,l,b=damage(p,[h,h],12,(1,1));assert len(b)==2 and [x['status'] for x in l]==['broken','already_broken']
a,l,b=damage(p,[],12,(3,4));assert (a,l,b)==(p,[],[])
assert order(12,20)==order(12,20) and sorted(order(12,20))==list(range(20))
q=copy.deepcopy(p);q[1]=q[0][:];assert protection(q)[:2]==[4,4]
a,l,b=damage(q,[h],12,(1,1));assert l[0]['status']=='UNBREAKABLE' and a==q
print('PASS: basic kernel, selection, protected boundary and overlap controls')
