"""Replay-only certificate comparison in its saved JSON representation.

The frozen null generator and every scientific source stay unchanged. JSON
converts the generator's tuple-valued run coordinates to lists on save.
"""
from pc1166_common import *
import pc1166_nulls as nulls
from pc1166_source import DESIGNS
original=nulls.strict_null

def canonical_null(*args,**kwargs):
    packet,certificate=original(*args,**kwargs)
    return packet,json.loads(json.dumps(certificate,sort_keys=True))

if __name__=='__main__':
    entries=read(R/'PILOT_INPUT_SEAL1166.json')['entries'];plant=next(e for e in entries if e['kind']=='plant');matched=next(e for e in entries if e['kind']=='null' and e['host']==plant['host'] and e['case']==plant['case']);d=next(d for d in DESIGNS if d['id']==plant['host']);a=read(ROOT/plant['answer']['path']);ct=read(ROOT/plant['input']['path'])['ciphertext'];childct,cert=original(d,ct,matched['seed'],truth=a['plaintext']);saved=read(ROOT/matched['certificate']['path'])
    diagnosis=dict(ciphertext_matches=childct==read(ROOT/matched['input']['path'])['ciphertext'],raw_python_certificate_equal=cert==saved,JSON_certificate_equal=json.loads(json.dumps(cert,sort_keys=True))==saved,tuple_coordinate_type=type(cert['runs'][0]).__name__,saved_coordinate_type=type(saved['runs'][0]).__name__)
    write(R/'REPLAY_REPRESENTATION1166.json',diagnosis);assert diagnosis['ciphertext_matches'] and diagnosis['JSON_certificate_equal'],diagnosis
    nulls.strict_null=canonical_null
    from pc1166_finish import replay
    replay()
