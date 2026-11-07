"""Owner-directed StageF continuation, same frozen entries/order/600s caps."""
from tc1177_common import *
from tc1177_menu import parent,summary,review
from tc1177_prefilter import numeric
from tc1177_run import call
from tc1177_reference import encrypt,public_charts

def main():
 clock('stageF_menu_before');rows=[json.loads(s)for s in(G/'MENU_ROWS1177.jsonl').read_text().splitlines()];todo=[r for r in rows if r['status']=='UNRUN'];write(R/'STAGEF_MENU_ADMISSION1177.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),entries=len(todo),authorization='Explicit StageF: Stage1UNRUNsurvivors at same freeze; Stage1aggregate1500seconds is preserved separately, each continuation call retains590/600caps and the original frozen order.',freeze=pin(R/'FREEZE1177M.json')))
 f=read(R/'FREEZE1177M.json');ct=read(G/'inputs/eye_once.json')['ciphertext'];targets=dict(menu=ct,decoy=ct,parent0=read(G/'outputs/parent_1177300000.json')['ciphertext'],parent1=read(G/'outputs/parent_1177300001.json')['ciphertext']);banks={k:read(ROOT/f[field]['path'])for k,field in [('menu','menu'),('decoy','decoy'),('parent0','null512'),('parent1','null512')]};elapsed=0;reviews=[]
 for row in todo:
  if(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<1200:break
  k,i=row['kind'],row['index'];tag=f'continue_{k}_{i:04d}';e=banks[k][i];tick=time.monotonic();z=call(dict(name='TOFFOLI19',ct=targets[k],crib=numeric(e['prefixes']),seconds=590,horizons=True),tag,600);elapsed+=time.monotonic()-tick;row.update(status=z['status'],output=pin(G/f'outputs/{tag}.json'),stageF=True)
  if z['status']=='SAT':assert encrypt(z['plaintext'],z['key'],z['sigma'],public_charts())==targets[k];reviews.append(review(z,tag));write(R/'STAGEF_SAT_REVIEWS1177.json',dict(rows=reviews));print('SAT_REVIEW',canon(reviews[-1]),flush=True)
  write(G/'MENU_ROWS_FINAL1177.json',rows);write(R/'MENU_FINAL1177.json',dict(counts={kk:dict(collections.Counter(r['status']for r in rows if r['kind']==kk))for kk in targets},stageF_seconds=elapsed,rows=pin(G/'MENU_ROWS_FINAL1177.json')))
 if not(G/'MENU_ROWS_FINAL1177.json').exists():write(G/'MENU_ROWS_FINAL1177.json',rows);write(R/'MENU_FINAL1177.json',dict(counts=read(R/'MENU1177.json')['counts'],stageF_seconds=elapsed,rows=pin(G/'MENU_ROWS_FINAL1177.json')))
 unrun=[dict(kind=r['kind'],index=r['index'],entry_sha256=r['entry_sha256'])for r in rows if r['status']=='UNRUN'];write(R/'REQUEST_DRAFT_1177_MENU_READY.json',dict(status='READY'if unrun else'EMPTY_COMPLETE',unsubmitted=True,remaining=unrun,freeze=pin(R/'FREEZE1177M.json'),full_caps_unchanged=True));clock('stageF_menu_complete',remaining=len(unrun))
if __name__=='__main__':main()
