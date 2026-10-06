"""Independently replay the saved restricted-domain synthetic encoder plant."""
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
SIM = ROOT / 'results/aki_25cell_independent_screen_v1/screen.py'
SIM_SHA = '5b5b72812f86cfa17c518939f060c6c375d4e249d699b10a177aa8d115b11fee'
RESULT = ROOT / 'results/aki_restricted_encoder_controls_v2/result.json'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write(name, obj):
    with (OUT/name).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(obj,stream,indent=2)
        stream.write('\n')


def main():
    write('STARTED.json', {'utc':datetime.now(timezone.utc).isoformat(),
        'review_sha256':sha(Path(__file__).read_bytes()),'simulator_sha256':SIM_SHA,
        'plant':str(RESULT.relative_to(ROOT)),
        'scope':'Saved synthetic replay only; no actual or public/private corpus access.'})
    assert sha(SIM.read_bytes()) == SIM_SHA
    spec=importlib.util.spec_from_file_location('independent_aki_replay',SIM)
    sim=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sim)
    raw=RESULT.read_bytes()
    data=json.loads(raw)
    assert data['status']=='PASS_RESTRICTED_DOMAIN_SYNTHETIC'
    lengths=[115,115,114,114,114,114,114,114]
    phases=[0,1,2,0,1,2,0,1]
    assert data['body_lengths']==lengths and data['phases']==phases
    key=data['key']
    assert len(key)==len(set(key))==25
    union=set()
    for values,tape,text,n,phase in zip(data['values'],data['tapes'],data['plaintexts'],lengths,phases,strict=True):
        assert len(values)==len(tape)==len(text)==n
        assert all(type(v) is int and 0<=v<=82 for v in values)
        computed=sim.index_tape(values,phase)
        assert tuple(tape)==computed
        assert ''.join(key[i] for i in computed)==text
        assert set(computed)==set(range(25))
        union.update(values)
    result={'status':'PASS_SAVED_SYNTHETIC_REPLAY',
        'producer_result_sha256':sha(raw),'bodies':8,'events':sum(lengths),
        'all25_output_labels_in_each_body':True,'distinct_input_values':len(union),
        'input_min':min(union),'input_max':max(union),
        'full83_input_coverage':union==set(range(83)),
        'unknown_key_recovery':False,'natural_text_control':False,
        'scope':'Checks feasibility and literal output of the known-key balanced synthetic plant. Does not rerun beam search or validate unknown-key recovery.'}
    write('result.json',result)
    print(json.dumps(result))


if __name__=='__main__': main()
