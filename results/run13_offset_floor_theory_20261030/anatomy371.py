"""Authenticated saved-only anatomy; no target inputs or source/key fitting."""
import json,hashlib,sys,time,datetime
from pathlib import Path
from collections import Counter,defaultdict
from itertools import combinations
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'marathon21_source_law_independent_redteam_20261029'))
from measure345 import physical,prefix
from detect345 import runs
INPUTS=[(337,Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon21_source_law_13run_20261029/generated/screen_packets.jsonl'),'35045335d8f284e62785c2ccb650c6ea9619adc58d6b2b9cc4cffd07e696dc9d'),(345,Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/marathon21_source_law_independent_redteam_20261029/generated/screen_packets.jsonl'),'b73e0c2ad0bf164b070c0917b8828fb518b473b17954e98aff1d8c669944ff45')]
def clock(stage):
 d={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'charged_seconds':time.time()-1793316721,'stage':stage}
 with open(P/'CLOCK.jsonl','a') as f:f.write(json.dumps(d)+'\n')
 assert d['charged_seconds']<12600
 return d
def endpoint(q,h,tr):
 i,j,s,e,d=h['i'],h['j'],h['start'],h['end'],h['offset'];v=e+d
 if e>=len(q['S'][i]) or v>=len(q['S'][j]):return {'kind':'body_end','t':e,'u':v}
 a,b=q['S'][i][e],q['S'][j][v];f=dict(h['arrows']);g={v:k for k,v in f.items()}
 assert (a in f and f[a]!=b) or (b in g and g[b]!=a)
 x,y=tr[i][e],tr[j][v]
 k=q['key'];A=len(k['read'])
 def raw(z):
  site=k['read'][(sum(z['history'])-z['plain'])%A if k['id']=='LF4' else z['plain']]
  return z['pos'].index(site)
 ra,rb=raw(x),raw(y);raw_conflict=(ra in f and f[ra]!=rb) or (rb in g and g[rb]!=ra)
 event='guard_created_bijection_conflict' if not raw_conflict else 'unequal_next_inputs' if x['plain']!=y['plain'] else 'different_LF4_histories' if k['id']=='LF4' and x['history']!=y['history'] else 'transported_reader_conflict'
 return {'kind':'bijection_conflict','event_class':event,'t':e,'u':v,'left_face':a,'right_face':b,'existing_forward':f.get(a),'existing_reverse':g.get(b),'source_equal':x['plain']==y['plain'],'left_plain':x['plain'],'right_plain':y['plain'],'histories_equal':x['history']==y['history'],'guard_changed':[x['guard_changed'],y['guard_changed']],'guard_active':[x['guard'],y['guard']],'raw_next_faces':[ra,rb],'raw_next_conflicts_with_fixed_passage_map':raw_conflict,'aligned':d==0,'near_source_edit_boundary':bool((i in (0,1) and 24<=e<=72) or (j in (0,1) and 24<=v<=72))}
