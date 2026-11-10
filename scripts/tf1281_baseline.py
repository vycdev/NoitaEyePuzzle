"""Exact row-restricted completion of synthetic Noita card puzzles.

The original 1245 support/bijection encoding is used for the free action rows.
Fixed rows and named prefix letters are constants (hard units after folding),
never retractable assumptions. Literal card provenance supplies sound lazy
clauses; a suffix letter is forced by the unique bank position of its glyph.
"""
from tf1281_common import *
from tc1245_sat import MatrixWords, Cap
from pysat.card import CardEnc, EncType

class RowWords(MatrixWords):
    def __init__(self,p,output):
        z=dict(p);fixed=dict(z.get('fixed_actions',{}));n=z.get('n',83)
        for j,ff in z.get('fixed_rows',{}).items():
            if len(ff)==n:
                row=[ff[str(r)] if str(r) in ff else ff[r] for r in range(n)]
                if j in fixed and fixed[j]!=row:
                    z['row_unit_contradiction']=True
                else:fixed[j]=row
        z['fixed_actions']=fixed
        super().__init__(z,output)
    def bijection(self, fixed=None):
        if fixed is not None: return super().bijection(fixed)
        if not getattr(self,'building_actions',False): return super().bijection(fixed)
        j=len(self.action); facts={int(r):v for r,v in self.p.get('fixed_rows',{}).get(str(j),{}).items()}
        if len(set(facts.values()))!=len(facts):
            self.clause();return [self.constant(r) for r in range(self.n)]
        available=sorted(set(range(self.n))-set(facts.values())); M=[]
        for r in range(self.n):
            if r in facts: M.append(self.constant(facts[r]));continue
            vv=self.onehot(len(available)); vec=[-self.true]*self.n
            for v,lit in zip(available,vv): vec[v]=lit
            M.append(vec)
        for col in zip(*M):
            literals=[v for v in col if abs(v)!=self.true]
            if self.true in col:
                for lit in literals:self.clause(-lit)
            elif len(literals)>1:
                c=CardEnc.atmost(literals,bound=1,vpool=self.ids,encoding=EncType.seqcounter)
                self.s.append_formula(c.clauses);self.nc+=len(c.clauses)
            elif not literals:self.clause()
        return M
    def setup(self):
        if self.p.get('row_unit_contradiction'):return False
        self.building_actions=True
        # Pinned setup constructs actions before q. q is supplied in this task,
        # so its constant matrix does not need the free-row construction arm.
        good=super().setup();self.building_actions=False
        for js,ff in self.p.get('fixed_rows',{}).items():
            for rr,v in ff.items(): self.clause(self.action[int(js)][int(rr)][v])
        return good

def bounded_sat(w, assumptions=()):
    """Native conflict budgets keep time checks in one solver thread."""
    while True:
        w.checktime();w.s.conf_budget(1000)
        ok=w.s.solve_limited(assumptions=list(assumptions));w.rounds+=1
        if ok is not None:return ok

