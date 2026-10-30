import hashlib,json,sys,time,types,subprocess
from pathlib import Path
from fractions import Fraction
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D));sys.path.insert(0,str(D/'dependencies'))
import model
from scorer365 import likelihood
from physical365 import encrypt,valid,align,certificate

def sha(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def run():
    p=model.params(7);p['lengths']=[x*4 for x in p['lengths']]
    values=[];t=time.monotonic()
    for tag in range(365000000,365000008):
        packet,answer=model.plant(p,tag)
        assert valid(answer['key']) and encrypt(answer['key'],answer['plaintext'])==packet['ciphertext']
        score=likelihood(p,answer['plaintext'])
        assert score>0
        bad=json.loads(json.dumps(answer['key']));bad['read'][0]=True
        assert not valid(bad)
        cert=certificate(packet['ciphertext'],answer['key'],answer['plaintext'],answer['key'],answer['plaintext'])
        assert cert['distance']==0 and json.loads(json.dumps(cert))==cert
        values.append({'tag':tag,'text_sha256':sha(answer['plaintext']),'score':str(score),'packet_sha256':sha(packet)})
    seal={'fixtures':values,'elapsed':time.monotonic()-t}
    (D/'CONTROLS_INDEPENDENT_SEAL.json').write_text(json.dumps(seal,sort_keys=True,indent=2)+'\n')
    # Historical oracle is accessed only after independent values are sealed.
    shim=types.ModuleType('common');shim.load=lambda path,name:model;sys.modules['common']=shim
    from source_probability import probability
    for row in values:
        packet,answer=model.plant(p,row['tag'])
        assert sha(answer['plaintext'])==row['text_sha256'] and sha(packet)==row['packet_sha256']
        assert Fraction(row['score'])==probability(p,answer['plaintext'])
        # JSON-value comparison handles tuple/list representation of forks.
        assert json.loads(json.dumps(p))==json.loads(json.dumps(packet['params']))
    print(json.dumps({'fixtures':len(values),'exact_agreements':len(values),'seconds':time.monotonic()-t}))
if __name__=='__main__':run()
