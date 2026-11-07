"""Fresh source construction, held keys not redrawn, answers kept separate."""
from tc1177_common import *
from tc1177_source30 import construct
from tc1177_models import key_draw
from tc1177_named30 import naming_draw,physical

def main(spec):
 seed=spec['seed'];name='TOFFOLI19';key=key_draw(name,seed);sigma=naming_draw(seed);base=G/f'answers/base_{seed}.json';z=construct(name,spec['book'],key,seed,spec.get('seconds',90),str(base))
 if z['verdict']!='WITNESS':return dict(status='SOURCE_CAP',source=z)
 x=read(base);x['sigma']=sigma;x['ciphertext']=physical(name,key,sigma,x['plaintext']);ap=G/f'answers/plant_{seed}.json';ip=G/f'inputs/plant_{seed}.json';write(ap,x);write(ip,dict(ct=x['ciphertext']));return dict(status='PASS',seed=seed,book=spec['book'],answer=pin(ap),input=pin(ip),source=z)
if __name__=='__main__':write(sys.argv[2],main(read(sys.argv[1])))
