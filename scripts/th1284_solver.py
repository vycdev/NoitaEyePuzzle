"""Soft card names enter exact puzzle equations only as releasable selectors.

The 1266 word products, sparse move domain, depth schedule and certificate
checks remain pinned. The 1281 bounded-core policy is applied to card names.
"""
from th1284_common import *
import numpy as np
h=modules()
from tc1245_sat import Cap
# Execute the exact pinned1281 deletion method; its selector subjects are card
# names here. The numerical/conflict budget and UNSAT-only shrink rule match.
_tree=ast.parse((G/'frozen/tf1281_solver.py').read_text()) if (G/'frozen/tf1281_solver.py').exists() else None
if _tree is not None:
    _class=next(z for z in _tree.body if isinstance(z,ast.ClassDef) and z.name=='AssumptionCompletion')
    _method=next(z for z in _class.body if isinstance(z,ast.FunctionDef) and z.name=='shrink_core')
    exec(compile(ast.Module(body=[_method],type_ignores=[]),'pinned1281_shrink_core','exec'))
    frozen_shrink_core=shrink_core

def proposals(Q):
    q=h.hard(Q);rows=[]
    for g,v in enumerate(q):
        other=np.delete(Q[g],v).max()
        margin=float(np.log(max(float(Q[g,v]),1e-250))-np.log(max(float(other),1e-250)))
        rows.append(dict(glyph=g,value=int(v),confidence=margin,probability=float(Q[g,v])))
    return sorted(rows,key=lambda z:(-z['confidence'],z['glyph']))

class Hybrid(h.Horizon):
    def __init__(self,p,output,until):
        super().__init__(p,output)
        self.until=until;self.names=[];self.core_history=[];self.native_calls=0;self.refinements=0
        self.s=self.w.s
        self.initial_proposals=p.get('name_proposals',[])
    def setup(self):
        if not super().setup():return False
        for row in self.initial_proposals:
            sel=self.w.ids.id();self.w.clause(-sel,self.w.q[row['glyph']][row['value']])
            self.names.append(dict(row,lit=sel,kind='soft_name'))
        self.save('setup');return True
    def check(self):
        self.w.checktime()
        if self.w.elapsed()>=self.until:raise Cap('RUNG_INCLUSIVE_CAP')
    def sat(self,lits,once=False):
        while True:
            self.check();self.w.s.conf_budget(1000)
            ok=self.w.s.solve_limited(assumptions=list(lits));self.w.rounds+=1;self.native_calls+=1
            if ok is not None or once:return ok
    def shrink(self,raw):
        return frozen_shrink_core(self,raw)
    @staticmethod
    def public(row):return {k:v for k,v in row.items() if k!='lit'}
    def save(self,phase):
        write(str(self.output)+'.hybrid.json',dict(phase=phase,seconds=self.w.elapsed(),completed_depth=self.completed,
              attempted_depth=self.layers[-1]['depth'] if self.layers else 0,native_calls=self.native_calls,
              initial_names=self.initial_proposals,kept_names=[self.public(v) for v in self.names],
              cores=self.core_history,released=self.released,refinements=self.refinements))
        write(str(self.output)+'.layers.json',dict(layers=self.layers,released=self.released))
    def release(self,depth):
        allrows=self.names+self.active;allowed={z['lit'] for z in allrows}
        raw=set(self.w.s.get_core() or []);assert raw<=allowed,'CORE_OUTSIDE_ASSUMPTIONS'
        core,detail=self.shrink(raw);hits=[z for z in allrows if z['lit'] in core]
        assert {z['lit'] for z in hits}==core
        self.core_history.append(dict(depth=depth,seconds=self.w.elapsed(),rows=[self.public(v) for v in hits],**detail))
        if not core:return False
        self.released.append(dict(depth=depth,seconds=self.w.elapsed(),core_size=len(core),rows=[self.public(v) for v in hits]))
        self.names=[z for z in self.names if z['lit'] not in core];self.active=[z for z in self.active if z['lit'] not in core]
        self.save('core_released');return True
    def run(self,P,Q):
        w=self.w
        try:
            if not self.setup():return
            self.phases(P,Q)
            for depth in h.LAYERS:
                self.check();beg=w.elapsed();entry=dict(depth=depth,started_seconds=beg,complete=False);self.layers.append(entry);self.save('add_depth')
                for b,row in enumerate(self.p['ciphertext']):
                    for t in range(min(depth,len(row))):self.check();w.product(b,t)
                while True:
                    self.check();ok=self.sat([z['lit'] for z in self.names+self.active])
                    if not ok:
                        if self.release(depth):
                            # This is the pinned exact finite completion, not
                            # an acceptance of soft marginal or prefix scores.
                            cp=dict(self.p,fixed_names={str(z['glyph']):z['value'] for z in self.names})
                            found,_=h.exact_round(cp,P,Q,str(self.output)+'.core'+str(len(self.core_history)))
                            if found:
                                self.latest=found;self.done=True;self.status='SAT';self.reason='EXACT_RESET_NAME_COMPLETION_AFTER_CORE';return
                            continue
                        self.done=True;self.status='UNSAT';self.reason='EXACT_BASE_UNSAT';entry['status']='UNSAT';return
                    sm={v for v in w.s.get_model() if v>0};T,q,pt=w.candidate(sm)
                    if w.gate_refine(sm,T):self.refinements+=1;continue
                    prefixes=[r[:depth] for r in self.p['crib']];ct=[r[:depth] for r in self.p['ciphertext']]
                    assert h.model.physical(prefixes,T,q,w.n,w.a)==ct,'PREFIX_REPLAY_DISAGREEMENT'
                    assert all(q[z['glyph']]==z['value'] for z in self.names)
                    self.latest=dict(T=T,q=q,plaintext=self.p['crib']);self.completed=depth
                    entry.update(complete=True,status='SAT',finished_seconds=w.elapsed(),seconds=w.elapsed()-beg,model=self.latest)
                    super().snapshot_assumptions(T,q,depth,Q,P);self.save('depth_complete');break
                # Independent whole-body replay can certify a full key before
                # every redundant word equation has been materialized.
                if h.replay(self.p,T,q):
                    self.done=True;self.status='SAT';self.reason='EXACT_ALL_BODY_REPLAY';return
                if depth>=max(map(len,self.p['ciphertext'])):raise AssertionError('FULL_LAYER_WITHOUT_REPLAY')
        except Cap as e:self.reason=str(e)
        finally:self.save('finished');w.progress('hybrid_finished')

