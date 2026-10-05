import importlib.util,json,hashlib,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
INPUT=Path('scratch/luna_first_eight_input_v1.json')
EXPECTED='f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
DEP=Path('results/hold_normalized_independent_v1/attempt_03/independent.py')

def run():
    raw=INPUT.read_bytes(); digest=hashlib.sha256(raw).hexdigest()
    if digest!=EXPECTED: return {'status':'UNKNOWN','reason':'input hash mismatch','observed_sha256':digest}
    data=json.loads(raw.decode('utf-8-sig'))
    if not isinstance(data,dict) or not isinstance(data.get('body_rows'),list): return {'status':'UNKNOWN','reason':'unexpected JSON shape'}
    rows=data['body_rows']
    if len(rows)!=8: return {'status':'UNKNOWN','reason':'body count is not eight','body_count':len(rows)}
    bodies=[]
    for row in rows:
        if not isinstance(row,list) or len(row)!=2 or not isinstance(row[1],list): return {'status':'UNKNOWN','reason':'bad body row shape'}
        bodies.append({'name':row[0],'labels':row[1]})
    all_labels=[x for b in bodies for x in b['labels']]
    if sum(len(b['labels']) for b in bodies)!=914: return {'status':'UNKNOWN','reason':'event count mismatch'}
    if any(not isinstance(x,int) or x<0 or x>82 for x in all_labels): return {'status':'UNKNOWN','reason':'label outside 0..82'}
    firsts=[b['labels'][0] for b in bodies if b['labels']]
    if len(firsts)!=8: return {'status':'UNKNOWN','reason':'empty body'}
    if len(set(firsts))!=1: return {'status':'NOT_APPLICABLE','reason':'first emitted card differs across bodies','firsts':firsts}
    c=firsts[0]
    times={x:set() for x in range(83) if x!=c}
    per_body=[]; card_c_suffix=0
    for body in bodies:
        suffix=body['labels'][1:]
        frame=list(range(83)); extracted=[]
        if len(suffix)!=len(body['labels'])-1: return {'status':'UNKNOWN','reason':'prefix drop failure'}
        for t,card in enumerate(suffix):
            if card==c: card_c_suffix+=1
            x=frame.index(card)
            if x==c: return {'status':'UNKNOWN','reason':'held frame position selected','body':body['name'],'time':t}
            times[x].add(t);extracted.append(x)
            frame[x],frame[c]=frame[c],frame[x]
        per_body.append({'name':body['name'],'full_events':len(body['labels']),'suffix_events':len(suffix),'suffix_c_card_outputs':sum(v==c for v in suffix),'extracted_positions':extracted})
    if len(times)!=82 or c in times: return {'status':'UNKNOWN','reason':'frame label set invariant failure'}
    # Load this audit's own frozen synthetic implementation, never the producer.
    spec=importlib.util.spec_from_file_location('independent_moment',DEP)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    old,new,heavy,light=mod.cycle_floors(times,8)
    base,path0=mod.partition(old,len(heavy));enh,path1=mod.partition(new,len(heavy))
    if enh<base: return {'status':'UNKNOWN','reason':'enhanced below baseline'}
    def annotate(path): return [{'length':L,'designated_labels':[heavy[i] for i in range(len(heavy)) if mask>>i&1],'floor':cost} for L,mask,cost in path]
    normalized={str(x):sorted(ts) for x,ts in times.items()}
    timesbytes=(json.dumps(normalized,sort_keys=True,separators=(',',':'))+'\n').encode()
    return {
      'status':'PASS','input_sha256':digest,'body_count':8,'event_count':914,'label_min':min(all_labels),'label_max':max(all_labels),
      'first_cards':firsts,'common_prefix_card':c,'shared_prefix':True,'suffix_reset':'identity by common-prefix gauge; each body drops exactly first event',
      'frame_extraction':'For each suffix output card v, locate its current position x in the identity-start hold-only frame; require x!=c, record t in T_x, then swap frame[x] with frame[c]. Ciphertext card value c is allowed to recur.',
      'frame_labels':len(times),'frame_labels_including_empty':len(times),'empty_frame_labels':[x for x in times if not times[x]],'selected_hold_violations':0,
      'suffix_events':sum(len(b['labels'])-1 for b in bodies),'ciphertext_c_outputs_in_suffix':card_c_suffix,'body_details':per_body,
      'designated_labels':heavy,'designated_counts':{str(x):len(times[x]) for x in heavy},'nondesignated_count':len(light),
      'baseline_floor':base,'all_occupant_floor':enh,'baseline_path':annotate(path0),'all_occupant_path':annotate(path1),
      'normalized_times_sha256':hashlib.sha256(timesbytes).hexdigest(),'normalized_times':normalized,
      'scope':'Necessary lower bound only for the fixed shared-hold/common-first-card model and these first eight streams. Partition DP permits nondesignated reuse across cycles; no key, plaintext or full assignment witness.'
    }

if __name__=='__main__':
    t=time.monotonic();result=run();elapsed=time.monotonic()-t
    result['elapsed_seconds']=elapsed
    if elapsed>60: result={'status':'UNKNOWN','reason':'60 second runtime cap exceeded','elapsed_seconds':elapsed}
    p=HERE/'actual_result.json';p.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':result['status'],'reason':result.get('reason'),'baseline':result.get('baseline_floor'),'enhanced':result.get('all_occupant_floor'),'elapsed':elapsed}))
