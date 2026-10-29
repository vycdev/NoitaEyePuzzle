"""Post-seal independent physical/assignment/seed and summary regeneration."""
import hashlib,itertools,json,math
from fractions import Fraction
from pathlib import Path
from common import ROOT,REPO,save,clock,digest,history,canon

def independent_encode(key,text):
    n=key['n'];a=key['a'];assert sorted(key['S'])==list(range(n))
    assert len(set(key['read']))==a
    for j,(u,ps) in enumerate(zip(key['actions'],key['pairs'])):
        t=list(range(n))
        for x,y in ps:assert x!=y;t[x],t[y]=t[y],t[x]
        assert u==[key['S'][x] for x in t]
        assert all(u[r]!=key['read'][j] for r in key['read'])
    outputs=[]
    for word in text:
        # Follow each emitted site backwards through preceding actions.
        body=[]
        for tick,letter in enumerate(word):
            site=key['read'][letter]
            for previous in reversed(word[:tick]):site=key['actions'][previous][site]
            body.append(key['deck'][site])
        outputs.append(body)
    return outputs

def accuracy(x,y,a):
    # Independently accumulate a confusion table; one global assignment.
    cells=[[0]*a for _ in range(a)]
    for left,right in zip(x,y):cells[left][right]+=1
    good=max(sum(cells[j][perm[j]] for j in range(a)) for perm in itertools.permutations(range(a)))
    return good/len(x),len(x)-good

def rebuild():
    oracle=json.loads((ROOT/'ORACLE_ACCESS.json').read_text());controls=json.loads((ROOT/'CONTROLS.json').read_text())
    dev=json.loads((ROOT/'DEVELOPMENT.json').read_text())
    result=dict(oracle_reproduced=len(oracle['rows']),controls=dict(supplied=sum(r['supplied_key_accuracy']==1 for r in controls['rows']),corruption=sum(r['one_symbol_corruption_detected'] for r in controls['rows']),yield_pilot=sum(r['yield_pilot']['distinct_legal_keys']>=2 for r in controls['rows'])),
        development=dict(status=dev['status'],successes=sum(r['success'] for r in dev['rows']),of=8,
            information_misses=[r['tag'] for r in dev['rows'] if r['miss_cause']=='information'],search_misses=[r['tag'] for r in dev['rows'] if r['miss_cause']=='search'],
            runtime=sum(r['seconds'] for r in dev['rows']),rows=dev['rows']),readable_text=False,owner_gate_credit=0,Eye_runs=0)
    if (ROOT/'RUNG.json').exists():
        rung=json.loads((ROOT/'RUNG.json').read_text());scaling=json.loads((ROOT/'SCALING.json').read_text())
        result['rung']=dict(status=rung['status'],plants=sum(r['success'] for r in rung['rows']),of_plants=4,nulls_accepted=sum(r['accepted'] for r in rung['nulls']),of_nulls=4,
            information_misses=[r['tag'] for r in rung['rows'] if r['miss_cause']=='information'],search_misses=[r['tag'] for r in rung['rows'] if r['miss_cause']=='search'],rows=rung['rows'],nulls=rung['nulls'],runtime=sum(r['seconds'] for r in rung['rows']+rung['nulls']))
        result['scaling']=scaling['rows']
    else:
        assert dev['status']=='SOLVER FAIL'
        result['rung']=dict(status='NOT RUN: binding development stop',attempted_plants=0,attempted_nulls=0)
        result['scaling']=dict(status='NOT RUN: Stage3 did not run')
    return result

