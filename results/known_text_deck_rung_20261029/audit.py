"""Post-seal evaluator diagnostics, never an unknown-key recovery method.

Constructive training-equivalent keys use planted components. They cannot pass
the solver rung. A generating swap is free only if all output dependency paths
avoid both endpoints at that exact layer, including every repeated occurrence.
"""
from collections import deque
import importlib.util
from itertools import combinations
import json
import math
from pathlib import Path
import random
import subprocess
import sys
import time

sys.dont_write_bytecode=True
from run import OUT, GEN, ROOT, PY, clock, env, read, save, key_legal, sha
from verify import encrypt, decrypt, equivalent, permutation


def compose_swaps(n,pairs):
    row=list(range(n))
    for x,y in pairs: row[x],row[y]=row[y],row[x]
    return row


def factor(key,m):
    if key.get('pairs') is not None: return key['pairs']
    n=len(key['D']); inverse=[key['S'].index(i) for i in range(n)]
    allpairs=[]
    for row in key['U']:
        target=[inverse[x] for x in row]; cur=list(range(n)); pairs=[]
        for i in range(n):
            if cur[i]!=target[i]:
                j=cur.index(target[i]); cur[i],cur[j]=cur[j],cur[i]; pairs.append([i,j])
        assert cur==target and len(pairs)<=m and (m-len(pairs))%2==0
        while len(pairs)<m: pairs.extend([[0,1],[0,1]])
        allpairs.append(pairs)
    return allpairs


def dependencies(k,known):
    n=len(k['D']); queries=[set() for _ in k['r']]; initial=set(); count=0
    for b in known:
        for t,a in enumerate(b['pt']):
            q=k['r'][a]
            for letter in reversed(b['pt'][:t]):
                queries[letter].add(q); q=k['U'][letter][q]; count+=1
            initial.add(q)
            assert k['D'][q]==b['ct'][t]
    return queries,initial,count


def residual_one(p,truth):
    k=truth['key']; n=p['N']; m=p['m']; pairs=factor(k,m)
    query,initial,visits=dependencies(k,p['known'])
    joint=json.loads(json.dumps(k)); letters=[]; samples=[]
    all_free=0; logbound=0
    for a,ps in enumerate(pairs):
        assert [k['S'][q] for q in compose_swaps(n,ps)]==k['U'][a]
        # U = S tau0 ... tau(m-1), evaluated from right to left.
        needed=[set() for _ in ps]
        for original in query[a]:
            q=original
            for j in reversed(range(m)):
                needed[j].add(q); x,y=ps[j]
                if q==x: q=y
                elif q==y: q=x
            assert k['S'][q]==k['U'][a][original]
        free=[j for j,(x,y) in enumerate(ps) if x not in needed[j] and y not in needed[j]]
        all_free+=len(free)
        count=1; chosen=None; selected=None; outside_count=0
        if free:
            selected=min(free,key=lambda j:(len(needed[j]),j))
            outside=sorted(set(range(n))-needed[selected]); outside_count=len(outside)
            prefix=k['S'][:]
            for x,y in ps[:selected]: prefix[x],prefix[y]=prefix[y],prefix[x]
            suffix=compose_swaps(n,ps[selected+1:])
            count=0
            for x,y in combinations(outside,2):
                row=[prefix[y if q==x else x if q==y else q] for q in suffix]
                assert all(row[q]==k['U'][a][q] for q in query[a])
                if any(row[r]==k['r'][a] for r in k['r']): continue
                count+=1
                if chosen is None and row!=k['U'][a]: chosen=(row,[x,y])
            assert count>=1
            if chosen:
                joint['U'][a]=chosen[0]
                joint['pairs']=json.loads(json.dumps(pairs)) if 'pairs' not in joint or joint['pairs'] is None else joint['pairs']
                joint['pairs'][a][selected]=chosen[1]
                samples.append(dict(letter=p['alphabet'][a],layer=selected,pair=chosen[1]))
        logbound+=math.log2(count)
        letters.append(dict(letter=p['alphabet'][a],action_query_sites=len(query[a]),unqueried_action_sites=n-len(query[a]),
                            free_transposition_layers=free,selected_layer=selected,selected_layer_unqueried_sites=outside_count,
                            distinct_legal_actions_in_selected_family=count))
    unqueried=sorted(set(range(n))-initial)
    # One remaining label is forced by permutation completion. Two or more
    # supply genuine assignment freedom with all other components fixed.
    unresolved=len(unqueried) if len(unqueried)>=2 else 0
    logbound+=math.lgamma(len(unqueried)+1)/math.log(2)
    deck_change=None
    if len(unqueried)>=2:
        x,y=unqueried[:2]
        joint['D'][x],joint['D'][y]=joint['D'][y],joint['D'][x]
        deck_change=[x,y]
    assert all(encrypt(joint,b['pt'])==b['ct'] for b in p['known'])
    assert key_legal(joint,p)['legal']
    predicted=encrypt(joint,truth['held_pt'])
    correct=sum(x==y for x,y in zip(predicted,truth['held_ct']))
    eq=equivalent(k,joint)
    if correct<len(predicted): assert not eq['equivalent']
    return dict(id=p['id'],cell=p['cell'],bodies=len(p['known']),letters=letters,
                oracle_query_visits=visits,free_transposition_layers_total=all_free,
                unresolved_deck_labels=unresolved,unqueried_initial_sites=len(unqueried),distinct_initial_sites=len(initial),
                certified_training_key_class_log2_lower_bound=logbound,
                changed_letter_actions=len(samples),representative_changes=samples,
                representative_deck_swap=deck_change,nontrivial_alternative=bool(samples or deck_change),
                representative_reencrypts_all_training=True,
                representative_held_correct=correct,representative_held_total=len(predicted),
                representative_held_accuracy=correct/len(predicted),representative_all_word_equivalence=eq,
                interpretation='Oracle-conditioned constructive lower bound at one planted legal key; not a count of all feasible keys, not an unknown-key solver output. Free-layer count depends on the displayed exact-m factorization.')


