"""Exact pinned TCROUND and narrow-law sparse TCCORE puzzle backends."""
from tn1290_common import *
def load_round():
    model=base()
    module('tc1245_fold',(G/'frozen/tc1245_fold.py').read_text())
    module('tc1245_sat',(G/'frozen/tc1245_sat.py').read_text())
    ns={k:v for k,v in globals().copy().items()if not k.startswith('__')};ns['model']=model
    module('rd1256_puzzle',namespace=ns)
    soft=module('rd1256_soft',namespace=ns)
    import numpy as np
    soft.np=np
    tree=ast.parse((G/'frozen/rx1254_soft.py').read_text())
    exec(compile(ast.Module(body=[v for v in tree.body if isinstance(v,ast.FunctionDef)],type_ignores=[]),'pinned_rx1254_soft','exec'),soft.__dict__)
    return module('rd1256_solver',(G/'frozen/rd1256_solver.py').read_text()),model

def load_core():
    model=base()
    # The scalar encoder remains the original narrow-law checker. This
    # compatibility method is used only by the pinned sparse setup.
    def local(row,j,rs,s):
        n=len(row)
        return sorted(row)==list(range(n))and model.defect(row)in(0,2)and(j!=0 or row==list(range(n)))and all((row[r]+1)%n!=rs[j]for r in rs)
    model.wide_local=local
    ns={k:v for k,v in globals().copy().items()if not k.startswith('__')};ns['model']=model
    module('cg1268_puzzle',namespace=ns)
    module('cg1268_fold',(G/'frozen/cg1268_fold.py').read_text())
    source=(G/'frozen/cg1268_exact.py').read_text()
    old="""     required=self.p['support']-len(moved)
     if required<0 or required>len(optional):raise Contradiction('SUPPORT_CARDINALITY')
     if required==0:
      for r in optional:trim_action(j,r,1<<r)
     elif required==len(optional):
      for r in optional:trim_action(j,r,~(1<<r))"""
    new="""     possible=[s-len(moved) for s in (0,3,4) if 0<=s-len(moved)<=len(optional)]
     if not possible:raise Contradiction('NARROW_SUPPORT_CARDINALITY')
     if max(possible)==0:
      for r in optional:trim_action(j,r,1<<r)
     elif min(possible)==len(optional):
      for r in optional:trim_action(j,r,~(1<<r))"""
    assert source.count(old)==1;source=source.replace(old,new)
    parent=module('cg1268_exact',source)
    class NarrowWords(parent.SupportWords):
        def __init__(self,p,output):
            p=dict(p,support=4,candidate_supports={str(j):list(range(p.get('n',83)))for j in range(1,p.get('a',27))})
            super().__init__(p,output);self.four=[]
        def cardinality(self,lits,k,family):
            if family!='exact_s_members':return super().cardinality(lits,k,family)
            sels={s:self.ids.id()for s in (0,3,4)if s<=len(lits)}
            super().cardinality(list(sels.values()),1,'narrow_support_selector')
            for count,sel in sels.items():
                enc=parent.CardEnc.equals(lits,bound=count,vpool=self.ids,encoding=parent.EncType.seqcounter)
                for clause in enc.clauses:self.clause([-sel]+clause,'narrow_support_count')
            self.four.append((len(self.action)-1,sels.get(4,-self.true)))
        def encode(self):
            super().encode()
            for j,four in self.four:
                M=self.action[j]
                for r,row in enumerate(M):
                    for v,lit in row.items():
                        if r<v:
                            back=M[v].get(r,-self.true)
                            self.clause([-four,-lit,back],'narrow_four_reciprocity')
                            self.clause([-four,-back,lit],'narrow_four_reciprocity')
    return NarrowWords,model

def main():
    mode,ip,op=sys.argv[1:4];p=read(ip)
    if mode=='round':
        solver,model=load_round();out=solver.solve(p,op)
    else:
        solver,model=load_core();out=solver(p,op).run()
    for key in out['keys']:model.verify(p,key);independent(p,key)
    print(out['status'],out.get('reason'),flush=True)
if __name__=='__main__':main()
