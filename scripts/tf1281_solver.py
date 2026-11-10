"""Synthetic Noita suffix completion with releasable witnessed move rows.

No witnessed row is claimed forced. Selectors imply row values; all such
selectors enter SAT only as assumptions. Clauses learned from literal card
provenance retain action-edge guards and remain valid after any release.
"""
from tf1281_common import *
from tf1281_baseline import MatrixWords, Cap, Completion, bounded_sat

class AssumptionCompletion(Completion):
    def __init__(self,p,output):
        # Deliberately bypass RowWords: witness values must not become constants.
        assert not p.get('fixed_rows'), 'HARD_WITNESS_ROWS_FORBIDDEN'
        MatrixWords.__init__(self,dict(p,fold_words=False),output)
        self.stats=collections.Counter();self.failures=[];self.free_used=set();self.texts=[]
        self.active=[];self.releases=[];self.core_history=[];self.solve_calls=0
        self.initial=[];self.enumerating=False

    def sat(self,assumptions,once=False):
        while True:
            self.checktime();self.s.conf_budget(1000)
            ok=self.s.solve_limited(assumptions=list(assumptions))
            self.rounds+=1;self.solve_calls+=1
            if ok is not None or once:return ok

    def assumptions(self):
        return [row['lit'] for row in self.active]

    def setup(self):
        if not MatrixWords.setup(self):return False
        for js,rows in sorted(self.p.get('witness_rows',{}).items(),key=lambda v:int(v[0])):
            for rs,value in sorted(rows.items(),key=lambda v:int(v[0])):
                j,r=int(js),int(rs);selector=self.ids.id()
                self.clause(-selector,self.action[j][r][value])
                row=dict(letter=j,row=r,value=value,lit=selector,
                         model_constant=abs(self.action[j][r][value])==self.true)
                self.active.append(row)
        self.initial=[v.copy() for v in self.active]
        witness=self.p.get('phase_key')
        if witness:
            self.s.set_phases([self.action[j][r][v] for j,row in enumerate(witness['T'])
                               for r,v in enumerate(row) if abs(self.action[j][r][v])!=self.true])
        return True

    @staticmethod
    def public(row):return {k:v for k,v in row.items() if k!='lit'}

    def shrink_core(self,core):
        """Prefer the smallest certified core found, with bounded deletion trials.

        Neither minimum cardinality nor subset minimality is asserted. An
        inconclusive trial retains the preceding certified UNSAT core.
        """
        core=set(core);initial=len(core);trials=[]
        for lit in sorted(core)[:16]:
            if len(core)<=1:break
            if lit not in core:continue
            trial=core-{lit};ok=self.sat(sorted(trial),once=True)
            trials.append(dict(removed_literal=lit,status='UNKNOWN' if ok is None else ('SAT' if ok else 'UNSAT')))
            if ok is False:
                found=set(self.s.get_core() or [])
                assert found<=trial
                core=found
        return core,dict(initial_size=initial,selected_size=len(core),trials=trials,
                         scope='Smallest certified core encountered; at most16 single1000-conflict deletion trials; no minimum-core proof.')

    def save_state(self,phase):
        write(str(self.output)+'.assumptions.json',dict(phase=phase,seconds=self.elapsed(),
              initial_rows=len(self.initial),kept_rows=len(self.active),released=self.releases,
              cores=self.core_history,solve_calls=self.solve_calls,
              kept=[self.public(v) for v in self.active]))

    def run_completion(self):
        status='CAPPED';reason='COMPLETION_CAP';exhausted=False
        try:
            if not self.setup():status='UNSAT';reason='HARD_MODEL_OR_KNOWN_TEXT_CONTRADICTION';exhausted=True
            else:
                self.save_state('setup_done')
                while True:
                    self.checktime();ok=self.sat(self.assumptions())
                    if not ok:
                        # Text blockers are used only after the first certificate.
                        # Exhausting that fixed domain must never release rows.
                        if self.enumerating:
                            status='SAT';reason='EXHAUSTED_DISTINCT_SUFFIX_TEXTS';exhausted=True;break
                        raw=set(self.s.get_core() or [])
                        assert raw<=set(self.assumptions()),'CORE_OUTSIDE_ASSUMPTIONS'
                        core,details=self.shrink_core(raw)
                        hits=[v for v in self.active if v['lit'] in core]
                        self.core_history.append(dict(call=self.solve_calls,seconds=self.elapsed(),
                              rows=[self.public(v) for v in hits],**details))
                        if not core:
                            status='UNSAT';reason='UNSAT_WITHOUT_WITNESS_ASSUMPTIONS';exhausted=True;break
                        assert len(hits)==len(core)
                        self.releases.append(dict(seconds=self.elapsed(),solve_call=self.solve_calls,
                              core_size=len(core),rows=[self.public(v) for v in hits]))
                        self.active=[v for v in self.active if v['lit'] not in core]
                        self.save_state('core_rows_released');continue
                    sm={v for v in self.s.get_model() if v>0};T,q,_=self.candidate(sm)
                    assert all(T[v['letter']][v['row']]==v['value'] for v in self.active)
                    pt,added=self.provenance(T,sm)
                    if pt is None:
                        assert added,'UNEXPLAINED_CONTRADICTION';continue
                    key=dict(T=T,q=q,plaintext=pt);model.verify(self.p,key)
                    self.checktime();self.keys.append(key);self.texts.append(pt)
                    status='SAT';reason='FULL_LEGAL_PHYSICAL_REENCRYPTION';self.enumerating=True
                    write(str(self.output)+'.certificates.json',dict(keys=self.keys,seconds=self.elapsed(),
                          kept_rows=[self.public(v) for v in self.active]))
                    self.save_state('certificate')
                    if len(self.keys)>=self.p.get('max_texts',20):break
                    suffix=[-self.x[self.cells[b][t]][v] for b,row in enumerate(pt)
                            for t,v in enumerate(row) if self.p['crib'][b][t] is None]
                    self.clause(*set(suffix))
        except Cap as e:reason=str(e)
        finally:
            self.save_state('finished');self.progress('completion_finished');self.s.delete()
        out=dict(status=status,reason=reason,keys=self.keys,seconds=self.elapsed(),
                 distinct_suffix_texts=len(self.keys),enumeration_exhausted=exhausted,
                 witnessed_rows=len(self.initial),released_rows=sum(len(v['rows']) for v in self.releases),
                 kept_rows=len(self.active),releases=self.releases,cores=self.core_history,
                 kept=[self.public(v) for v in self.active],solve_calls=self.solve_calls,
                 progress=self.progress_data,stats=dict(self.stats),
                 first_failures=self.failures[:20],last_failure=self.failures[-1:],
                 fixed_rows_never_claimed_forced=True,assumptions_only=True)
        write(self.output,out);return out