def row_proofs(p, output):
    """One exact single-row-alternative SAT query for every queried row.

    Only prefix observations enter. No witness row is fixed to help prove a
    different row. A timed query remains UNKNOWN and cannot become a hard fact.
    Unqueried rows are separately queried, so the fixed/free definition really
    ranges over every legal prefix-consistent key rather than one trace.
    """
    z=p['prefix'];key=p['prefix_key'];model.verify(z,key)
    z=dict(z,cap=p['cap'],fold_words=True);w=MatrixWords(z,output)
    queries=queried_rows(z,key); records=[];fixed={};alternatives=[];status='CAPPED';reason='ROW_PROOF_CAP'
    try:
        assert w.setup(), 'REPLAYED_PREFIX_SETUP_UNSAT'
        w.s.set_phases([w.action[j][r][v] for j,row in enumerate(key['T']) for r,v in enumerate(row)])
        order=[(j,r,True) for j in range(w.a) for r in queries[j]]
        order += [(j,r,False) for j in range(w.a) for r in range(w.n) if r not in queries[j]]
        for j,r,queried in order:
            value=key['T'][j][r];lit=w.action[j][r][value];tick=w.elapsed()
            write(str(output)+'.rows.json',dict(queries=records,fixed_rows=fixed,seconds=w.elapsed(),current=[j,r],pending=True))
            while True:
                w.checktime();ok=bounded_sat(w,[-lit])
                if not ok:
                    result='FIXED_UNSAT';fixed.setdefault(str(j),{})[str(r)]=value;break
                sm={v for v in w.s.get_model() if v>0};T,q,pt=w.candidate(sm)
                if w.gate_refine(sm,T):continue
                bad=w.scalar_conflicts(T,q,pt)
                if bad:
                    for c in [v for v in bad if (v[1],v[0]) not in w.active_obs][:4]:w.product(c[1],c[0])
                    continue
                alt=dict(T=T,q=q,plaintext=pt);model.verify(z,alt)
                assert T[j][r]!=value
                # Separate finite-control and full-size witness namespaces.
                target=G/'checks'/('row_alternative_'+sha(str(output).encode())[:12]+'_'+str(j)+'_'+str(r)+'.json');write(target,alt)
                alternatives.append(pin(target));result='FREE_WITNESS';break
            records.append(dict(letter=j,row=r,value=value,queried=queried,status=result,seconds=w.elapsed()-tick))
            write(str(output)+'.rows.json',dict(queries=records,fixed_rows=fixed,seconds=w.elapsed(),current=[j,r]))
        status='PASS';reason='ALL_ROWS_CLASSIFIED_EXACTLY'
    except Cap as e:reason=str(e)
    finally:
        w.progress('row_proofs_finished');w.s.delete()
    classified={(v['letter'],v['row']) for v in records}
    unknown=[[j,r] for j in range(w.a) for r in range(w.n) if (j,r) not in classified]
    out=dict(status=status,reason=reason,keys=[],queries=records,fixed_rows=fixed,unknown_rows=unknown,free_rows=[[v['letter'],v['row']] for v in records if v['status']=='FREE_WITNESS'],queried_rows={str(j):v for j,v in queries.items()},queried_total=sum(map(len,queries.values())),queried_classified=sum(v['queried'] for v in records),alternatives=alternatives,seconds=w.elapsed(),progress=w.progress_data)
    write(output,out);return out

