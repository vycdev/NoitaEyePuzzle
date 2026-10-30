#!/Users/vycdev/eyeloop/venv/bin/python
import hashlib,itertools,json,pathlib,subprocess
R=pathlib.Path('results/k0_constructive_witness_independent_redteam_20261030')
sealed=json.loads((R/'SEAL.json').read_text()); raw=(R/'generated/witness.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==sealed['witness_sha256']
producer=json.loads(subprocess.check_output(['git','show','e30c2e70:results/support_lateness_tradeoff_20261030/CONSTRUCTIVE.json']))
blob=subprocess.check_output(['git','rev-parse','e30c2e70:results/support_lateness_tradeoff_20261030/CONSTRUCTIVE.json'],text=True).strip();assert blob==sealed['producer']['blob']
observed=json.loads(raw); rows=[]
for mine,theirs in zip(observed['cases'],producer['cases'],strict=True):
    assert (mine['key']['N'],mine['key']['A'],mine['key']['m'])==(theirs['N'],theirs['A'],theirs['m'])
    tests={}
    for f in ('Q','read','actions'):tests['key.'+f]=mine['key'][f]==theirs['key'][f]
    for f in ('plaintext','outputs'):tests[f]=mine[f]==theirs[f]
    tests['support']=mine['support']==theirs['triangle_support'];tests['conflicts']=mine['conflicts']==theirs['triangle_conflicts']
    tests['S2_three_body']=mine['lag']['S2']==theirs['S2_three_body'];tests['E8']=mine['lag']['E8']==theirs['E8']
    h=mine['lag']['lag_counts'];toy=sum(h[:2])/sum(h[:8]) if sum(h[:8]) else None
    tests['E2of8']=toy==theirs['E2of8']
    rows.append({'N':theirs['N'],'A':theirs['A'],'checks':tests,'all_match':all(tests.values()),'tapes_equal':mine['key']['tapes']==theirs['key']['tapes'],'toy_E2of8':toy})
receipt={'classification':'EXPOSED_VALUE_COMPARISON_ONLY','all_compared_fields_match':all(x['all_match'] for x in rows),'case_count':len(rows),'producer_git_blob':blob,'cases':rows,'not_blind':True,'not_witness_gate_credit':True}
(R/'COMPARISON.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print(json.dumps(receipt))
