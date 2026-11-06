"""Independently verify decoder nogoods, then recheck UNSAT with Glucose3."""
from rj1130_free_sat import *
from pysat.solvers import Glucose3

def verify(m,ct,label,n=83,A=27):
    obj=read(G/f'outputs/{label}.json');rows=[]
    for s in obj['settings']:
        if s['status']!='COMPLETE':continue
        k=s['mechanical'];proof=read(ROOT/s['nogoods']['path']);text=f'{n} {A} {len(proof)}\n'+acts_text(m,k,n,A);bounds=[0 if row else-1 for row in ct]
        cnf=[];top=n*n
        for group in [[g*n+p+1 for p in range(n)]for g in range(n)]+[[g*n+p+1 for g in range(n)]for p in range(n)]:
            enc=CardEnc.equals(group,bound=1,top_id=top,encoding=EncType.seqcounter);top=enc.nv;cnf.extend(enc.clauses)
        for row in ct:
            if row:cnf.extend([[-(row[0]*n+p+1)]for p in range(A,n)])
        for b,t,fixed in proof:
            text+=f'{t+1} {len(fixed)}\n'+' '.join(map(str,ct[b][:t+1]))+'\n'+' '.join(f'{g} {p}'for g,p in fixed)+'\n';bounds[b]=max(bounds[b],t);cnf.append([-(g*n+p+1)for g,p in fixed])
        inp=G/f'inputs/{label}_k{k}.certificate.txt';inp.write_text(text);rec=json.loads(subprocess.check_output([str(G/'free_check')],input=text,text=True,timeout=120))
        assert rec['status']=='VALID',('INVALID_NOGOOD_CERTIFICATE',m,label,k,rec)
        # Complete settings may have returned keys; their final SAT formula also
        # blocks all returned full namings. Check the zero-key UNSAT case here.
        witnesses=[w for w in obj['witnesses']if w['mechanical']==k]
        if witnesses:
            for w in witnesses:
                inverse=[0]*n
                for p,g in enumerate(w['naming']):inverse[g]=p
                cnf.append([-(g*n+inverse[g]+1)for g in range(n)])
        with Glucose3(bootstrap_with=cnf)as independent:
            sat=independent.solve();assert sat is False,'Independent SAT completion differs'
        rows.append(dict(mechanical=k,status='CERTIFIED_COMPLETE',nogoods=rec,independent_solver='Glucose3 vs productionMinisat22',core_prefix_last_clock=bounds,core_observation_count=sum(t+1 for t in bounds),reported_keys=len(witnesses),input=pin(inp),trace=s['nogoods']))
    return dict(model=m,label=label,settings=rows,complete_settings=len(rows),whole_domain_dead=(len(rows)==4 and obj['keys']==0),qualification='Every learned prefix nogood independently refuted using PUSH positions; separate SAT engine checks permutation CNF+nogoods UNSAT. Prefix union is a checked killing core, not claimed deletion-minimal for free naming.')

def main():
    subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/rj1130_free_check.cpp'),'-o',str(G/'free_check')],check=True)
    results=[]
    pilot=read(R/'FREE_PILOT1130.json')
    for row in pilot['rows']:
        m=row['model']
        for c in range(2):
            label=f'free_pilot_{m}_{c}';ct=read(G/f'inputs/{label}.json')['ciphertext'];results.append(verify(m,ct,label))
            # Both answers were opened by the evaluator only after both seals.
            p=read(G/f'answers/free_pilot_{m}_{c}.json');inverse=[0]*83
            for origin,g in enumerate(p['key']['naming']):inverse[g]=origin
            o=read(G/f'outputs/{label}.json');s=next(s for s in o['settings']if s['mechanical']==p['key']['mechanical']);proof=read(ROOT/s['nogoods']['path'])
            assert all(any(inverse[g]!=origin for g,origin in fixed)for b,t,fixed in proof),'FAILED_CONTROL_TRUE_NAMING_REMOVED'
            results[-1]['true_naming_satisfies_all_learned_clauses']=True
            label=f'free_pilot_null_{m}_{c}'
            if(G/f'outputs/{label}.json').exists():results.append(verify(m,read(G/f'inputs/{label}.json')['ciphertext'],label))
        if(R/'FREE_EYE1130.json').exists():
            label=f'free_Eye_{m}';ct=read(G/f'inputs/EYE_INPUT.json')['ciphertext'];results.append(verify(m,ct,label))
            for c in range(4):
                label=f'free_Eye_null_{m}_{c}'
                if(G/f'outputs/{label}.json').exists():results.append(verify(m,read(G/f'inputs/EYE_NULL_{c}.json')['ciphertext'],label))
    write(R/'FREE_CERTIFICATES1130.json',dict(status='PASS',rows=results))
    print(json.dumps(dict(status='PASS',packets=len(results),complete_settings=sum(r['complete_settings']for r in results),whole_dead=sum(r['whole_domain_dead']for r in results))))
if __name__=='__main__':main()