class Completion(RowWords):
    def __init__(self,p,output):
        super().__init__(dict(p,fold_words=False),output)
        self.stats=collections.Counter();self.failures=[];self.free_used=set();self.texts=[]
    def provenance(self,T,sm):
        """Forward literal cards, each paired with its free-row guard set.

        A row edge plus the inferred letter's guards explains each moved card.
        If a glyph sits outside the reader bank, those guards alone refute the
        candidate. Bijections make its location unique; this does not guess a
        different plaintext or release an earlier known row.
        """
        n=self.n;reader={r:j for j,r in enumerate(self.rs)};q=self.p['fixed_q']
        decks=[[(q.index(r),frozenset()) for r in range(n)] for _ in self.ct]
        pt=[[] for _ in decks];values={};constraints=0;letter_mismatch=False
        def add(guards,lit=None):
            nonlocal constraints
            self.clause(*[-v for v in guards],*([lit] if lit is not None else []));constraints+=1
        for t in range(max(map(len,self.ct))):
            self.checktime()
            for b,ct in enumerate(self.ct):
                if t>=len(ct):continue
                deck=decks[b];site=next(r for r,(v,d) in enumerate(deck) if v==ct[t]);x=reader.get(site);guards=deck[site][1]
                if x is None:
                    add(guards);self.stats['no_emission']+=1
                    self.failures.append(dict(cell=[b,t],reason='NO_LETTER_CAN_EMIT',read_site=site,guards=len(guards)))
                    return None,constraints
                cell=self.cells[b][t];lit=self.x[cell][x]
                if cell in values and values[cell][0]!=x:
                    add(guards|values[cell][1]);self.stats['broken_tie']+=1;return None,constraints
                values[cell]=(x,guards)
                # Prefix letters are constants; suffix variables share copies.
                if lit==-self.true:
                    add(guards);self.stats['prefix_mismatch']+=1;return None,constraints
                if lit!=self.true:
                    add(guards,lit)
                    if not ((lit>0 and lit in sm) or (lit<0 and -lit not in sm)):
                        self.stats['suffix_letter_branches']+=1
                        letter_mismatch=True
                pt[b].append(x);old=deck;new=[]
                for r,v in enumerate(T[x]):
                    edge=self.action[x][r][v];gs=guards|old[(v+1)%n][1]
                    if abs(edge)!=self.true:
                        gs=gs|{edge};self.free_used.add((x,r));self.stats['free_row_visits']+=1
                    new.append((old[(v+1)%n][0],frozenset(gs)))
                decks[b]=new
                self.stats['decoded_cells']+=1
        return (None if letter_mismatch else pt),constraints
    def run_completion(self):
        status='CAPPED';reason='COMPLETION_CAP';exhausted=False
        try:
            if not self.setup():status='UNSAT';reason='HARD_PREFIX_OR_FIXED_ROW_CONTRADICTION';exhausted=True
            else:
                witness=self.p.get('phase_key')
                if witness:
                    self.s.set_phases([self.action[j][r][v] for j,row in enumerate(witness['T']) for r,v in enumerate(row) if abs(self.action[j][r][v])!=self.true])
                while True:
                    self.checktime();ok=bounded_sat(self)
                    if not ok:
                        exhausted=True;status='SAT' if self.keys else 'UNSAT';reason='EXHAUSTED_EXACT_ROW_COMPLETIONS';break
                    sm={v for v in self.s.get_model() if v>0};T,q,_=self.candidate(sm)
                    assert all(T[int(j)][int(r)]==v for j,ff in self.p.get('fixed_rows',{}).items() for r,v in ff.items()),'FIXED_ROW_REPAIRED'
                    pt,added=self.provenance(T,sm)
                    if pt is None:
                        assert added,'UNEXPLAINED_CONTRADICTION';continue
                    key=dict(T=T,q=q,plaintext=pt);model.verify(self.p,key)
                    self.keys.append(key);self.texts.append(pt);status='SAT';reason='FULL_LEGAL_PHYSICAL_REENCRYPTION'
                    write(str(self.output)+'.certificates.json',dict(keys=self.keys,seconds=self.elapsed()))
                    if len(self.keys)>=self.p.get('max_texts',1):break
                    suffix=[-self.x[self.cells[b][t]][v] for b,row in enumerate(pt) for t,v in enumerate(row) if self.p['crib'][b][t] is None]
                    self.clause(*set(suffix))
        except Cap as e:reason=str(e)
        finally:
            self.progress('completion_finished');self.s.delete()
        out=dict(status=status,reason=reason,keys=self.keys,distinct_suffix_texts=len(self.keys),enumeration_exhausted=exhausted,seconds=self.elapsed(),progress=self.progress_data,stats=dict(self.stats),free_rows_used=[list(v) for v in sorted(self.free_used)],first_failures=self.failures[:20],last_failure=self.failures[-1:] if self.failures else [],hard_rows=sum(map(len,self.p.get('fixed_rows',{}).values())),fixed_rows_never_retracted=True)
        write(self.output,out);return out

if __name__=='__main__':
    mode,ip,op=sys.argv[1:];p=read(ip)
    if mode=='proofs':out=row_proofs(p,op)
    elif mode=='complete':out=Completion(p,op).run_completion()
    elif mode=='prefix':out=MatrixWords(dict(truncated(p),fold_words=True),op).run()
    elif mode=='checks':
        from tf1281_baseline_checks import checks
        out=checks(p,op)
    else:raise ValueError(mode)
    print(out['status'],flush=True)