def hybrid(p,output):
    P=np.load(p['soft_P']);Q=np.load(p['soft_Q']);rows=p.get('name_proposals',proposals(Q));results=[];key=None
    ladder=p.get('ladder',[62,40,20]);rung_seconds=p.get('rung_seconds',500)
    for ix,m in enumerate(ladder):
        now=time.monotonic()-float(os.environ['TC1245_CASE_STARTED_MONO'])
        if now>=p['cap']-15:break
        until=min((ix+1)*rung_seconds,p['cap']-15)
        pp=dict(p,name_proposals=rows[:m]);pp.pop('fixed_names',None)
        obj=Hybrid(pp,str(output)+'.m'+str(m),until)
        try:
            obj.run(P,Q)
            # Frozen1266 beam uses exact completion, restricted to the names
            # that survived certified cores; proposals never become hard facts.
            if obj.status=='SAT':key=obj.latest
            if not key and obj.w.elapsed()<until-2:
                cp=dict(pp,fixed_names={str(z['glyph']):z['value'] for z in obj.names})
                key,diag=h.exact_round(cp,P,Q,str(output)+'.m'+str(m))
            result=dict(m=m,status='SAT' if key else obj.status,reason='EXACT_RESET_NAME_COMPLETION' if key and obj.status!='SAT' else obj.reason,
                        completed_depth=obj.completed,attempted_depth=obj.layers[-1]['depth'] if obj.layers else 0,
                        kept_names=[obj.public(z) for z in obj.names],released=obj.released,cores=obj.core_history,
                        native_calls=obj.native_calls,refinements=obj.refinements,seconds=obj.w.elapsed())
            results.append(result);write(str(output)+'.rungs.json',results)
        finally:obj.close()
        if key:break
    if key:h.model.verify(p,key)
    out=dict(status='SAT' if key else ('UNSAT' if results and results[-1]['status']=='UNSAT' else 'CAPPED'),
             reason='EXACT_LEGAL_PHYSICAL_PULL_DECODE' if key else 'FROZEN_LADDER_FINISHED',keys=[key] if key else [],rungs=results,
             seconds=time.monotonic()-float(os.environ['TC1245_CASE_STARTED_MONO']))
    write(output,out);return out

def oracle(p,output):
    # Same pure-name clamp adapter as1266's early-name calibration. The exact
    # equations below are the pinned depth-layered1266 solver.
    import nh1266_soft as soft
    original=soft.anchors
    def anchored(pp):
        mask,pins,conflicts=original(pp)
        for g,v in pp.get('fixed_names',{}).items():
            g=int(g)
            if (g in pins and pins[g]!=v) or any(y!=g and x==v for y,x in pins.items()):conflicts.append([g,v])
            pins[g]=v
        mask[:]=1
        for g,v in pins.items():mask[g,:]=0;mask[:,v]=0;mask[g,v]=1
        return mask,pins,conflicts
    soft.anchors=anchored
    return h.solve(p,output)

def roundtrips(p,output):
    rows=[]
    for i in range(5):
        # Each control gets its own solver clock inside the one strictly
        # timed/reaped120s child. Do not charge earlier controls to this one.
        os.environ['TC1245_CASE_STARTED_MONO']=str(time.monotonic())
        pp,answer=h.plant('EN' if i<3 else 'FI',1284000000100+i,26,30,'T','pilot')
        h.model.verify(pp,answer)
        # Exercise pinned exact setup and physical certificate selection too.
        pp.update(fixed_q=answer['q'],fixed_actions={str(j):r for j,r in enumerate(answer['T'])})
        out=h.solve(pp,str(output)+'.'+str(i));assert out['keys'];h.model.verify(pp,out['keys'][0])
        assert out['keys'][0]['plaintext']==answer['plaintext']
        rows.append(dict(case=i,characters=sum(map(len,answer['plaintext'])),status=out['status']))
    out=dict(status='PASS',keys=[],rows=rows,roundtrips=5,characters=sum(v['characters'] for v in rows));write(output,out);return out

def soft(p,output):
    P,Q,meta=h.joint_relax(p,min(1800,p['cap']-15),max_iterations=480)
    np.save(str(output)+'.P.npy',P);np.save(str(output)+'.Q.npy',Q)
    out=dict(status='SOFT_ONLY',keys=[],seconds=meta['seconds'],meta=meta,proposals=proposals(Q));write(output,out);return out

if __name__=='__main__':
    mode,ip,op=sys.argv[1:];p=read(ip)
    out={'oracle':oracle,'hybrid':hybrid,'roundtrips':roundtrips,'soft':soft}[mode](p,op)
    print(out['status'],flush=True)
