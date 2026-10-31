import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from compare755 import *
def make_rows(mode):
 base=readrows(PREV/'generated/rectangle_rows.jsonl')[0];rows=[];rng=np.random.default_rng(755998001)
 for l in LANGS:
  for j in range(8):
   for i in range(8):
    r=copy.deepcopy(base);early=20 if mode=='late' and j<4 else 40 if mode=='late' else 30 if mode=='zero' else [10,30,50,70,13,33,53,73][j];counts=[early//8+int(t<early%8) for t in range(8)]+[(100-early)//24+int(t<(100-early)%24) for t in range(24)]+[0]*32;r.update(stage='fixture_row_pipeline',language=l,key_index=j,source_index=i,key_trial=755998100+j,source_trial=755998200+i,lag_counts=counts,S2=100,E8=early/100)
    for f,(a,b) in zip(BINS,[(0,4),(4,8),(8,16),(16,32),(32,64)]):r[f]=sum(counts[a:b])
    r['occupancy']=[sum(counts[a:b])/sum(r['opportunities'][a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]];r['C5']=A.events(r)['C5'];r['role_seal']=digest([r['stage'],l,j,i,r['key_trial'],r['source_trial'],r['key_hash'],r['source_hash']]);rows.append(r)
 return rows
if __name__=='__main__':
 clock('late_descriptive_row_label_audit_before');entries=[]
 for label in ['FAILED_CONTROL','INCOMPLETE','INSTRUMENT_WEAK','LATE_TAIL','LATE_KEYS','E8_NOT_KEYED','NO_LATE_KEYS','UNCLEAR']:
  mode='late' if label=='LATE_KEYS' else 'noise' if label=='UNCLEAR' else 'zero';rows=make_rows(mode);p=G/'row_label_fixture.jsonl';p.write_text(''.join(canon(r)+'\n' for r in rows));rows=readrows(p);validate(rows,stage='fixture_row_pipeline',shape=(8,8));mats={l:(matrix(rows,l,'E8')[:,:4],matrix(rows,l,'E8')[:,4:]) for l in LANGS};z=paired_stats(mats,seed=755998300,perms=10000)
  cis=[variance_interval(matrix(rows,l,'E8'),seed=755998400) for l in LANGS];vv=sum(c['variance'] for c in cis)/2;se=math.sqrt(sum(c['se']**2 for c in cis))/2;z['pooled_SD95']=[math.sqrt(max(0,vv+t*1.95996398454*se)) for t in [-1,1]];z['calibrated']=label=='E8_NOT_KEYED';tail_values=[.10,.10] if label=='LATE_TAIL' else [];z['confirmed']=sum(.30-x>=.08 for x in tail_values);st=dict(controls_done=label!='FAILED_CONTROL',complete=label!='INCOMPLETE',instrument=label!='INSTRUMENT_WEAK',logic_repairs=0,no_value_repairs=0,formatting_repairs=0)
  actual=finalizer(z,st);assert actual==label,(label,actual,z);render=renderer(z,st);entries.append({'label':label,'rows':len(rows),'row_order_hash':digest([[r['language'],r['key_index'],r['source_index']] for r in rows]),'row_hash':digest(rows),'derived_statistics':z,'renderer_hash':digest(render)})
 save('ROW_LABEL_AUDIT.json',{'status':'LATE_DESCRIPTIVE','cases':entries,'verdict_weight':False,'description':'Extra row-to-stat-to-label rehearsal after Stage2; supplements the preStage2 serialized-statistics/row-validator controls without changing scientific code or outputs.'});clock('late_descriptive_row_label_audit_checkpoint');print('ROW_LABEL_AUDIT_DONE',flush=True)
