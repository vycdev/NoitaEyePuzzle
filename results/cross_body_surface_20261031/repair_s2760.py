print('760_SCRIPT_ENTERED',flush=True)
import faulthandler;faulthandler.enable();faulthandler.dump_traceback_later(80,repeat=True)
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common760 import *
from stage1_760 import SPECS,classify

def main():
 t=time.monotonic();clock('S2_logic_repair_before')
 # Raw S2 intentionally retains opening aliases; the event audit intentionally removes them.
 fixture=dict(S=[[CANON[OFF[i]+c]+100 for c in range(L[i])]for i in range(9)],pt=[[0]*n for n in L])
 i,j,c,lag,a,b=next(e for e in ZERO if e[3]<=32 and len(e[4])*len(e[5])>1)
 for q in b:fixture['S'][q][c]=fixture['S'][i][c];fixture['pt'][q][c]=1
 z=tie_split(fixture);manual=sum(fixture['S'][i][c]==fixture['S'][j][c]and fixture['pt'][i][c]!=fixture['pt'][j][c]for i,j in itertools.combinations(range(9),2)for c in range(fork(i,j)+1,fork(i,j)+33))
 assert z['S2_raw_opportunities']==1152 and z['S2_raw_unequal']==manual==len(a)*len(b)>1 and sum(z['unequal']['C'])==1
 save('S2_RAW_CONTROL.json',dict(status='PASS',raw_opportunities=1152,raw_unequal=manual,deduplicated_unequal=1,threshold=45,scope='Historical first32 raw body-pair S2, distinct from lag33-64 event bin.'))
 newkeys={'S2_raw_unequal','S2_raw_tie','S2_raw_opportunities','S2_unequal_opportunities'};receipts=[]
 for original,specs in [('stage1_rows.jsonl',SPECS),('stage1_extra_rows.jsonl',[('661prose',ROOT/'results/repeat_map_delay_tension_20261030/generated/main/packets.jsonl')])]:
  path=G/original;old=list(stream(path));new=[];ix=0;temp=path.with_suffix('.repair.jsonl')
  with temp.open('w')as f:
   for stage,source in specs:
    for p in stream(source):
     if stage=='661prose':
      if p.get('control')or p.get('machine',p['id'])not in('K0','R_6_3','IRREG_R6_3','FRAME_PRODUCT_c32'):continue
     elif classify(p,stage)is None:continue
     r=old[ix];assert r['trial']==p['trial']and r['id']==p['id']and r['cell'].startswith(stage+'/');z=tie_split(p)
     assert all(r[k]==v for k,v in z.items()if k not in newkeys),(ix,stage)
     rr=dict(r,**{k:z[k]for k in newkeys});new.append(rr);f.write(json.dumps(rr,separators=(',',':'))+'\n');ix+=1
     if ix%8192==0:print(json.dumps(dict(file=original,rows=ix)),flush=True)
  assert ix==len(old)
  backup=G/(original+'.before_S2_logic_fix');assert not backup.exists();path.rename(backup);temp.rename(path);receipts.append(dict(file=original,rows=ix,all_prior_fields_identical=True))
 rows=list(stream(G/'stage1_rows.jsonl'))+list(stream(G/'stage1_extra_rows.jsonl'));table=load(P/'STAGE1_TABLES.json');table['cells']=summarize_ties(rows);above=[m for m in sorted({r['machine']for r in rows})if any(v['machine']==m and v['S2_raw_unequal']['central95'][1]>=45 for v in table['cells'].values())]
 table.update(label='UNEQUAL_CAPPED'if not above else'ABOVE_CAP: '+', '.join(above),machines_above=above);table['comparison']['scope']='All-event unequal maxima versus Eye73; raw first32 S2 unequal maxima versus66; S2 has1152 body-pair opportunities. Late event bin is separate.';table['scope']='Built machines and saved sources only; report-only, no gate/score effect.';save('STAGE1_TABLES.json',table)
 save('S2_LOGIC_REPLAY.json',dict(status='PASS',receipts=receipts,total_rows=len(rows),new_fields=sorted(newkeys),label=table['label'],all_surface_values_unchanged=True,raw_Eye_opens=load(P/'CONTROL_LEDGER.json')['eye_open_attempts']))
 x=load(P/'CONTROL_LEDGER.json');x['items']['S2_raw_first32']=dict(role='DESCRIPTIVE',status='DONE',receipt='S2_RAW_CONTROL.json');save('CONTROL_LEDGER.json',x);seal_state();ck=load(P/'CONTROL_CHECKLIST.json');ck['items']=x['items'];save('CONTROL_CHECKLIST.json',ck)
 checkpoint('S2_logic_repair',t,status='DONE',rows=len(rows),label=table['label'])
if __name__=='__main__':main()
