from m107_1211_common import *
def serialize(spec,seconds):
 cfg=spec['config'];key=spec.get('supplied');tau=spec.get('tau',cfg.get('tau_fixed'))
 def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
 def rows(v):return str(len(v))+'\n'+''.join(vec(r)for r in v)
 s=f'{seconds} {spec.get("frontier",0)}\n'+modeltext(cfg)
 s+=''.join(vec(cfg[n])for n in ['periods','ranks','multipliers','powers','shifts'])+''.join(vec(r)for r in cfg['body_offsets'])+rows(spec['ct'])+rows(spec.get('crib',[]))+vec(spec.get('sigma',[]))+str(int(key is not None))+'\n'
 if key:s+=' '.join(map(str,[key['period'],key['rank'],key['multiplier'],key['power'],key['shift'],*key['offsets']]))+'\n'
 s+=str(int(tau is not None))+'\n'
 if tau is not None:s+=vec(tau)
 return s
def modeltext(cfg):
 def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
 def rows(v):return str(len(v))+'\n'+''.join(vec(r)for r in v)
 return ' '.join(map(str,[cfg['S'],cfg['contexts'],cfg['r'],cfg['initial'],int(cfg['copy_start_reset'])]))+'\n'+vec(cfg['steps'])+vec(cfg['reset'])+vec(cfg['context'])+vec(cfg['resets'])+rows(cfg['trans_early'])+rows(cfg['trans_late'])
