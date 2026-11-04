"""Independent recount of the fresh replacement gate and its frozen selection."""
from fpm991_common import *
from fpm991_physical import replay
import fpm991_recount

def main():
    fpm991_recount.main()
    f=read(R/'FREEZE991_V2.json');scripts=0
    for path,h in f['scripts'].items():assert sha(ROOT/path)==h,path;scripts+=1
    for path,h in read(R/'FREEZE_PUSHED991_V2.json')['documents'].items():assert sha(R/path)==h
    result=read(R/'GATE991_V2_RESULT.json');all_calls=[json.loads(s)for s in (G/'calls991.jsonl').read_text().splitlines()];lookup={s['name']:s for s in all_calls};audit=[]
    for item in result['rows']:
        if not item.get('calls'):continue
        model=item['model'];index=read(G/f'GATEV2_{model}_CALL_INDEX.json');rows=[]
        for i in range(4):
            ans=read(G/'answers'/f'gatev2_{model}_{i}.json');ct=read(G/'inputs'/f'gatev2_{model}_{i}.json')['ciphertext']
            rr=[x for x in index if x['tag']==f'p{i}'];right=next((x for x in rr if x['index']==ans['hidden_index']),None)
            controls=[x for x in index if x['tag'].startswith(f'n{i}_')or(x['tag']==f'p{i}'and x['index']!=ans['hidden_index'])]
            clean=len(controls)==1001 and all(lookup[x['name']]['exhaustive']and lookup[x['name']]['hits']==0 for x in controls)
            hh=[]
            if right:hh=[json.loads(s)for s in(G/'outputs'/(right['name']+'.jsonl')).read_text().splitlines()][:-1]
            hh=sorted(hh,key=lambda h:(h['w'],h['q']));correct=0
            if hh:
                h=hh[0];replay(model,h['w'],h['q'],h['text'],ct);replay(model,ans['w'],ans['q'],ans['text'],ct)
                correct=sum(a==b for x,y in zip(h['text'],ans['text'])for a,b in zip(x,y))
            recovered=bool(hh)and correct>=1007 and clean
            assert recovered==item['rows'][i]['recovery']
            rows.append(dict(plant=i,correct=correct,recovery=recovered,controls_empty=clean,positive_census_exhaustive=bool(right)and lookup[right['name']]['exhaustive']))
        passed=item['complete']and sum(x['recovery']for x in rows)>=3 and all(x['controls_empty']for x in rows)
        assert passed==item['passed'];audit.append(dict(model=model,passed=passed,rows=rows,calls=len(index)))
    for p in R.glob('GATEV2_INPUT_SEAL_*.json'):
        for d in read(p)['records']:
            assert sha(G/'inputs'/d['name'])==d['sha256']
            if 'answer_sha256'in d:assert sha(G/'answers'/d['name'])==d['answer_sha256']
    write(R/'RECOUNT991_V2.json',dict(status='PASS',rows=audit,frozen_scripts=scripts,original_cohort_regraded=False,owner_rule_checked_independently=True))
    clock('v2_recount_checkpoint')

if __name__=='__main__':main()
