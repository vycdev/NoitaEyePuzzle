"""Owned1169 source law and geometry; no Eye input imports."""
from tc1177_models import *
import ast
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
OPEN=[24,24,24,5,9,5,20,20,20]
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in(4,6,7,8)and j in(4,6,7,8)else 5
TREE=[(i,j,fork(i,j))for i,j in itertools.combinations(range(9),2)]
COPIES=[(i,54+3*i,j,54+3*j,34)for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34)for i,j in itertools.combinations(range(3,9),2)]
nodes=[n for n in ast.parse((ROOT/'scripts/sd1151_common.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='union_geometry'];assert len(nodes)==1;exec(compile(ast.Module(body=nodes,type_ignores=[]),'sd1151_union_geometry','exec'),globals())
def full_measures(ct):
 c=collections.Counter(sum(ct,[]));N=sum(map(len,ct));m=dict(lengths=list(map(len,ct))==L,forks=sum(next((t for t,(a,b)in enumerate(zip(ct[i],ct[j]))if a!=b),min(len(ct[i]),len(ct[j])))==n for i,j,n in TREE),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,doubles=sum(a==b for row in ct for a,b in zip(row,row[1:])),labels=len(c),pearson=83/N*sum(v*v for v in c.values())-N,max_count=max(c.values()))
 return m,{}
def full_checks(m):return dict(lengths=m['lengths'],forks=m['forks']==36,mask49=m['mask49'],all83=m['labels']==83,no_doubles=m['doubles']==0,flat=m['pearson']<=180 and m['max_count']<=35)
