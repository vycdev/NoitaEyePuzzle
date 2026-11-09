"""Fixed-source physical controls for the optional variable-memory constructor."""
from jc1215_engine import *
from jc1215_verify import encrypt
def main():
    clock('memory_constructor_controls');base=read(G/'answers/CONTRAST_M1_BEATTY17_0.json');cfg=base['config'];pt=base['plaintext'];sigma=base['sigma'];rows=[]
    for i,tau in enumerate([[0]*27,[1]*27,base['key']['tau']]):
        k=base['key']|dict(tau=tau);ip=G/f'inputs/memory_constructor_control{i}.json';op=G/f'outputs/memory_constructor_control{i}.json';tag=f'memory_constructor_control{i}'
        write(ip,dict(config=cfg,key=k,sigma=sigma,plaintext=pt,maps=[],mask=False,no_doubles=False,seed=1215049990+i,cap=10))
        m=run([PY,'-B','scripts/jc1215_memory_cp.py',str(ip),str(op)],30,tag);assert m['reason']=='EXIT',(G/f'logs/{tag}.log').read_text()
        o=read(op);assert o['status'] in ['OPTIMAL','FEASIBLE'] and o['plaintext']==pt and o['ciphertext']==encrypt(cfg,k,sigma,pt)
        rows.append(dict(tag=tag,status='PASS',cells=1027,states=sorted(set(tau)),seconds=o['seconds'],output=pin(op),resource=pin(R/f'RESOURCE_{tag}.json')))
    dump('MEMORY_CONTROLS1215',dict(utc=utc(),status='PASS',rows=rows,cells=3081,body_resets=27,crossings49=27,independent_scalar_reencryption=True,unknown_key_gate_credit=False));checkpoint('variable-memory constructor fixed-source physical controls')
if __name__=='__main__':main()
