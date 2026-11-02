print('869_REFINE_ENTRY',flush=True)
import sys,faulthandler;faulthandler.enable()
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common869 import *
from codec869 import *
from kernel869 import *
import numpy as np
clock('stage2_refine_before');out=read(D/'EXACT_CANDIDATES.json')['candidates']
for A in [27,30]:
 z=[x for x in out if x['A']==A]
 def loss(g):return sum(max(0,lo-v,v-hi)**2 for v,lo,hi in zip(g[:3],[2,3,18],[8,15,34]))
 for x in sorted(z,key=lambda x:loss(x['mean_exact_spectrum']))[:5]:print(canon(dict(A=A,kind=x['kind'],d=x['spec']['d'],r=x['spec']['r'],gaps=x['mean_exact_spectrum'],loss=loss(x['mean_exact_spectrum']))),flush=True)
