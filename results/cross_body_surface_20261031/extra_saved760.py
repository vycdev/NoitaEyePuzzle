print('760_SCRIPT_ENTERED',flush=True)
import faulthandler;faulthandler.enable();faulthandler.dump_traceback_later(80,repeat=True)
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common760 import *

def main():
 t=time.monotonic();clock('stage1_saved_prose_supplement_before')
 path=ROOT/'results/repeat_map_delay_tension_20261030/generated/main/packets.jsonl';old=list(stream(G/'stage1_rows.jsonl'));new=[]
 with(G/'stage1_extra_rows.jsonl').open('w')as f:
  for p in stream(path):
   if p.get('control')or p.get('machine',p['id'])not in('K0','R_6_3','IRREG_R6_3','FRAME_PRODUCT_c32'):continue
   m=p.get('machine',p['id']);z=tie_split(p);r=dict(z,trial=p['trial'],id=p['id'],language=p['language'],machine=m,cell=f'661prose/{m}/PROSE/wnatural',matched=False);new.append(r);f.write(json.dumps(r,separators=(',',':'))+'\n')
   if len(new)%4096==0:print(json.dumps(dict(extra_rows=len(new),seconds=time.monotonic()-t)),flush=True)
 assert old==list(stream(G/'stage1_rows.jsonl'))
 # The same frozen counter, categories, bins and45 cutoff; report-only saved input expansion.
 table=load(P/'STAGE1_TABLES.json');table['cells']=summarize_ties(old+new);above=[m for m in sorted({r['machine']for r in old+new})if any(z['machine']==m and z['S2_raw_unequal']['central95'][1]>=45 for z in table['cells'].values())]
 table.update(label='UNEQUAL_CAPPED'if not above else'ABOVE_CAP: '+', '.join(above),machines_above=above)
 table['inputs'].append(dict(stream='661prose',n=len(new),path=str(path),bytes=path.stat().st_size,status='LATE_DESCRIPTIVE_SAVED_CENSUS'))
 save('STAGE1_TABLES.json',table)
 save('STAGE1_SUPPLEMENT.json',dict(status='LATE_DESCRIPTIVE',new_saved_rows=len(new),existing_rows_unchanged=len(old),label=table['label'],reason='Added the pre-existing public-prose census named by758 after input audit; omitted from initial Stage1 manifest. Same precontrolled counter and report-only label. No new sources or draws; no gate effect.',source_bytes=path.stat().st_size))
 checkpoint('stage1_supplement',t,status='DONE',rows=len(old)+len(new),label=table['label'])
if __name__=='__main__':main()
