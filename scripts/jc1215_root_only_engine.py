"""Call names and caps frozen before each synthetic puzzle solve."""
from jc1215_common import *
from jc1215_supervisor import run
def serialize(spec,seconds):
    cfg=spec['config'];key=spec.get('supplied');tau=spec.get('tau')
    def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
    def rows(v):return str(len(v))+'\n'+''.join(vec(r) for r in v)
    s=f'{cfg["base_id"]} {seconds} {spec.get("mode",0)} 3\n'
    s+=''.join(vec(cfg[n]) for n in ['periods','ranks','multipliers','powers','shifts'])+''.join(vec(r) for r in cfg['body_offsets'])+rows(spec['ct'])+rows(spec.get('crib',[]))+vec(spec.get('sigma',[]))+str(int(key is not None))+'\n'
    if key:s+=' '.join(map(str,[key['period'],key['rank'],key['multiplier'],key['power'],key['shift'],*key['offsets']]))+'\n'
    s+=str(int(tau is not None))+'\n'
    if tau is not None:s+=' '.join(map(str,tau))+'\n'
    return s
def call(spec,cap,tag,instrument=False):
    binary=G/'root_only' if instrument else ROOT/'generated/bp1206/bp1206_solver3'
    ip=G/f'inputs/{tag}.json';native=G/f'tmp/{tag}.txt';op=G/f'outputs/{tag}.json';seal=R/f'SEAL_{tag}.json'
    if seal.exists():
        z=read(seal);assert pin(ip)==z['input'] and pin(op)==z['output'];return read(op)
    write(ip,spec);native.write_text(serialize(spec,cap));dump('CALL_'+tag,dict(utc=utc(),tag=tag,cap=cap,input=pin(ip),binary=pin(binary),kind='observational_root_copy' if instrument else 'exact_frozen_decoder',cap_rule='CAPPED is UNKNOWN, never rejection'))
    m=run([str(binary),str(native),str(op)],cap+5,tag)
    o=read(op) if m['reason']=='EXIT' and op.exists() else dict(status='CAPPED',external_reason=m['reason'],max_cell_depth=None)
    if not op.exists():write(op,o)
    dump('SEAL_'+tag,dict(utc=utc(),input=pin(ip),output=pin(op),resource=pin(R/f'RESOURCE_{tag}.json'),sealed=True))
    print(tag,o['status'],o.get('seconds'),flush=True);return o
