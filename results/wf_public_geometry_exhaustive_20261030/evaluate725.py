"""Only evaluator opens answers, after every requested solver output is sealed."""
from common725 import *
from reference725 import *
from report725 import language_score,validate_rows
def legal_completions(result):
    return sum(2**sum(b<0 for b in q['choices']) for q in result['keys'])
def truth_verify(p):
    key=p['key'];pt=p['pt']
    target=p.get('original',p['S'])
    assert [physical(key,s) for s in pt]==target
    assert [physical(key,s,True) for s in target]==pt
    assert [len(s) for s in pt]==LENGTHS and tree(pt)==PREFIX
    if p['kind'] not in ('K0','protected'):
        bits=[0 if a<3 else c if p['geometry'].startswith('RF') else c-1 for a,c in enumerate(key['choices'])]
        assert actions(p['geometry'],len(key['read']),bits)==key['actions']
    return sum(map(len,pt))
def evaluate(p,result,cap):
    truth_verify(p);certify(result,p['S']);n=sum(map(len,p['pt']))
    shares=[sum(a==b for s,t in zip(p['pt'],q['pt']) for a,b in zip(s,t))/n for q in result['keys']]
    # No selection by the hidden answer: all returned candidates must satisfy the gate.
    share=min(shares,default=0)
    success=result['complete'] and max(result['seconds'],result['process_seconds'])<=cap and bool(shares) and share>=.98
    return {'id':p['id'],'complete':result['complete'],'certified':True,'correct_share':share,'maximum_correct_share':max(shares,default=0),'candidate_shares':shares,'nodes':result['nodes'],'seconds':result['seconds'],'process_seconds':result['process_seconds'],'key_cubes':len(result['keys']),'legal_keys':legal_completions(result),'success':success,'all_candidates_reencrypt':True,'equivalence_certificate':'each alternative plaintext physically reencrypts to every ciphertext body under its legal returned key','language_scores':[language_score(q['pt']) for q in result['keys']]}
def seal_outputs(results,path):
    save(path,{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'answers_opened_by_evaluator':False,'rows':[{'id':i,'sha256':sha(p),'bytes':p.stat().st_size} for i,p in results]})
def verify_seal(results,path):
    seal=read(path)
    assert seal['answers_opened_by_evaluator'] is False
    assert seal['rows']==[{'id':i,'sha256':sha(p),'bytes':p.stat().st_size} for i,p in results]
