"""Literal G12 fallback, with two fresh synthetic hidden-entry checks."""
from ct1195_common import *
from ct1195_controls import grade,physical
from ct1195_menu import key,decoy,cut
from ct1195_prefilter import public_reset_prefilter

def menu_build():
 old=read(ROOT/'generated/nf1192/outputs/menu_build.json');done=read(ROOT/'generated/nf1192/inputs/frozen_menu.json')['real'];seen={key(e['crib']) for e in done};entries=[]
 for e in old['entries']:
  k=key(e['crib'])
  if k in seen:continue
  seen.add(k);entries.append(e|dict(source='1192_remaining'))
 assert len(entries)==810,len(entries)
 base=len(entries);bank=ROOT/'results/marathon104_1193_20261108/BANK1193.jsonl';reject=collections.Counter()
 for e in map(json.loads,bank.read_text().splitlines()):
  if e.get('alphabet')!='A27':reject['alphabet']+=1;continue
  cr=cut(e['letters'],'G12')
  if cr is None or not(cr[0][:12]==cr[1][:12]==cr[2][:12]):reject['projection']+=1;continue
  k=key(cr)
  if k in seen:reject['duplicate']+=1;continue
  seen.add(k);entries.append(dict(id='1193_'+e['id'],bank='1193',source='BANK1193',crib=cr))
 dd=[]
 for i in range(len(entries)):
  cr=decoy(1195570000+i,'G12',seen);seen.add(key(cr));dd.append(dict(id=f'D{i}',crib=cr,seed=1195570000+i))
 p=G/'inputs/menu1195.json';write(p,dict(real=entries,decoy=dd));return dict(frozen=pin(p),remaining1192=base,bank1193_added=len(entries)-base,rejected=dict(reject),entries_each=len(entries),source_pins=[pin('generated/nf1192/outputs/menu_build.json'),pin('generated/nf1192/inputs/frozen_menu.json'),pin(bank)],order='Declaration order of remaining1192, then BANK1193 declaration order; real i then size-matched unigram decoy i. Global projection dedup against prior34 and all earlier entries.')

def power():
 clock('stage5_power_start');write(R/'MENU_POWER_FREEZE1195.json',dict(before_generation=True,plants=2,languages=['English','Finnish'],entries_per_plant=64,cap=60,true_rule='True entry full SAT >=1007/1027 with paired physical reencryptions; all63decoys per plant proved UNSAT. Seal all128outputs before labels. Both true entries must pass.',gate=pin('results/namefirst_1192_20261108/OWNER_GATE1192.json')))
 op=G/'outputs/power_build.json';assert child('scripts/ct1195_packets.py',['power',op],400,'power_build')['reason']=='EXIT';pp=read(op);write(R/'MENU_POWER_INPUT_SEAL1195.json',pp);rows=[]
 for p in pp['rows']:
  for z,sp in enumerate(p['specs']):
   r=call(read(ROOT/sp['path']),60,f'power_{p["case"]}_{z}');rows.append(dict(case=p['case'],entry=z,result=r));write(G/'outputs/POWER_PROGRESS1195.json',dict(rows=rows,sealed_ungraded=True))
 write(R/'MENU_POWER_OUTPUT_SEAL1195.json',dict(rows=rows,sealed_before_labels=True,utc=dt.datetime.now(dt.timezone.utc).isoformat()));labels=read(ROOT/pp['labels']['path'])['labels'];summary=[]
 for lab in labels:
  rr=[v for v in rows if v['case']==lab['case']];true=rr[lab['true_index']];a=read(ROOT/lab['answer']['path']);g=grade(true['result'],a);dd=[v['result'] for v in rr if v!=true];counts=dict(collections.Counter(v['status'] for v in dd));summary.append(dict(case=lab['case'],language=pp['rows'][lab['case']]['language'],true_index=lab['true_index'],grade=g,result=true['result'],decoys=counts,planted=lab['answer']))
 ok=all(v['grade']['success'] and v['decoys']=={'UNSAT':63} for v in summary);out=dict(status='POWERED' if ok else 'UNPOWERED',rows=summary,all128_sealed_before_labels=True,slowest_true=max(v['result'].get('seconds',60) for v in summary),max_decoy_seconds=max(v['result']['monitor']['seconds'] for v in rows if not any(v['case']==s['case'] and v['entry']==s['true_index'] for s in summary)))
 write(R/'MENU_POWER1195.json',out);clock('stage5_power_complete',status=out['status']);return out

