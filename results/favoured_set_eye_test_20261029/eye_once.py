"""Publish exact raw-key packet mapping, then make the sole gated Eye measurement.

The initial controller uses display-name shorthands as JSON dictionary keys.
Resolve this I/O metadata error before Eye access, preserving original prereg seals.
No synthetic statistic, input, threshold, fold, seed or numeric LR changes.
"""
import datetime as dt
import json
import shutil
import sys
from run import ROOT, OUT, G, verify, read, save, threshold, rows, checkpoint
from precheck import pin
from statistic import score

RAW_NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
DISPLAY_NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']

def seal_mapping():
    checkpoint('prereg_mapping_before');verify();threshold()
    assert read('AUDIT.json')['passed']
    assert pin(OUT/'PREREG.json')==read('PREREG_SEAL.json')
    assert not (OUT/'EYE_ATTEMPT.json').exists()
    for name in ['PREREG.json','PREREG_SEAL.json']:
        shutil.copyfile(OUT/name,G/('PRIOR_'+name))
    p=read('PREREG.json')
    prior=pin(G/'PRIOR_PREREG.json')
    p['eye']['historical_controller_aliases']=p['eye'].pop('names')
    p['eye'].update(raw_names=RAW_NAMES,display_names=DISPLAY_NAMES,
                    mapping='one packet in raw_names order; messages[raw_name].values[1:]; lengths98,102,117,101,136,123,118,119,113; original masks and numeric fold indices unchanged')
    p['mapping_correction']=dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),
          prior_prereg=prior,runner=pin(OUT/'eye_once.py'),audit=pin(OUT/'AUDIT.json'),
          reason='Initial controller used display shorthands as raw dictionary keys and reversed third-pair display names. Exact raw keys/order are published in related_text_models_20261025.cjs; ciphertext has not been opened. Only I/O/display metadata corrected; original numeric fold groups retained.',
          reference=pin(ROOT/'scripts/related_text_models_20261025.cjs'),eye_reads_before=0)
    (OUT/'PREREG.json').write_text(json.dumps(p,indent=2)+'\n')
    (OUT/'PREREG_SEAL.json').write_text(json.dumps(pin(OUT/'PREREG.json'),indent=2)+'\n')
    checkpoint('prereg_mapping_after');print(json.dumps(dict(sealed=pin(OUT/'PREREG.json'),raw_names=RAW_NAMES)))

def measure_once():
    checkpoint('stage4_before');verify();tau=threshold()
    assert pin(OUT/'PREREG.json')==read('PREREG_SEAL.json')
    p=read('PREREG.json')
    assert pin(OUT/'eye_once.py')==p['mapping_correction']['runner']
    assert pin(OUT/'AUDIT.json')==p['mapping_correction']['audit']
    assert p['stage0_pass'] and p['stage2_pass'] and p['stage3_pass']
    assert read('AUDIT.json')['passed']
    save('EYE_ATTEMPT.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),
                               prereg=pin(OUT/'PREREG.json')))
    # Exactly one raw read and one primary statistic invocation. No decoder call.
    raw=json.loads((ROOT/p['eye']['path']).read_text())
    bodies=[raw['messages'][name]['values'][1:] for name in p['eye']['raw_names']]
    e=score(bodies);outcome='FLAG' if e['T']>tau else 'NO_FLAG'
    ranks={}
    es=rows(G/'family_scores.jsonl')
    for name in read('FAMILY.json')['families']:
        f,s=name.split('_');values=[x['T'] for x in es if x['family']==f and x['source']==s]
        lt=sum(v<e['T'] for v in values);eq=sum(v==e['T'] for v in values)
        ranks[name]=dict(n=len(values),less=lt,equal=eq,greater=len(values)-lt-eq,
                        midrank_fraction=(lt+eq/2)/len(values))
    z=dict(T=e['T'],heldout_hits=e['heldout_hits'],tau=tau,result=outcome,
           ranks=ranks,likelihood_ratios={n:r[outcome] for n,r in p['likelihood_ratios'].items()},
           eye_packet_reads=1,statistic_calls=1,readable_text=False,
           note='Descriptive family comparison only, conditional on the frozen source/key priors. No key bits, sites, favoured-label plaintext or posterior odds.')
    save('EYE.json',z);checkpoint('stage4_after');print(json.dumps(z))

if __name__=='__main__':
    {'seal':seal_mapping,'measure':measure_once}[sys.argv[1]]()
