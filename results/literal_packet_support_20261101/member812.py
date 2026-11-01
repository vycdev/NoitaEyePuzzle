"""Independent existential last-writer constraint member. No forward observer."""
import itertools
import z3
from schema812 import validate,PAIRS,output_valid

class Member:
    def __init__(self,p,fault=None):
        validate(p);self.p=p;self.branches=[];self.fault=fault
        a=p['alphabet'];ns=p['lengths'];serial=0
        for m in p['motifs']:
            for starts in itertools.product(*(g['starts'] for g in m['groups'])):
                for children in itertools.product(*(e['children'] for e in p['edits'])):
                    serial+=1;prefix='b'+str(serial)+'_'
                    def ints(label,n):return [z3.Int(prefix+label+str(j)) for j in range(n)]
                    base=ints('base',max(ns));forks=[];noise=[]
                    solver=z3.Solver();solver.set(timeout=5000,threads=1)
                    solver.add(*[z3.And(v>=0,v<a) for v in base])
                    if fault=='background_zero':solver.add(base[2]==0)
                    q=[base[:n] for n in ns]
                    for fno,f in enumerate(p['forks']):
                        vals=ints('fork'+str(fno)+'_',len(f['children']));forks.append(vals)
                        solver.add(*[z3.And(v>=0,v<a) for v in vals],z3.Distinct(*vals))
                        for ch,v in zip(f['children'],vals):
                            for i in ch:q[i][f['at']]=v
                    for no,(i,t) in enumerate(p['noise_sites']):
                        on=z3.Bool(prefix+'noise_on'+str(no));v=z3.Int(prefix+'noise_val'+str(no))
                        solver.add(z3.Implies(on,z3.And(v>=0,v<a,v!=q[i][t])))
                        noise.append((on,v));q[i][t]=z3.If(on,v,q[i][t])
                    word=ints('motif',m['size'])
                    solver.add(z3.Or(*[z3.And(*[v==w for v,w in zip(word,allowed)]) for allowed in m['words']]))
                    copies=[]
                    for g,s in zip(m['groups'],starts):copies.extend([(g['body'],s),(g['body'],s+g['offset'])])
                    for c in p['copy_order']:
                        i,s=copies[c]
                        for j,v in enumerate(word):q[i][s+j]=v
                    edits=[]
                    for eno,(f,e,ch) in enumerate(zip(p['forks'],p['edits'],children)):
                        ew=ints('edit'+str(eno)+'_',p['block_length']);edits.append(ew)
                        solver.add(z3.Or(*[z3.And(*[v==w for v,w in zip(ew,allowed)]) for allowed in e['words']]))
                        for i in f['children'][ch]:
                            for j,v in enumerate(ew):q[i][f['at']+1+j]=v
                    # All 36 exact conditions, including terminal equality cases.
                    for (i,j),t in zip(PAIRS,p['prefix']):
                        solver.add(*[q[i][k]==q[j][k] for k in range(t)])
                        if t<min(ns[i],ns[j]):solver.add(q[i][t]!=q[j][t])
                    self.branches.append((solver,q,base,forks,noise,m,starts,children,word,edits))

    def query(self,x,cap=False):
        if cap:return {'decision':'UNKNOWN','reason':'explicit_cap','witness':None}
        if not output_valid(self.p,x):return {'decision':'ZERO','reason':'output_domain','witness':None}
        for (i,j),t in zip(PAIRS,self.p['prefix']):
            if x[i][:t]!=x[j][:t] or (t<min(len(x[i]),len(x[j])) and x[i][t]==x[j][t]):
                return {'decision':'ZERO','reason':'exact_lcp','pair':[i,j],'witness':None}
        unknown=False
        for solver,q,base,forks,noise,m,starts,children,word,edits in self.branches:
            solver.push();solver.add(*[v==w for row,target in zip(q,x) for v,w in zip(row,target)])
            status=solver.check()
            if status==z3.sat:
                model=solver.model()
                def val(v):return model.eval(v,model_completion=True).as_long()
                h={'base':list(map(val,base)), 'forks':[list(map(val,vs)) for vs in forks],
                   'noise':[{'on':z3.is_true(model.eval(on,model_completion=True)),
                             'value':val(v) if z3.is_true(model.eval(on,model_completion=True)) else None} for on,v in noise],
                   'motif_size':m['size'],'motif_word':list(map(val,word)),'starts':list(starts),
                   'edits':[{'child':ch,'word':list(map(val,ew))} for ch,ew in zip(children,edits)]}
                solver.pop();return {'decision':'MEMBER','reason':'complete_positive_tape','witness':h}
            if status==z3.unknown:unknown=True
            solver.pop()
        return {'decision':'UNKNOWN' if unknown else 'ZERO','reason':'solver_unknown' if unknown else 'existential_unsat','witness':None}
