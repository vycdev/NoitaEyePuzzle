"""Fresh sealed bilingual R pilots, one numerical worker, fixed1800s caps."""
from m106_1204_models import *
from m106_1204_sources import source_packet
from m106_1204_engine import call
from m106_1204_selector import select

def makepair(cfg,tag,seed,rung='R',book_role='pilot'):
 inputs=[];answers=[]
 for li,l in enumerate(('EN','FI')):
  book=next(x['book']for x in read(R/'SOURCES1204.json')['books']if x['language']==l and x['role']==book_role);pt,prov=source_packet(l,seed+li,book=book);k,s=draw(seed+li+9000000,cfg);ct=encode(cfg,k,s,pt);assert replay(cfg,k,s,pt)==ct
  a=G/f'answers/{tag}_{l}.json';p=G/f'inputs/{tag}_{l}_export.json';spec=dict(config=cfg,ct=ct)
  if rung!='R':spec['crib']=[rr[:int(rung[1:])]for rr in pt]
  write(a,dict(key=k,sigma=s,plaintext=pt,ciphertext=ct,provenance=prov,language=l,book=book));write(p,spec);inputs.append(p);answers.append(a)
 dump('INPUT_SEAL_'+tag,dict(utc=utc(),inputs=[pin(p)for p in inputs],answers=[pin(p)for p in answers],source='Fresh source/key seeds, procedural separation only, not independent evaluator or OSblindness.',outputs_to_be_sealed_before_answers=True))
 return inputs,answers

def runpair(cfg,tag,seed,rung='R',stage_deadline=None):
 ip,ap=makepair(cfg,tag,seed,rung)if not(R/('INPUT_SEAL_'+tag+'.json')).exists()else([G/f'inputs/{tag}_{l}_export.json'for l in ('EN','FI')],[G/f'answers/{tag}_{l}.json'for l in ('EN','FI')]);outs=[]
 for li,l in enumerate(('EN','FI')):
  if stage_deadline is not None and time.monotonic()+1830>stage_deadline and not(R/f'SEAL_{tag}_{l}.json').exists():return dict(name=cfg['name'],rung=rung,status='STAGE_TIME_LIMIT',completed_outputs=len(outs),not_run=[x for x in ('EN','FI')[li:]],reason='Remaining40minstagebudget cannot fit another full1800scall; no cap shortened and no answer revealed.',tag=tag)
  outs.append(call(read(ip[li]),1800,f'{tag}_{l}'))
 dump('ALL_OUTPUT_SEAL_'+tag,dict(utc=utc(),sealed=[pin(R/f'SEAL_{tag}_{l}.json')for l in ('EN','FI')],answers_not_yet_opened=True))
 grades=[]
 for li,l in enumerate(('EN','FI')):
  o,selection=select(outs[li],cfg,read(ip[li])['ct']);write(G/f'outputs/{tag}_{l}_selected.json',o);grades.append(grade(o,cfg,read(ap[li]))|dict(language=l,selector=selection))
 return dict(name=cfg['name'],rung=rung,tag=tag,status='POWERED1204'if all(g['gate_success']for g in grades)else'NOT_POWERED',grades=grades,cap_seconds=1800,all_outputs_sealed_before_answers=True)

def main():
 clock('stage4_start');began=time.monotonic();names=read(R/'CONTROLS1204.json')['passing'];ds={d['name']:d for d in designs()+designs(2)};rows=[]
 dump('PILOT_FREEZE1204',dict(utc=utc(),order=names,rung='R',cap_seconds=1800,EN_FI_fresh=True,success='Both>=98%allresidualslegal-equivalentandfullreencryption',stage_limit_seconds=2400,one_worker=True,allocation='Never shorten a call. If an earlier call leaves less than1830sof the40minstagecap, seal its output without revealing either answer and defer the unfinished pair to absorbing tail; no stagepower or gatecredit until pair complete. Serial2x1800cannotbothcapinside40min, so a time-limitedstage is explicitlypossible.',no_Eye_bytes=True))
 for ni,n in enumerate(names):
  row=runpair(ds[n],f'pilot_{n}_R',1204300000+100*ni,'R',began+2400);rows.append(row);dump('PILOT1204',dict(utc=utc(),rows=rows,powered=[r['name']for r in rows if r['status']=='POWERED1204']))
  if row['status']=='POWERED1204':break
  if row.get('grades')and all(g['status']=='CAPPED'for g in row['grades']):
   if time.monotonic()+3630<=began+2400:rows.append(runpair(ds[n],f'pilot_{n}_C12',1204310000+100*ni,'C12',began+2400))
   else:dump('C12_DEFERRED1204',dict(name=n,reason='Two1800sC12calls cannotfit remaining40minstagebudget withoneworker; queued once perlanguage in absorbingtail.'))
 clock('stage4_complete');checkpoint('stage4 fresh sealed R pilot outcomes')
if __name__=='__main__':main()