def score_sat(r,tag,ct):
 if r['status']!='SAT':return None
 o=read(ROOT/r['output']['path']);physical(host('LP'),ct,o['sigma'],o['h'],o['plaintext']);op=G/f'outputs/score_{tag}.json';assert child('scripts/ct1195_readability.py',[ROOT/r['output']['path'],op],60,'score_'+tag)['reason']=='EXIT';sc=read(op)
 if sc['accepted_v3']:write(R/f'ALERT1195_{tag}.json',dict(plaintext=[''.join(ABC[a] for a in row) for row in o['plaintext']],sigma=o['sigma'],h=o['h'],A27v3=sc,physical_replay=True))
 return sc

def main():
 clock('stage5_start');md=menu_build();write(R/'MENU1195.json',md);pw=power()
 if pw['status']!='POWERED':
  write(R/'MENU_EYE1195.json',dict(status='MENU_UNPOWERED',Eye_menu_run=False,readable=False));checkpoint('stage5 literal menu power failed no Eye guesses');return
 cap=min(120,max(20,math.ceil(2*pw['slowest_true']+2),math.ceil(4*pw['max_decoy_seconds']+2)))
 fp=G/'inputs/menu1195.json';estimated=2*md['entries_each']*(pw['max_decoy_seconds']+.2);write(R/'MENU_FREEZE1195.json',dict(before_Eye_menu=True,menu=pin(fp),cap=cap,entries_each=md['entries_each'],order=md['order'],power=pin(R/'MENU_POWER1195.json'),readability=pin('results/namefirst_1192_20261108/READABILITY1192.json'),margin=2,rule='MENU_EXCESS only if full physically replayed real SAT >= decoy SAT+2; caps unknown. No continuation or replacement. Frozen A27v3 reports every full key.',measured_forecast_seconds=estimated,budget_seconds=max(0,(START+dt.timedelta(minutes=190)-dt.datetime.now(dt.timezone.utc)).total_seconds()-90),packet_sha_metadata=SHA))
 checkpoint('stage5 frozen remaining810 and BANK1193 G12 menu with equal interleaved decoys before Eye guesses')
 # FREEZE1195 and stage4 census must already have authorized this one import.
 ct=read(G/'inputs/eye1195.json')['ct'];ee=read(fp);rows=[];tick=time.monotonic();budget=read(R/'MENU_FREEZE1195.json')['budget_seconds']
 for i in range(md['entries_each']):
  if time.monotonic()-tick+2*(cap+.4)>budget:break
  for kind in ('real','decoy'):
   e=ee[kind][i];pre=public_reset_prefilter(e['crib'],ct)
   if not pre['pass_prefilter']:r=dict(status='UNSAT',public_phase_certificate=pre,output=None)
   else:r=call(dict(model=host('LP'),ct=ct,crib=e['crib'],engine='A',lookahead=2),cap,f'menu_{kind}_{i}')
   sc=score_sat(r,f'menu_{kind}_{i}',ct);rows.append(dict(kind=kind,index=i,id=e['id'],result=r,A27v3=sc))
  if i%25==0:write(G/'outputs/MENU_PROGRESS1195.json',dict(rows=rows))
 counts={k:dict(collections.Counter(v['result']['status'] for v in rows if v['kind']==k)) for k in ('real','decoy')};out=dict(status='MENU_EXCESS' if counts['real'].get('SAT',0)>=counts['decoy'].get('SAT',0)+2 else 'NO_MENU_EXCESS',counts=counts,rows=rows,entries_each=md['entries_each'],evaluated_each=len(rows)//2,unrun_each=md['entries_each']-len(rows)//2,elapsed_seconds=time.monotonic()-tick,readable=any(v['A27v3'] and v['A27v3']['accepted_v3'] for v in rows));bulk=G/'outputs/MENU_EYE_ROWS1195.json';write(bulk,out);out.pop('rows');out['bulk']=pin(bulk);write(R/'MENU_EYE1195.json',out)
 clock('stage5_menu_complete',counts=counts);checkpoint('stage5 interleaved frozen literal G12 menu Eye and decoy counts')
if __name__=='__main__':main()
