"""Independent label-location scatter simulator, including context gate."""
from physical214 import Machine as DP,block_witnesses
import hashlib,json
class Machine(DP):
    def __init__(self,k):
        self.original=k
        if k['id']=='GX':
            A=len(k['read']);order=sorted(range((A+1)**2),key=lambda x:(hashlib.sha256(json.dumps([229000000,'gate',k['trial'],x],separators=(',',':')).encode()).hexdigest(),x))
            assert sorted(order[:len(order)//2])==k['gate_dp'];self.gates=set(k['gate_dp']);self.tc=k['tc_actions']
            super().__init__({**k,'id':'DP2'})
        else:super().__init__(k)
    def action(self,h,a):
        if self.original['id']=='GX' and h[0]*(self.A+1)+h[1] not in self.gates:return self.tc[a]
        return super().action(h,a)
