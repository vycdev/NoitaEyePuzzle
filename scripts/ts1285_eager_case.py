"""One predeclared eager-row case under the original diagnostic stage clock."""
from ts1285_run import *
if __name__=='__main__':
 m=int(sys.argv[1]);assert m in (83,62);clock('stage1_eager_'+str(m))
 assert time.monotonic()-read(R/'STAGE1_STARTED.json')['monotonic']<2940
 p=dict(read(G/'inputs'/('FI'+str(m)+'.json')),cap=600,toggle='eager_products',saved_soft=str(G/'outputs'/('diag_FI'+str(m)+'.json')))
 call('eager_FI'+str(m),p,'diagnostic');checkpoint('STAGE1_EAGER_'+str(m))