def residual():
    clock('postseal_before_residual')
    seals={x['id'] for x in [json.loads(line) for line in (OUT/'OUTPUT_SEALS.jsonl').read_text().splitlines()]}
    assert all(f'pilot_{i}' in seals for i in range(4))
    rows=[]
    for job in read('JOBS.json'):
        p=read('generated/solver_worktree/'+job['id']+'.packet.json')
        truth=read('generated/evaluator/'+job['id']+'.json')
        rows.append(residual_one(p,truth))
    save('RESIDUAL.json',dict(cases=rows,coordinate_gauge_log2=math.lgamma(84)/math.log(2),
                            gauge_does_not_change_predictions=True))
    clock('postseal_residual_checkpoint')


def controls():
    clock('postseal_before_controls')
    seals=[json.loads(x) for x in (OUT/'OUTPUT_SEALS.jsonl').read_text().splitlines()]
    for s in seals:
        assert sha(GEN/'solver_worktree'/f"{s['id']}.output.json")==s['sha256']
    reset_certificates=[]
    def lcp(x,y):
        t=0
        while t<min(len(x),len(y)) and x[t]==y[t]: t+=1
        return t
    for i in range(2):
        ident=f'pilot_{i}.null'; p=read('generated/solver_worktree/'+ident+'.packet.json')
        conflicts=[]
        for x,y in combinations(range(len(p['known'])),2):
            a,b=p['known'][x],p['known'][y]
            u,v=lcp(a['pt'],b['pt']),lcp(a['ct'],b['ct'])
            if u!=v: conflicts.append(dict(bodies=[x,y],plaintext_lcp=u,ciphertext_lcp=v))
        reset_certificates.append(dict(id=ident,impossible_by_injective_reset_prefix=bool(conflicts),conflicts=conflicts))
    physical=[]
    for job in read('JOBS.json'):
        p=read('generated/solver_worktree/'+job['id']+'.packet.json')
        truth=read('generated/evaluator/'+job['id']+'.json'); k=truth['key']
        assert key_legal(k,p)['legal']
        chars=0
        for b in p['known']+[dict(pt=truth['held_pt'],ct=truth['held_ct'])]:
            assert encrypt(k,b['pt'])==b['ct']
            pt,valid=decrypt(k,b['ct']); assert valid and pt==b['pt']; chars+=len(pt)
        rng=random.Random(123910000+p['trial']); g=list(range(p['N'])); rng.shuffle(g)
        deck=[None]*p['N']; S=[None]*p['N']; U=[[None]*p['N'] for _ in k['U']]
        for q in range(p['N']):
            deck[g[q]]=k['D'][q]; S[g[q]]=g[k['S'][q]]
            for a,u in enumerate(k['U']): U[a][g[q]]=g[u[q]]
        conjugate=dict(D=deck,S=S,r=[g[x] for x in k['r']],U=U)
        assert key_legal(conjugate,p)['legal'] and equivalent(k,conjugate)['equivalent']
        assert all(encrypt(conjugate,b['pt'])==b['ct'] for b in p['known'])
        physical.append(dict(id=p['id'],characters=chars,legal=True,independent_inverse_decoder=True,
                             coordinate_gauge_all_word_equivalence=True))
    # Small complete-key validation is unrelated to step104 return-set counts.
    # All known ciphertext symbols are used; compare exact SAT to explicit full
    # key enumeration for N5/A2/m1, never extrapolating the count to full size.
    from itertools import permutations, product
    from solver import solve
    # A diagnostic copy fixes every generating endpoint as well as S/r/U.
    # The frozen primary solver and its worktree copy remain unchanged.
    source=(OUT/'solver.py').read_text()
    needle="    if fixed:\n        for x, v in zip(readers, fixed['r']): s.add(x == val(v))"
    replacement="""    if fixed:
        for variables, values in zip(endpoints, fixed['swaps']):
            for (x,y),(vx,vy) in zip(variables, values):
                s.add(x == val(vx), y == val(vy))
        for x, v in zip(readers, fixed['r']): s.add(x == val(v))"""
    assert source.count(needle)==1
    control_path=GEN/'fixed_components_control_solver.py'
    control_path.write_text(source.replace(needle,replacement))
    spec=importlib.util.spec_from_file_location('step123_fixed_component_control',control_path)
    control=importlib.util.module_from_spec(spec); spec.loader.exec_module(control)
    fullchecks=[]
    for ident in ['main_0_0','main_0_1','main_1_0','main_2_0']:
        p=read('generated/solver_worktree/'+ident+'.packet.json')
        k=read('generated/evaluator/'+ident+'.json')['key']; n=p['N']; g=k['D']; inv=[g.index(i) for i in range(n)]
        fixed=dict(D=list(range(n)),r=[g[x] for x in k['r']],
                   S=[g[k['S'][inv[i]]] for i in range(n)],
                   U=[[g[u[inv[i]]] for i in range(n)] for u in k['U']],
                   swaps=[[sorted([g[x],g[y]]) for x,y in row] for row in factor(k,p['m'])])
        result=control.solve(p,30,fixed)
        assert result['status']=='sat',(ident,result)
        assert all(encrypt(result['key'],b['pt'])==b['ct'] for b in p['known'])
        fullchecks.append(dict(id=ident,status=result['status'],seconds=result['seconds'],
                               path_variables=result['path_variables'],all_components_supplied=True))
        if ident=='main_0_0':
            wrong=json.loads(json.dumps(p)); wrong['known'][-1]['ct'][-1]=(wrong['known'][-1]['ct'][-1]+1)%n
            result=control.solve(wrong,30,fixed)
            assert result['status']=='unsat',result
            fullchecks.append(dict(id=ident+'_last_symbol_wrong',status=result['status'],seconds=result['seconds'],all_components_supplied=True))
    n=5; a=2; rng=random.Random(123900000)
    basekeys=[]
    for S in permutations(range(n)):
        orbit={0}; q=S[0]
        while q not in orbit: orbit.add(q); q=S[q]
        if q!=0 or len(orbit)!=n: continue
        for r in permutations(range(n),a):
            if any(S[x] in r for x in r): continue
            choices=[]
            for letter in range(a):
                us=[]
                for x,y in combinations(range(n),2):
                    u=list(S); u[x],u[y]=u[y],u[x]
                    if all(u[x]!=r[letter] for x in r): us.append(u)
                choices.append(us)
            for u in product(*choices): basekeys.append(dict(D=list(range(n)),r=list(r),S=list(S),U=list(u)))
    checks=[]
    for i in range(4):
        k=basekeys[rng.randrange(len(basekeys))]
        texts=[[rng.randrange(a) for _ in range(8)] for _ in range(3)]
        known=[dict(pt=t,ct=encrypt(k,t)) for t in texts]
        for null in (False,True):
            ks=json.loads(json.dumps(known))
            if null:
                for b in ks: rng.shuffle(b['pt'])
            p=dict(N=n,A=a,m=1,cell='uniform-m1',known=ks)
            count=sum(all(encrypt(key,b['pt'])==b['ct'] for b in ks) for key in basekeys)
            result=solve(p,15)
            assert result['status']==('sat' if count else 'unsat'),(count,result['status'])
            if count: assert all(encrypt(result['key'],b['pt'])==b['ct'] for b in ks)
            checks.append(dict(case=i,null=null,exhaustive_witnesses=count,z3_status=result['status'],seconds=result['seconds']))
    save('VALIDATION.json',dict(output_seals_verified=len(seals),supplied_key_cases=physical,
                                supplied_key_characters=sum(x['characters'] for x in physical),
                                null_reset_certificates=reset_certificates,
                                fullsize_all_components_smt_checks=fullchecks,
                                diagnostic_solver_sha256=sha(control_path),
                                tiny_legal_gauge_keys=len(basekeys),tiny_complete_comparisons=checks))
    clock('postseal_controls_checkpoint')


