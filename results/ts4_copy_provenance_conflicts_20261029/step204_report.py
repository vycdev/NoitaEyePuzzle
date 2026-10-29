import json,sys,collections,hashlib,datetime,math
from pathlib import Path
P=Path(__file__).resolve().parent;G=P/'generated';sys.path.insert(0,str(P))
from step204_scatter import run

def report(stage):
 grades=json.loads((G/(stage+'_grades.json')).read_text());data=list(map(json.loads,open(G/(stage+'_trace.jsonl'))));bytrial={d['packet']['trial']:d for d in data};rows=grades['rows'];summary={}
 for lang in ('all','en','fi'):
  rs=[r for r in rows if lang=='all' or r['language']==lang]; pairs=[(r,x) for r in rs for x in r['pairs']];events=[(r,x) for r,x in pairs if x['event']];both=[(r,x) for r,x in events if x['both_equal']];copy=[(r,x) for r,x in both if x['both_shared']]
  def count(predicate):return sum(any(predicate(x) for x in r['pairs']) for r in rs)
  summary[lang]={'packets':len(rs),'opportunity_packets':sum(bool(r['opportunity_groups']) for r in rs),'opportunity_groups':sum(r['opportunity_groups'] for r in rs),'window_pairs':len(pairs),'conflict_packets':count(lambda x:x['conflict']),'conflicting_window_pairs':sum(x['conflict'] for _,x in pairs),'event_packets':count(lambda x:x['event']),'event_window_pairs':len(events),'both_equal_packets':count(lambda x:x['both_equal']),'both_equal_window_pairs':len(both),'both_shared_packets':count(lambda x:x['both_shared']),'both_shared_window_pairs':len(copy),'both_equal_position_observations':sum(len(y) for _,x in both for y in x['positions']),'shared_position_observations':sum(q['shared'] for _,x in both for y in x['positions'] for q in y),'geometry':dict(collections.Counter(x['geometry'] for _,x in events)),'zero_event_packet_upper95':(1-.05**(1/len(rs))) if not both and rs else None}
 traces=[];types=collections.Counter();hist=collections.Counter();guards=collections.Counter()
 for r in rows:
  z=bytrial[r['trial']]['packet'];p=bytrial[r['trial']]['provenance'];nodes=p['nodes'];statecache={}
  for event in [x for x in r['pairs'] if x['both_equal']]:
   windows=[]
   for w,details in zip(event['windows'],event['positions']):
    i,j=w['i'],w['j'];
    for b in (i,j):
     if b not in statecache:statecache[b]=run(z['key'],z['S'][b],4,True)[2]
    out=[]
    for q in details:
     t=q['pos'];u=t+w['offset'];q['overlap_between_windows']=all(v['start']<=t<v['end'] for v in event['windows']);aa=statecache[i][t];bb=statecache[j][u];q['histories_differ']=aa['history']!=bb['history'];hist[str(q['histories_differ'])]+=1
     q['left_write_type']=p['ops'][nodes[q['left']]['op']]['type'];q['right_write_type']=p['ops'][nodes[q['right']]['op']]['type'];types[q['left_write_type']+'/'+q['right_write_type']]+=1
     def guarded(body,pos,st):
      if pos==0:return False
      prev=statecache[body][pos-1]; deck=[prev['deck'][k] for k in z['key']['actions'][prev['a']]]
      return deck.index(prev['c']) in st['sites']
     gl=guarded(i,t,aa);gr=guarded(j,u,bb);q['guards']=[gl,gr];guards[str(gl or gr)]+=1
     out.append({'position':t,'other_position':u,'left_plain':z['pt'][i][t],'right_plain':z['pt'][j][u],**q,'left_pre_emission':aa,'right_pre_emission':bb})
    windows.append({'window':w,'positions':out})
   traces.append({'trial':r['trial'],'language':r['language'],'book':p['book'],'pair_offset':event['key'],'geometry':event['geometry'],'agree':event['agree'],'forced_overlap_arrows':event['forced'],'off_overlap_arrows':event['off_overlap'],'disagree':event['disagree'],'inverse':event['inverse'],'both_shared':event['both_shared'],'windows':windows})
 out={'summary':summary,'positive_position_write_types':dict(types),'positive_position_differing_history':dict(hist),'positive_position_guard_either':dict(guards),'direct_validated_packets':len(grades['direct_indices']),'grading_seconds':grades['seconds']}
 (P/(stage.upper()+'_SUMMARY.json')).write_text(json.dumps(out,indent=2)+'\n');(G/(stage+'_positive_traces.json')).write_text(json.dumps(traces,separators=(',',':'))+'\n');print(json.dumps(out))
if __name__=='__main__':report(sys.argv[1])
