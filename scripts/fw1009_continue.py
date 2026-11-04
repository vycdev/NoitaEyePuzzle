"""Complete only the frozen step1004 A27 puzzle calls; exact seals and cap ladder."""
from fw1009_common import *
from fw1009_search import call,hits
from fw1009_physical import encrypt
from fw1009_nulls import certificate

def cribs(e,A):return [[ALPH[A].index(c)for c in s]for s in e['prefixes']]
def ladder(name,a,ct,e,remaining=1800):
 rr=[call(name+'_r1',a['model'],ct,cribs(e,a['A']),A=a['A'],cap=60)]
 if not rr[-1]['exhaustive']and rr[-1]['status']=='UNKNOWN'and not rr[-1]['hits']:
  if remaining-rr[-1]['wall_seconds']>=602 and elapsed()+600+1500<12000:rr.append(call(name+'_r2',a['model'],ct,cribs(e,a['A']),A=a['A'],cap=600))
 hh={digest([h['w'],h['q']]):h for s in rr for h in hits(s['name'])}
 return dict(name=name,rungs=[s['name']for s in rr],exhaustive=rr[-1]['exhaustive'],hits=len(hh),witnesses=list(hh.values()),seconds=sum(s['seconds']for s in rr),wall_seconds=sum(s['wall_seconds']for s in rr),nodes=sum(s['nodes']for s in rr),rung1_cap=not rr[0]['exhaustive'],cap=not rr[-1]['exhaustive'])
def hit_stop(a,s,ct):
 h=s['witnesses'][0];text=[''.join(ALPH[a['A']][c]for c in b)for b in h['text']];assert encrypt(a['model'],h['w'],h['q'],h['text'],a['A'])==ct
 write(R/'EYE_HIT1009.json',dict(label='EYE_CANDIDATE'if s['phase']=='EYE'and s['kind']=='real'else'EYE_LOOSE',arm=a['arm'],call=s,decoded_text=text,independent_reencryption=True,solved=False));print('STOP_LEGAL_KEY',canon(text),flush=True)
def summarize(a,rows):
 cl={}
 for phase in ['EYE_NULL','EYE']:
  for k in ['real','D1','D2']:
   v=[s for s in rows if s['phase']==phase and s['kind']==k];cl[phase+'_'+k]=dict(calls=len(v),physical_calls=sum(len(s['rungs'])for s in v),keys=sum(s['hits']for s in v),rung1_caps=sum(s['rung1_cap']for s in v),caps=sum(s['cap']for s in v),seconds=sum(s['wall_seconds']for s in v))
 n=8400+2*a['real']+a['D2'];complete=len(rows)==n
 return dict(arm=a['arm'],classes=cl,complete=complete,label='EYE_CANDIDATE_OR_LOOSE'if any(s['hits']for s in rows)else'EYE_EMPTY'if complete and not any(s['cap']for s in rows)else'EYE_PARTIAL',nulls_first=True)
def main():
 clock('stage1_before');assert read(R/'REPLAY1009.json')['generator_replay']['positive_plants']==24
 assert len(read(R/'REPLAY1009.json')['gate_truth_replays'])==2
 assert all(a['passed']for a in read(OLD/'GATE1004.json')['arms'])
 assert not(R/'EYE_HIT1009.json').exists()
 draft=read(OLD/'REQUEST_DRAFT_1004.json');f=read(OLD/'FREEZE1004.json')
 write(R/'EYE_ACCESS1009.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),scope='Only frozen1004A27 pending calls; all-nine tree/copy facts known; no tuning',packet_pin=read(R/'PINS1009.json')['packet_metadata_only']))
 packet=read(OG/'EYE_INPUT.json');assert sha(OG/'EYE_INPUT.json')==read(R/'PINS1009.json')['packet_metadata_only']['sha256'];ct=packet['ciphertext'];validate_framing(ct);write(G/'EYE_INPUT.json',packet)
 result=[]
 for pending in draft['frozen_run_remainders']:
  arm=pending['arm'];a=next(a for a in f['arms']if a['arm']==arm);clock('stage1_arm_before',arm=arm)
  archive=OG/f'EYE_{arm}_logical.json';assert sha(archive)==pending['logical_seal_sha256'];rows=read(archive);write(G/f'INHERITED_{arm}.json',rows)
  assert sha(OG/f'menu_{arm}.json')==pending['menu_sha256'];shutil.copyfile(OG/f'menu_{arm}.json',G/f'menu_{arm}.json')
  for i in range(4):
   ip=OG/'inputs'/f'EYE_NULL_{arm}_{i}.json';mp=OG/f'EYE_NULL_menu_{arm}_{i}.json';x=read(ip);c=x['certificate'];assert c==read(OLD/f'EYE_NULL_CERTS_{arm}_1004.json')[i];assert c['seed']==1004900000+4*next(j for j,b in enumerate(f['arms'])if b['arm']==arm)+i
   cert=certificate(ct,x['ct'],c['permutation']);assert cert['label']=='NULL_CERTIFIED'and cert['null_sha256']==c['null_sha256'];shutil.copyfile(ip,G/'inputs'/ip.name);shutil.copyfile(mp,G/mp.name)
  for block in pending['pending']:
   phase,i,kind=block['phase'],block['plant'],block['kind'];clock('stage1_block_before',arm=arm,**block)
   if phase=='EYE':assert sum(s['phase']=='EYE_NULL'for s in rows)==8400 and not any(s['hits']or s['cap']for s in rows)
   m=read(G/(f'EYE_NULL_menu_{arm}_{i}.json'if phase=='EYE_NULL'else f'menu_{arm}.json'));parent=read(G/'inputs'/f'EYE_NULL_{arm}_{i}.json')['ct']if phase=='EYE_NULL'else ct
   eye_spent=sum(s['wall_seconds']for s in rows if s['phase']=='EYE')
   for k in range(block['start_index'],block['end_index_exclusive']):
    if elapsed()+60+1500>=12000 or(phase=='EYE'and eye_spent+62>=1800):break
    e=m[kind][k];name=f'{phase}_{arm}_p{i}_{kind}_{k:05d}';s=ladder(name,a,parent,e,1800-eye_spent if phase=='EYE'else 1800);s.update(phase=phase,arm=arm,plant=i,kind=kind,index=k,entry=e['id']);append(G/'logical_calls1009.jsonl',s);rows.append(s)
    if phase=='EYE':eye_spent+=s['wall_seconds']
    if s['hits']:hit_stop(a,s,parent)
    if s['hits']or s['cap']:break
    if(k+1)%400==0:print(phase,arm,i,kind,k+1,flush=True)
   write(G/f'COMPLETE_{arm}.json',rows)
   if any(s['hits']or s['cap']for s in rows)or len([s for s in rows if s['phase']==phase and s['plant']==i and s['kind']==kind])!=block['end_index_exclusive']:break
   clock('stage1_block_checkpoint',arm=arm,phase=phase,plant=i,kind=kind)
  result.append(summarize(a,rows));write(R/'EYE_COMPLETION1009.json',dict(arms=result,inherited_calls=2336,new_calls=sum(sum(c['calls']for c in a['classes'].values())for a in result)-2336,frozen_settings_unchanged=True));clock('stage1_arm_checkpoint',result=result[-1])
  if(R/'EYE_HIT1009.json').exists():break
 clock('stage1_checkpoint',arms=[dict(arm=a['arm'],label=a['label'])for a in result])
if __name__=='__main__':main()
