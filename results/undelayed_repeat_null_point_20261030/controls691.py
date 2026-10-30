"""Serialized consumer fixtures; graph/floor runner tests remain separate."""
import itertools,json,pathlib,tempfile
from consumer691 import ROLES,consume,completion

D=pathlib.Path(__file__).resolve().parent
G=D/'generated'/'consumer_controls';G.mkdir(parents=True,exist_ok=True)

def fixture(discord=True):
    jobs=[];rows=[]
    for i in range(4096):
        for arm in ROLES:
            q={'trial':691300000+i,'id':arm};jobs.append(q)
            yes=discord and i<64 and arm in ('K0','R_8_0')
            rows.append({**q,'parent_id':arm[:-5] if arm.endswith('_NULL') else None,'language':'en' if i%2==0 else 'fi','source_hash':f'fixture-{i}','status':'OK','R':363 if yes else 0,'J':111 if yes else 0,'M':252 if yes else 0,'Q':yes,'C':yes,'E':yes})
    return jobs,rows

def run_case(name,jobs,rows):
    d=G/name;d.mkdir(exist_ok=True)
    (d/'jobs.json').write_text(json.dumps(jobs))
    (d/'rows.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in rows))
    return consume(d/'jobs.json',d/'rows.jsonl',d/'out')

def reject(jobs,rows):
    try:run_case('bad',jobs,rows)
    except ValueError:return
    raise AssertionError('fault not rejected')

def main():
    jobs,rows=fixture(True);v=run_case('discord',jobs,rows)
    for a in ('K0','R_8_0'):
        assert v['scopes']['all'][a]['events']['E']['observed']==64
        assert v['scopes']['all'][a+'_NULL']['events']['E']['observed']==0
        x=v['pairs']['all'][a+'>'+a+'_NULL:E'];assert (x['original_only'],x['null_only'],x['p_worst'])==(64,0,2**-64)
    rev=run_case('reverse',list(reversed(jobs)),list(reversed(rows)));assert rev==v
    assert (G/'discord/out/TABLE.md').read_text()==(G/'reverse/out/TABLE.md').read_text()
    zjobs,zrows=fixture(False);zero=run_case('zero',zjobs,zrows)
    assert zero['pairs']['all']['K0>K0_NULL:E']['p_worst']==1
    reject(jobs,rows[:-1]);reject(jobs,rows+[rows[0]])
    wrong=[dict(x) for x in rows];wrong[1]['parent_id']='R_8_0';reject(jobs,wrong)
    caps=[dict(x) for x in zrows]
    for x in caps:
        if x['id']=='K0_NULL':
            x['status']='NULL_CAP'
            for k in ('R','J','M','Q','C','E'):x.pop(k)
    cap=run_case('all_caps',zjobs,caps)
    assert cap['scopes']['all']['K0_NULL']['caps']==4096
    assert cap['scopes']['all']['K0_NULL']['events']['E']['upper_count']==4096
    assert not cap['significance_eligible']
    for n in range(1,6):
        for parents in itertools.product((False,True),repeat=n):
            pairs=[(x,None) for x in parents];b=completion(pairs)
            exact=[completion(list(zip(parents,x)))['p_worst'] for x in itertools.product((False,True),repeat=n)]
            assert abs(b['p_best']-min(exact))<1e-14 and abs(b['p_worst']-max(exact))<1e-14
    receipt={'status':'PASS','allocated_fixture_roles':16384,'clear_discordance':'64:0','one_sided_p':2**-64,'zero_discordance_p':1,'all_failed_null_caps':4096,'completion_exhaustive_up_to':5,'storage_order':'both reversed','missing_duplicate_wrong_parent':'rejected','limitation':'Consumer-only controls; not the required real runner fault injections.'}
    (D/'CONSUMER_PRECHECK.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
