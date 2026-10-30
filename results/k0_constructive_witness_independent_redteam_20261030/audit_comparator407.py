#!/Users/vycdev/eyeloop/venv/bin/python
"""Run the unchanged comparison script against in-memory mutated witness inputs."""
import contextlib, copy, hashlib, io, json, pathlib, runpy
from unittest.mock import patch
R=pathlib.Path('results/k0_constructive_witness_independent_redteam_20261030')
base=json.loads((R/'generated/witness.json').read_bytes());seal=json.loads((R/'SEAL.json').read_text())
orig_bytes=pathlib.Path.read_bytes;orig_text=pathlib.Path.read_text;captured={}
def exercise(name,mutate):
    obs=copy.deepcopy(base);mutate(obs); raw=json.dumps(obs,sort_keys=True).encode();newseal=dict(seal,witness_sha256=hashlib.sha256(raw).hexdigest());captured.clear()
    def getbytes(p):return raw if str(p).endswith('/generated/witness.json') else orig_bytes(p)
    def gettext(p,*a,**k):return json.dumps(newseal) if str(p).endswith('/SEAL.json') else orig_text(p,*a,**k)
    def puttext(p,s,*a,**k):
        assert str(p).endswith('/COMPARISON.json');captured['receipt']=json.loads(s);return len(s)
    try:
        with patch.object(pathlib.Path,'read_bytes',getbytes),patch.object(pathlib.Path,'read_text',gettext),patch.object(pathlib.Path,'write_text',puttext),contextlib.redirect_stdout(io.StringIO()):runpy.run_path(str(R/'compare.py'),run_name='__main__')
        return {'mutation':name,'result':'MATCH' if captured['receipt']['all_compared_fields_match'] else 'DISCREPANCY'}
    except (ValueError,AssertionError,KeyError,IndexError) as e:return {'mutation':name,'result':'ERROR','exception':type(e).__name__}
checks=[exercise('unchanged',lambda x:None),exercise('changed_output',lambda x:x['cases'][0]['outputs'][0].__setitem__(0,8)),exercise('changed_action',lambda x:x['cases'][0]['key']['actions'][0].__setitem__(0,8)),exercise('missing_case',lambda x:x['cases'].pop()),exercise('wrong_support',lambda x:x['cases'][0].__setitem__('support',7)),exercise('undefined_E8',lambda x:x['cases'][0]['lag'].__setitem__('E8',None)),exercise('changed_lag_endpoint',lambda x:x['cases'][0]['lag']['opportunities'].__setitem__(0,99)),exercise('changed_identity',lambda x:x['cases'][1]['maps'][0].__setitem__('identity',23)),exercise('changed_strength',lambda x:x['cases'][1]['maps'][0].__setitem__('repeat_excess',3))]
out={'unchanged_comparator':str(R/'compare.py'),'mutated_witness_rehashed':True,'results':checks,'conclusion':'The unchanged comparator reports MATCH for lag endpoint, identity and repeat-excess mutations and raises rather than reports INCOMPLETE for a missing case. Frozen required reporting sensitivity is not met.','scope':'synthetic rehashed in-memory instrumentation; no pilot output or regrading'}
(R/'COMPARATOR_AUDIT.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out))