def main():
    clock('audit_before');oracle=history();cases=[];all_hashes=[]
    for sealname in ('DEVELOPMENT_OUTPUT_SEAL','RUNG_OUTPUT_SEAL','SCALING_OUTPUT_SEAL'):
        path=ROOT/(sealname+'.json')
        if not path.exists():continue
        s=json.loads(path.read_text())
        for rel,h in s['files'].items():assert digest(ROOT/rel)==h;all_hashes.append(rel)
    for base,stem,count,n in ((197450000,'dev',8,7),(270200000,'fresh',4,7),(270400000,'scale',2,9),(270500000,'scale',2,11)):
        if stem!='dev' and not (ROOT/'RUNG.json').exists():continue
        for tag in range(base,base+count):
            packet=json.loads((ROOT/f'generated/solver/{stem}{tag}.input.json').read_text())
            ans=json.loads((ROOT/f'generated/evaluator/{stem}{tag}.answer.json').read_text())
            p,ct,recreated=oracle.make_case(n,4,tag)
            p=json.loads(json.dumps(p));recreated=json.loads(json.dumps(recreated))
            assert packet['params']==p and ct==packet['ciphertext'] and recreated==ans
            assert independent_encode(ans['key'],ans['plaintext'])==ct
            output=json.loads((ROOT/f'generated/solver/{stem}{tag}.output.json').read_text());acc=None;distance=None
            certpath=None
            if output['selected_key'] is not None:
                assert independent_encode(output['selected_key'],output['selected_text'])==ct
                acc,distance=accuracy([x for row in ans['plaintext'] for x in row],[x for row in output['selected_text'] for x in row],p['a'])
                true=[x for row in ans['plaintext'] for x in row];ret=[x for row in output['selected_text'] for x in row]
                perm=min(perm for perm in itertools.permutations(range(p['a'])) if sum(x!=perm[y] for x,y in zip(true,ret))==distance)
                renamed=[[perm[x] for x in row] for row in output['selected_text']]
                inverse=[perm.index(x) for x in range(p['a'])];key=output['selected_key']
                renamed_key={**key,**{field:[key[field][x] for x in inverse] for field in ('read','actions','pairs')}}
                assert independent_encode(renamed_key,renamed)==ct
                differences=[[i,j] for i,(left,right) in enumerate(zip(ans['plaintext'],renamed)) for j,(x,y) in enumerate(zip(left,right)) if x!=y]
                assert len(differences)==distance
                certpath=f'generated/evaluator/{stem}{tag}.equivalence.json'
                save(certpath,dict(tag=tag,global_alignment_permutation=perm,differences=differences,
                    planted_key=ans['key'],planted_text=ans['plaintext'],aligned_returned_key=renamed_key,aligned_returned_text=renamed,
                    identical_full_named_ciphertext=True,ciphertext_sha256=hashlib.sha256(json.dumps(ct,separators=(',',':')).encode()).hexdigest(),
                    proof='Each key has legal factorization and universal bank ejection; independent backward-action replay gives exactly the same complete named ciphertext for both texts. Every listed residual difference is therefore in this observed-ciphertext equivalence class.'))
            posterior_match=None;prior_match=None
            if n==7:
                from prior270 import recipe_mass
                from solver270 import keymass7
                prior_match=recipe_mass(ans['key'])==keymass7(ans['key']);assert prior_match
                postpath=(REPO/f'results/full_partition_scaling_20261029/generated/posterior/case{tag}.json') if stem=='dev' else (ROOT/f'generated/posterior/fresh{tag}.json')
                full=json.loads(postpath.read_text());wanted={tuple(w['plaintext']):Fraction(w['posterior']) for w in full['normalized_weights']}
                masses={tuple(w['plaintext']):Fraction(w['weight']) for w in output['classes'] if Fraction(w['weight'])>0};z=sum(masses.values())
                normalized={t:v/z for t,v in masses.items()} if z else {}
                posterior_match=normalized==wanted
            cases.append(dict(tag=tag,N=n,seed_replay=True,planted_physical_replay=True,returned_physical_replay=output['selected_key'] is not None,accuracy=acc,distance=distance,equivalence_certificate=certpath,characters=sum(p['lengths']),normalized_discovered_posterior_exact_match=posterior_match,independent_N7_prior_formula_match=prior_match))
    nulls=[]
    if (ROOT/'RUNG.json').exists():
        from rung270 import frozen_null
        rung=json.loads((ROOT/'RUNG.json').read_text())
        for i in range(4):
            tag=270300000+i;plant=json.loads((ROOT/f'generated/solver/fresh{270200000+i}.input.json').read_text())
            packet=json.loads((ROOT/f'generated/solver/fresh{tag}.input.json').read_text());assert packet==frozen_null(plant,tag)
            assert oracle.old.tree(packet['ciphertext'])==packet['params']['prefix']
            assert all(x!=y for row in packet['ciphertext'] for x,y in zip(row,row[1:]))
            assert rung['nulls'][i]['finite_physical_key_census']['complete_keys']==0
            assert rung['nulls'][i]['finite_physical_key_census']['key_combinations_containing_first_label']==108380160
            nulls.append(dict(tag=tag,seed_replay=True,opening_partition=True,no_double=True,physical_full_key_count=0))
    # Recompute accuracy from independent contingency tables, compare compact rows.
    expected=rebuild();bytag={r['tag']:r for r in expected['development']['rows']}
    if (ROOT/'RUNG.json').exists():
        bytag.update({r['tag']:r for r in expected['rung']['rows']});bytag.update({r['tag']:r for r in expected['scaling']})
    for r in cases:
        if r['accuracy'] is not None:assert abs(r['accuracy']-bytag[r['tag']]['accuracy'])<1e-14
    first=json.dumps(expected,sort_keys=True,allow_nan=False)
    second=json.dumps(rebuild(),sort_keys=True,allow_nan=False);assert first==second
    save('SUMMARY.json',expected)
    # Frozen solver and every recorded dependency remain unchanged.
    frozen=json.loads((ROOT/'DEVELOPMENT_PROTOCOL.json').read_text())['initial_seal']
    assert all(digest(ROOT/x)==h for x,h in frozen.items())
    if (ROOT/'SOLVER_FREEZE.json').exists():
        frozen=json.loads((ROOT/'SOLVER_FREEZE.json').read_text())['files']
        assert all(digest(REPO/x)==h for x,h in frozen.items())
    save('AUDIT.json',dict(status='PASS',cases=cases,nulls=nulls,outputs_seal_checked=len(all_hashes),summary_clean_regeneration_sha256=hashlib.sha256(first.encode()).hexdigest(),summary_regeneration_twice_identical=True,post_seal_solver_changes=[],checkpoint=clock('audit_checkpoint')))
    print(json.dumps(dict(status='PASS',plants=len(cases),nulls=len(nulls),summary_sha256=hashlib.sha256(first.encode()).hexdigest())))
if __name__=='__main__':main()