def checks(p,output):
    from tf1281_baseline_checks import checks as baseline_checks, full_rows
    baseline=baseline_checks(p,str(output)+'.baseline')
    assert baseline['status']=='PASS'
    pp,aa=plant('FI',1281000000000,.75)
    j=next(x for x in aa['plaintext'][0] if x!=0)
    aa['T'][j]=list(range(83));pp['ciphertext']=model.physical(aa['plaintext'],aa['T'],aa['q'])
    model.verify(pp,aa)
    facts={str(r):v for r,v in enumerate(aa['T'][j]) if r not in (1,2,4)}
    # One wrong row conflicts with a correct column assumption, rather than a
    # hard unit. All other letters remain supplied for this near-key control.
    facts['5']=6
    z=dict(pp,cap=p['cap'],max_texts=1,witness_rows={str(j):facts},
           fixed_actions={str(i):row for i,row in enumerate(aa['T']) if i!=j},phase_key=aa)
    w=AssumptionCompletion(z,str(output)+'.wrong')
    assert w.setup()
    assert w.sat(w.assumptions()) is False
    core=set(w.s.get_core() or [])
    rows=[w.public(v) for v in w.active if v['lit'] in core]
    assert any(v['letter']==j and v['row']==5 and v['value']==6 for v in rows),'WRONG_ROW_ABSENT_FROM_CORE'
    w.s.delete()
    # Releasing precisely the wrong row must restore the correct text.
    correct=json.loads(json.dumps(z));del correct['witness_rows'][str(j)]['5']
    released=AssumptionCompletion(correct,str(output)+'.released').run_completion()
    assert released['keys'] and released['keys'][0]['plaintext']==aa['plaintext']
    # The complete automatic core-release loop must also restore it.
    automatic=AssumptionCompletion(z,str(output)+'.automatic').run_completion()
    assert automatic['keys'] and automatic['keys'][0]['plaintext']==aa['plaintext']
    assert any(v['row']==5 and v['letter']==j for event in automatic['releases'] for v in event['rows'])
    for out in (released,automatic):model.verify(pp,out['keys'][0])
    # Re-run independent tiny text enumeration through assumption selectors.
    n=6;a=2;tk=model.uniform_key(1278006,n,a);pt=[[0,0,1,1,0,1],[0,0,1,0,1]]
    tiny=dict(n=n,a=a,ciphertext=model.physical(pt,tk['T'],tk['q'],n,a),
              crib=[[0,0,None,None,None,None],[0,0,None,None,None]],copies=[[0,2,1,2,1]],
              fixed_q=tk['q'],fixed_actions={'0':list(range(n))},cap=p['cap'],max_texts=1000,
              witness_rows={'0':{str(r):r for r in range(n)}})
    tout=AssumptionCompletion(tiny,str(output)+'.assumption_tiny').run_completion()
    assert tout['enumeration_exhausted'] and len(tout['keys'])==baseline['tiny']['distinct_texts']==1
    model.verify(tiny,tout['keys'][0])
    out=dict(status='PASS',keys=[],baseline=baseline,wrong_witness_row=[j,5,6],
             returned_core=rows,wrong_row_in_core=True,releasing_only_wrong_row_exact=True,
             automatic_release_exact=True,automatic_released_rows=automatic['released_rows'],
             assumption_tiny_exhaustive_agreement=True)
    write(output,out);return out

if __name__=='__main__':
    mode,ip,op=sys.argv[1:];p=read(ip)
    if mode=='checks':out=checks(p,op)
    elif mode=='complete':out=AssumptionCompletion(p,op).run_completion()
    else:raise ValueError(mode)
    print(out['status'],flush=True)
