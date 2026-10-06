import json,hashlib,time
from pathlib import Path
from independent_full import frame_extract,calc
INPUT=Path('scratch/luna_first_eight_input_v1.json')
EXPECTED='f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'

def main():
 raw=INPUT.read_bytes();digest=hashlib.sha256(raw).hexdigest()
 if digest!=EXPECTED:return {'status':'UNKNOWN','reason':'input SHA differs from brief','observed_sha256':digest}
 data=json.loads(raw.decode('utf-8-sig'))
 if not isinstance(data,dict) or not isinstance(data.get('body_rows'),list):return {'status':'UNKNOWN','reason':'input schema mismatch'}
 rows=data['body_rows']
 if len(rows)!=8:return {'status':'UNKNOWN','reason':'body count not eight','body_count':len(rows)}
 if data.get('ninth_present') is not False:return {'status':'UNKNOWN','reason':'input ninth marker not false'}
 if data.get('initial_markers_omitted') is not True:return {'status':'UNKNOWN','reason':'input marker metadata unexpected'}
 labels=[]
 for row in rows:
  if not isinstance(row,list) or len(row)!=2 or not isinstance(row[1],list):return {'status':'UNKNOWN','reason':'body row shape invalid'}
  labels.extend(row[1])
 if len(labels)!=914:return {'status':'UNKNOWN','reason':'event count mismatch','events':len(labels)}
 if any(type(x)!=int or x<0 or x>82 for x in labels):return {'status':'UNKNOWN','reason':'label out of range'}
 hold,times,frames=frame_extract(rows,rows[0][1][0])
 if len(times)!=82 or hold in times:return {'status':'UNKNOWN','reason':'frame support domain mismatch'}
 started=time.monotonic();result=calc(times,deadline=started+55);elapsed=time.monotonic()-started
 if elapsed>60:return {'status':'UNKNOWN','reason':'60 second cap exceeded','elapsed_seconds':elapsed}
 if result['new']<result['old']:return {'status':'UNKNOWN','reason':'grouped bound below baseline'}
 norm={str(x):sorted(ts) for x,ts in times.items()}
 times_raw=(json.dumps(norm,sort_keys=True,separators=(',',':'))+'\n').encode('utf-8')
 individual_raw=(json.dumps(result['individual'],separators=(',',':'))+'\n').encode('utf-8')
 group_raw=(json.dumps(result['groups'],separators=(',',':'))+'\n').encode('utf-8')
 return {'status':'PASS','input_sha256':digest,'body_count':len(rows),'event_count':len(labels),'cipher_label_min':min(labels),'cipher_label_max':max(labels),'first_cards':[row[1][0] for row in rows],'common_prefix_card':hold,'shared_first_card':True,'suffix_events':sum(len(row[1])-1 for row in rows),'frame_extraction':'Identity-start hold-only frame, per-body local time 0 after dropping common first output; for each observed card v locate current frame position x, require x!=hold, record t in T_x then swap frame[x] and frame[hold]. Ciphertext card equal to hold value is permitted.','frame_label_count':len(times),'empty_frame_labels':[x for x,v in times.items() if not v],'frame_time_sets':norm,'frame_time_sets_sha256':hashlib.sha256(times_raw).hexdigest(),'designated_labels':result['heavy'],'nondesignated_labels':result['light'],'baseline_bound':result['old'],'grouped_bound':result['new'],'group_path':result['path'],'individual_tables_sha256':hashlib.sha256(individual_raw).hexdigest(),'group_tables_sha256':hashlib.sha256(group_raw).hexdigest(),'runtime_seconds':elapsed,'scope':'First-eight shared-first-card fixed-hold necessary lower bound only. Relaxed across-length filler reuse; no key/full assignment/solution claim.'}
if __name__=='__main__':
 start=time.monotonic()
 try:r=main()
 except TimeoutError as e:r={'status':'UNKNOWN','reason':str(e),'elapsed_seconds':time.monotonic()-start}
 except Exception as e:r={'status':'UNKNOWN','reason':type(e).__name__+': '+str(e),'elapsed_seconds':time.monotonic()-start}
 Path(__file__).resolve().parent.joinpath('actual_result.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({k:v for k,v in r.items() if k not in ('frame_time_sets','group_path')}))
