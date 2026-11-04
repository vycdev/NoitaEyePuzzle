"""Complete the unchanged step1011 A30 puzzle menu in its frozen order."""
from tt1015_common import *
from tt1015_search import call
from tq1011_campaign import menus,crib
from tq1011_packet import parse_input
OLD=ROOT/'results/tolerant_gate98_1011_20261104'
def main():
 clock('stage1_before');f=read(OLD/'EYE_RUN1011.json');draft=read(OLD/'REQUEST_DRAFT_1011.json');bp=ROOT/draft['bulk_path'];assert sha(bp)==draft['bulk_sha256']
 d=next(a for a in read(bp) if a['A']==30);todo=d['remaining_exact_ranks'];assert len(todo)==1153
 p=OLD/'generated/EYE_INPUT1011.json';assert sha(p)==read(OLD/'EYE_INPUT_SEAL1011.json')['sha256'];ct=read(p)['ciphertext']
 certs=read(OLD/'EYE_NULL_CERTIFICATES1011_30.json');seal=read(OLD/'EYE_A30_NULLS_OUTPUT_SEAL1011.json')
 assert len(certs)==4 and len(seal['outputs'])==400
 for x in seal['outputs']:
  op=OLD/'generated/outputs'/(x['name']+'.jsonl');assert sha(op)==x['sha256'];s=json.loads(op.read_text().splitlines()[-1]);assert s['exhaustive'] and s['status']=='EMPTY' and s['hits']==0
 real,decoy=menus(30);write(R/'REMAINDER_FREEZE1015.json',dict(source_sha256=sha(OLD/'EYE_RUN1011.json'),input_sha256=sha(p),draft_sha256=sha(bp),ranks=todo,order='real1048..2000 then decoy2001..2200',cap=60,e=1,orth=True,reused_nulls=400,consumer_sha256=sha(G/'engine')))
 start=time.monotonic();rows=[];halt=None
 for item in todo:
  if time.monotonic()-start+60>1800:halt='30_MACHINE_MINUTE_STAGE1_LIMIT';break
  known=crib((real if item['kind']=='real' else decoy)[item['index']],30)
  s,h=call(f'REMAINDER_A30_r{item["rank"]:04d}',30,ct,known,e=1,orth=True,cap=60)
  row=dict(rank=item['rank'],kind=item['kind'],index=item['index'],**s);rows.append(row)
  append(G/'remainder_rows.jsonl',row)
  if h:
   write(G/'REMAINDER_CANDIDATES1015.json',dict(item=item,hits=h));halt='CANDIDATE_NEEDS_FULL_BODY_REVIEW';break
  if len(rows)%100==0:clock('stage1_progress',calls=len(rows),last_rank=item['rank'],seconds=time.monotonic()-start)
 write(R/'REMAINDER_OUTPUT_SEAL1015.json',dict(sealed_before_review=True,outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in rows]))
 result=dict(calls=len(rows),real_calls=sum(s['kind']=='real' for s in rows),decoy_calls=sum(s['kind']=='decoy' for s in rows),keys=sum(s['hits'] for s in rows),caps=sum(not s['exhaustive'] for s in rows),status=halt or 'EYE_EMPTY',seconds=time.monotonic()-start,unrun=todo[len(rows):],decoy_hit_entries=sum(s['kind']=='decoy' and bool(s['hits']) for s in rows))
 result['decoy_hit_rate']=result['decoy_hit_entries']/result['decoy_calls'] if result['decoy_calls'] else None
 write(R/'REMAINDER_RESULT1015.json',result);clock('stage1_checkpoint',**{k:v for k,v in result.items() if k!='unrun'})
if __name__=='__main__':main()