def certificates():
    clock('before_alternative_certificate_export')
    rows=[]
    for r in read('RESIDUAL.json')['cases']:
        p=read('generated/solver_worktree/'+r['id']+'.packet.json')
        truth=read('generated/evaluator/'+r['id']+'.json'); k=json.loads(json.dumps(truth['key']))
        ps=factor(k,p['m'])
        for change in r['representative_changes']:
            a=p['alphabet'].index(change['letter'])
            ps[a][change['layer']]=change['pair']
        k['pairs']=ps
        k['U']=[[k['S'][q] for q in compose_swaps(p['N'],pairs)] for pairs in ps]
        if r['representative_deck_swap'] is not None:
            x,y=r['representative_deck_swap']; k['D'][x],k['D'][y]=k['D'][y],k['D'][x]
        assert key_legal(k,p)['legal']
        assert all(encrypt(k,b['pt'])==b['ct'] for b in p['known'])
        predicted=encrypt(k,truth['held_pt'])
        correct=sum(x==y for x,y in zip(predicted,truth['held_ct']))
        assert correct==r['representative_held_correct']
        name='generated/certificates/'+r['id']+'.json'
        save(name,dict(id=r['id'],key=k,training_packet_sha256=sha(GEN/'solver_worktree'/f"{r['id']}.packet.json"),
                       training_reencrypts_exactly=True,held_prediction=predicted,
                       held_differences=[i for i,(x,y) in enumerate(zip(predicted,truth['held_ct'])) if x!=y]))
        rows.append(dict(id=r['id'],path=name,sha256=sha(OUT/name),training_reencrypts_exactly=True,
                         held_correct=correct,held_total=len(predicted)))
    save('CERTIFICATES.json',dict(cases=rows,scope='Post-seal oracle alternatives reconstructed independently from compact RESIDUAL changes; no primary solver success.'))
    clock('alternative_certificate_export_checkpoint')


if __name__=='__main__':
    if len(sys.argv)!=2 or sys.argv[1] not in ('residual','controls','certificates'): raise SystemExit('residual|controls|certificates')
    globals()[sys.argv[1]]()
