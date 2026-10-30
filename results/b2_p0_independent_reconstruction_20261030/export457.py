"""Verify manifest pins and project only the authorized packet/catalogue fields."""
import hashlib,json,sys
from pathlib import Path
from pipeline457 import sha

HERE=Path(__file__).resolve().parent
BASE=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results')
NEW=BASE/'language_prior_rung_c_v2_n9_20261030'
OLD=BASE/'language_prior_rung_c_n9_20261030'

def load_checked(base,path,pins):
    entry=pins[path]; data=(base/path).read_bytes()
    if len(data)!=entry['bytes'] or hashlib.sha256(data).hexdigest()!=entry['sha256']: raise ValueError('input pin mismatch '+path)
    return json.loads(data)

def export(tags):
    manifests={base:{r['path']:r for r in json.loads((base/'GENERATED_MANIFEST.json').read_text())['files']} for base in (OLD,NEW)}
    inputs=json.loads((NEW/'P0_INPUT_SEAL.json').read_text())['files']
    out=[]
    for tag in tags:
        base=OLD if tag<448000000 else NEW
        pp=f'generated/solver/packet{tag}.input.json'; cp=f'generated/solver/case{tag}.output.json'
        pkt=load_checked(base,pp,manifests[base]); cat=load_checked(base,cp,manifests[base])
        if base==NEW and manifests[base][pp]['sha256']!=inputs[pp]:raise ValueError('input seal differs')
        rows=[{'candidate':r['plaintext'],'class_mass':r['class_mass'],'a_weight':r['weight']} for r in cat['classes']]
        out.append({'packet':pkt,'rows':rows})
    return {'cases':out}

def model():
    path=NEW/'generated/language_model.json'; raw=path.read_bytes()
    pin=json.loads((NEW/'KERNEL_PINS.json').read_text())['files']['generated/language_model.json']
    if hashlib.sha256(raw).hexdigest()!=pin:raise ValueError('model pin mismatch')
    return json.loads(raw)

if __name__=='__main__':
    tags=[int(x) for x in sys.argv[1:]]; out=export(tags); (HERE/'generated/export.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    (HERE/'generated/model.json').write_text(json.dumps(model(),separators=(',',':'))+'\n')
    print(json.dumps({'export_sha256':sha(out),'counts':{str(c['packet']['tag']):len(c['rows']) for c in out['cases']}}))
