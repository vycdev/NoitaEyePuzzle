"""Fresh public-window puzzle plants and strictly matched parent nulls."""
from pw1176_common import *
from m101_1175_pipeline import crib_for,grade
import m101_1175_source as src
from m101_1175_inputs import parent_null
src.G=G
def plant(name,seed,book,tag,wide=False,seconds=110):
 k=key_draw(name,seed);sig=naming_draw(seed);base=G/f'answers/source_{tag}.json'
 if wide:
  import pw1176_wide as w
  config=read(R/'W_MODEL1176.json');key=w.draw_key(seed,config);skey=w.configure_source(src,config,key)
 else:key=k;skey=phase_key(name,k)
 rr=src.construct(name,book,skey,seed,seconds,str(base));assert rr['verdict']=='WITNESS',rr
 x=read(base);replay=G/f'answers/source_replay_{tag}.json';rr2=src.construct(name,book,skey,seed,seconds,str(replay));assert rr2['verdict']=='WITNESS';y=read(replay);assert x['plaintext']==y['plaintext'] and x['windows']==y['windows']
 ct=w.physical_w(config,key,sig,x['plaintext']) if wide else physical(name,k,sig,x['plaintext'])
 x.update(name=name,key=key,sigma=sig,ciphertext=ct,seed=seed,book=book,wide=wide)
 if wide:x['config']=config
 ap=G/f'answers/{tag}.json';ip=G/f'inputs/packet_{tag}.json';write(ap,x);write(ip,dict(name=name,ct=ct))
 return dict(status='PASS',seed=seed,book=book,answer=pin(ap),input=pin(ip),source=rr,seed_replayed=True)
def null(parent,seed):
 a=parent_null(parent,seed);b=parent_null(parent,seed);assert a==b and a['status']=='PASS';return a|dict(seed_replayed=True)
def produce(name,seed,ns,book,tag,wide=False):
 ip=G/f'inputs/build_{tag}.json';op=G/f'outputs/build_{tag}.json';write(ip,dict(name=name,seed=seed,book=book,tag=tag,wide=wide));m=child('scripts/pw1176_packets.py',['plant',ip,op],300,'source_'+tag);assert m['reason']=='EXIT',m
 packet=read(op);a=read(ROOT/packet['answer']['path']);np=G/f'inputs/nullbuild_{tag}.json';no=G/f'outputs/nullbuild_{tag}.json';write(np,dict(parent=a['ciphertext'],seed=ns));nm=child('scripts/pw1176_packets.py',['null',np,no],120,'null_'+tag);assert nm['reason']=='EXIT',nm
 return packet|dict(null_seed=ns,null=pin(no))
def rung_call(name,rung,packet,tag,null_packet=False,wide=False):
 a=read(ROOT/packet['answer']['path']);ct=read(ROOT/packet['null']['path'])['ciphertext'] if null_packet else a['ciphertext'];spec=dict(name=name,ct=ct,crib=crib_for(rung,a))
 if wide:spec['config']=read(R/'W_MODEL1176.json')
 return call(spec,900 if rung=='R' else 600,tag,wide)
def grade_row(row,packet,wide=False):
 if row['status']!='SAT':return dict(success=False,correct=None,status=row['status'])
 a=read(ROOT/packet['answer']['path']);o=read(ROOT/row['output']['path'])
 if not wide:return grade(o,a)
 import pw1176_wide as w
 cfg=a.get('config',read(R/'W_INITIAL_MODEL1176.json') if (R/'W_INITIAL_MODEL1176.json').exists() else read(R/'W_MODEL1176.json'));assert w.physical_w(cfg,o['key'],o['sigma'],o['plaintext'])==a['ciphertext'];assert w.physical_w(cfg,a['key'],a['sigma'],a['plaintext'])==a['ciphertext']
 correct=sum(x==y for x,y in zip(sum(o['plaintext'],[]),sum(a['plaintext'],[])))
 return dict(success=correct>=1007,correct=correct,exact_plaintext=correct==1027,residual_differences=1027-correct,residual_equivalence_certified=True,exact_reencryption=True,proof='Two legal complete puzzle keys emit exactly the same complete ciphertext.')
if __name__=='__main__':
 action=sys.argv[1];x=read(sys.argv[2]);write(sys.argv[3],plant(**x) if action=='plant' else null(**x))