def main():
 clock('before_stage1');out=[];detail=[];auth=[]
 for step,path,pin in INPUTS:
  raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==pin
  auth.append({'step':step,'path':str(path),'bytes':len(raw),'sha256':pin})
  for line in raw.splitlines():
   q=json.loads(line)
   if q.get('control'):continue
   tr,guards,_=physical(q);H=q['H'];by=defaultdict(list)
   for h in H:by[h['i'],h['j']].append(h)
   offsets={k:sorted(set(h['offset'] for h in hs)) for k,hs in by.items()};m=max(map(len,offsets.values()),default=0)
   best=[k for k,v in offsets.items() if len(v)==m];hist,spans=runs(q['pt']);_,cipher=runs(q['S']);assert not cipher
   # Count longest aligned source run and the E1/W1 tail separately.
   pairs=[]
   for i,j in combinations(range(9),2):
    hh,rr=runs([q['pt'][i],q['pt'][j]])
    pairs.append({'i':i,'j':j,'Lmax':max(hh,default=0),'runs13':len(rr)})
   ends=[]
   for k in best:
    for h in by[k]:
     ends.append({'pair':list(k),'offset':h['offset'],'start':h['start'],'length':h['length'],'end_event':endpoint(q,h,tr)})
   shared_ticks=sum(r['length'] for r in spans)
   source_motif_offsets=defaultdict(set)
   # Exact shared-plaintext stretches at all offsets >=24, before any encryption.
   # Count maximal runs, not all nested substrings.
   for i,j in combinations(range(9),2):
    a,b=q['pt'][i],q['pt'][j]
    for d in range(1-len(a),len(b)):
     lo=max(0,-d);hi=min(len(a),len(b)-d);s=None
     for t in range(lo,hi+1):
      eq=t<hi and a[t]==b[t+d]
      if eq and s is None:s=t
      if not eq and s is not None:
       if t-s>=24:source_motif_offsets[i,j].add(d)
       s=None
   rec={'step':step,'arm':q['id'],'trial':q['trial'],'language':q['language'],'max_offsets':m,'threshold':4,'maximum_pairs':[{'pair':list(k),'offsets':offsets[k]} for k in best],'largest_absolute_displacement':max((abs(h['offset']) for h in H),default=None),'source_run13':bool(spans),'source_spans13':len(spans),'source_shared_ticks_in_long_runs':shared_ticks,'source_Lmax':max(hist,default=0),'source_E1W1_Lmax':pairs[0]['Lmax'],'source_max_distinct_copy_offsets24':max(map(len,source_motif_offsets.values()),default=0),'cipher_run13':False,'endpoint_counts':dict(Counter(x['end_event']['kind'] for x in ends)),'endpoints':ends}
   out.append(rec);detail.append({'step':step,'arm':q['id'],'trial':q['trial'],'source_spans':spans,'source_pairs':pairs,'passages':[dict(h,end_event=endpoint(q,h,tr)) for h in H]})
 summaries=[]
 for key in sorted(set((r['step'],r['arm']) for r in out)):
  a=[r for r in out if (r['step'],r['arm'])==key];events=[e['end_event'] for r in a for e in r['endpoints']]
  summaries.append({'step':key[0],'arm':key[1],'groups':len(a),'source_run13_groups':sum(r['source_run13'] for r in a),'source_E1W1_run13_groups':sum(r['source_E1W1_Lmax']>=13 for r in a),'source_Lmax_range':[min(r['source_Lmax'] for r in a),max(r['source_Lmax'] for r in a)],'offset_count_distribution':dict(sorted(Counter(r['max_offsets'] for r in a).items())),'source_copy_offset_floor_groups':sum(r['source_max_distinct_copy_offsets24']>=4 for r in a),'endpoints':len(events),'endpoint_event_classes':dict(Counter(e.get('event_class','body_end') for e in events)),'bijection_conflicts':sum(e['kind']=='bijection_conflict' for e in events),'conflicts_with_equal_next_source':sum(e.get('source_equal',False) for e in events),'conflicts_with_changed_guard':sum(any(e.get('guard_changed',[])) for e in events),'conflicts_with_equal_source_and_history':sum(e.get('source_equal',False) and e.get('histories_equal',False) for e in events),'cipher_run13_groups':0})
 (P/'generated/ANATOMY_DETAIL.json').write_text(json.dumps(detail,separators=(',',':'))+'\n')
 (P/'generated/ANATOMY_ENDPOINTS.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
 compact=[{**{k:v for k,v in r.items() if k!='endpoints'},'endpoint_event_classes':dict(Counter(e['end_event'].get('event_class','body_end') for e in r['endpoints']))} for r in out]
 (P/'ANATOMY_ROWS.json').write_text(json.dumps(compact,separators=(',',':'))+'\n')
 (P/'STAGE1.json').write_text(json.dumps({'authentication':auth,'originals':len(out),'physical_characters':1027*len(out),'summaries':summaries,'checkpoint':clock('stage1_complete')},indent=2)+'\n')
 print(json.dumps(summaries,indent=2))
if __name__=='__main__':main()
