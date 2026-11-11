"""Sparse reset-name bijection inside the 1256 whole-text exact puzzle path.

No soft pass, ranking, layer schedule or move/name assumption is used. Named
cards become constants before graph folding. The remaining name rows and
columns use only the unassigned glyphs and card origins. Shared folded word
nodes channel these names and the exact action images in the same SAT model.
"""
from tn1290_backend import *
def load_names():
    unused,model=load_round()
    foldsource=(G/'frozen/tc1245_fold.py').read_text()
    old='  for y,v in enumerate(fixed_q):g.merge(qnodes[y],v)'
    new='  for y,v in enumerate(fixed_q):\n   if v is not None:g.merge(qnodes[y],v)'
    assert foldsource.count(old)==1;module('tc1245_fold',foldsource.replace(old,new))
    sat=sys.modules['tc1245_sat']
    class NameWords(sat.MatrixWords):
        def __init__(self,p,output):
            assert all(v is not None for row in p['crib']for v in row),'WHOLE_TEXT_REQUIRED'
            p=dict(p,engine='matrix',fold_words=True)
            # These experiments use the exact 1256 backend, without its soft
            # proposals. Passing a numerical table or a layer schedule is an
            # implementation error rather than an additional search setting.
            assert not any(k in p for k in ('diagnostic_marginals','default_channels','group_words'))
            self.anchors={int(g):v for g,v in p.get('fixed_names',{}).items()}
            self.name_domain_stats={};super().__init__(p,output)
        def setup(self):
            if any(g<0 or g>=self.n or not isinstance(v,int)or v<0 or v>=self.n for g,v in self.anchors.items()):return False
            if len(set(self.anchors.values()))!=len(self.anchors):return False
            full=self.p.get('fixed_q')
            if full is not None and any(full[g]!=v for g,v in self.anchors.items()):return False
            return super().setup()
        def bijection(self,fixed=None):
            if len(self.action)<self.a:return super().bijection(fixed)
            if fixed is not None:return [self.constant(v)for v in fixed]
            available=sorted(set(range(self.n))-set(self.anchors.values()))
            rows=[]
            for g in range(self.n):
                if g in self.anchors:rows.append(self.constant(self.anchors[g]));continue
                vec=[-self.true]*self.n
                values=self.constant(0,1)if len(available)==1 else self.onehot(len(available))
                for v,lit in zip(available,values):vec[v]=lit
                rows.append(vec)
            for v in available:
                col=[rows[g][v]for g in range(self.n)if g not in self.anchors]
                if len(col)>1:
                    enc=sat.CardEnc.atmost(col,bound=1,vpool=self.ids,encoding=sat.EncType.seqcounter)
                    self.s.append_formula(enc.clauses);self.nc+=len(enc.clauses)
            self.name_domain_stats=dict(true_name_anchors=len(self.anchors),unassigned_glyphs=len(available),unassigned_card_origins=len(available),potential_name_pairs=len(available)**2,soft_assumptions=0)
            return rows
        def fold_setup(self,fixed_q):
            partial=fixed_q
            if partial is None and self.anchors:partial=[self.anchors.get(g)for g in range(self.n)]
            return super().fold_setup(partial)
        def progress(self,phase):
            super().progress(phase)
            self.progress_data.update(naming=self.name_domain_stats,backend='1256_exact_sparse_reset_names',whole_text=True,soft_pass=False,depth_layers=False)
            write(str(self.output)+'.progress.json',self.progress_data)
    return NameWords,model

def checks():
    clock('stage2_correctness',True);assert read(R/'STAGE1.json')['status']=='PASS';Words,model=load_names();rows=[]
    for i,(n,a,length)in enumerate(((4,2,2),(5,2,7),(6,2,12))):
        rng=random.Random(1290000004000+i);key=model.uniform_key(1290000004100+i,n,a)
        text=[[rng.randrange(a)for _ in range(length)]for _ in range(2)]
        p=dict(n=n,a=a,crib=text,ciphertext=model.physical(text,key['T'],key['q'],n,a),fixed_actions={'0':key['T'][0]},copies=[],cap=120,enumerate_all=True)
        if i==1:p['fixed_names']={'0':key['q'][0]}
        perms=list(itertools.permutations(range(n)));domains=[]
        for j in range(a):
            domains.append([list(v)for v in perms if(j or list(v)==list(range(n)))and model.defect(v)in(0,2)and all((v[r]+1)%n!=model.banks(n,a)[j]for r in model.banks(n,a))])
        brute=set()
        for T in itertools.product(*domains):
            for q in perms:
                if any(q[int(g)]!=v for g,v in p.get('fixed_names',{}).items()):continue
                if model.physical(text,T,q,n,a)==p['ciphertext']:brute.add((tuple(map(tuple,T)),tuple(q)))
        op=G/'outputs'/f'names_finite{n}.json';out=Words(p,op).run()
        exact={(tuple(map(tuple,k['T'])),tuple(k['q']))for k in out['keys']}
        assert out['complete']and brute and brute==exact,('COMPLETE_NAMES_SOLUTION_SET',n,len(brute),len(exact),out['reason'])
        for k in out['keys']:independent(p,k)
        rows.append(dict(n=n,a=a,brute_keys=len(brute),exact_keys=len(exact),names_unknown=True,anchors=len(p.get('fixed_names',{})),complete_sets_equal=True,seconds=out['seconds']))
    fault=dict(n=5,a=2,crib=[[1],[1]],ciphertext=[[0],[1]],fixed_actions={'0':list(range(5))},copies=[],cap=30)
    out=Words(fault,G/'outputs/names_reset_fault.json').run();assert out['status']=='UNSAT'and not out['keys'],'INJECTED_RESET_FAULT_NOT_REJECTED'
    dump('STAGE2_CHECKS',dict(status='PASS',rows=rows,fault=dict(status=out['status'],reason=out['reason'],same_reader_two_glyphs_after_reset=True)));checkpoint('STAGE2_CHECKS',status='PASS')
    print('NAME CHECKS PASS',flush=True)
def main():
    if sys.argv[1]=='checks':checks();return
    Words,model=load_names();p=read(sys.argv[1]);out=Words(p,sys.argv[2]).run()
    for key in out['keys']:model.verify(p,key);independent(p,key)
if __name__=='__main__':main()
