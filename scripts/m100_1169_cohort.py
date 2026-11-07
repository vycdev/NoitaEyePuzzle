"""Fresh held-key synthetic sources, exactly replayable public-window recipes."""
from m100_1169_named import *
from m100_1169_source import construct

def plant(name,book,seed,seconds,answer,input_path):
    key=key_draw(name,seed);sigma=naming_draw(seed);base=G/f'cohort/base_{name}_{seed}.json'
    result=construct(name,book,key,seed,seconds,str(base))
    if result['verdict']!='WITNESS':return result
    x=read(base);x['sigma']=sigma;x['ciphertext']=physical(name,key,sigma,x['plaintext']);x['source_result']=result
    write(answer,x);write(input_path,dict(name=name,ct=x['ciphertext']))
    return dict(status='PASS',seed=seed,book=book,answer=pin(answer),input=pin(input_path),source=result,source_geometry_invariant_under_naming=True)
if __name__=='__main__':
    spec=read(sys.argv[1]);write(sys.argv[2],plant(**spec))
