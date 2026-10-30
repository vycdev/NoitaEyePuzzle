from common735 import *
import sys,itertools

def pcorner(r):
 if r is None:return None
 if 'lag_counts' in r:lag=r['lag_counts'];opp=r.get('opportunities',[36]*64)
 elif 'lag' in r:lag=r['lag'];opp=r.get('opportunities',[36]*64)
 else:return r.get('C5',r.get('corner',r.get('group_corner')))
 if not all(f in r for f in FLOORS):return r.get('C5',r.get('corner',r.get('group_corner')))
 joint=all(r[f]>=t and not(f=='closures' and r.get('closure_status')=='UNKNOWN') and not(f=='triangle_agreements' and r.get('triangle_failures',0)) for f,t in FLOORS.items())
 c=joint and r.get('doubles',0)==0 and 45<=sum(lag[:32])<=95 and sum(lag[:4])*144<=6*sum(opp[:4]) and sum(lag[4:8])*144>=8*sum(opp[4:8])
 old=r.get('C5',r.get('corner',r.get('group_corner')))
 if old is not None:assert c==old,('corner mismatch',r.get('id'),r.get('trial'))
 return c

def packetrow(p,r,cohort,extended):
 S=p['S'];g=GAPS if extended else SHORT;raw=literal(S,g);assert raw==positions(S,g)
 op=opening(S,g)
 return {'cohort':cohort,'trial':p.get('trial',p.get('seed')),'role':p.get('id',p.get('arm')),'language':p.get('language','unknown'),'book':str(p.get('book',{}).get('id','unknown')) if isinstance(p.get('book'),dict) else str(p.get('book','unknown')),'raw':raw,**op,'opportunities':[sum(max(0,len(s)-d) for s in S) for d in g],'corner':pcorner(r),**ov(raw[:11])}

def summary(rr,target=EYE):
 n=len(rr);out={'n':n,'undefined':sum(r['Omega'] is None for r in rr)}
 for k in ('raw','removed','dedup'):
  vv=[ov(r[k][:11]) for r in rr];vals=[x['Omega'] for x in vv if x['Omega'] is not None]
  out[k]={'band':band([(x['O'],x['V']) for x in vv]),'median_Omega':statistics.median(vals) if vals else None,'mean_O':statistics.mean(x['O'] for x in vv),'mean_V':statistics.mean(x['V'] for x in vv),'ratio_of_means':sum(x['O'] for x in vv)/sum(x['total'] for x in vv) if sum(x['total'] for x in vv) else None,'mean_total':statistics.mean(x['total'] for x in vv),'gap_means':[statistics.mean(r[k][i] for r in rr) for i in range(11)],'total_placement':scalar_rank([x['total'] for x in vv],132),'placement_note':'Adjusted reference placed against raw Eye only as instrument, not adjusted Eye placement; actual adjusted placement is Stage5.'}
 out['S2_J_corner_note']='Saved cross-body metrics and own C5 flags used only to stratify; within-body gap counts are recomputed. Cohorts stay separate.'
 return out

def tables(rows):
 groups=collections.defaultdict(list)
 for r in rows:
  for lang in ('all',r['language']):
   groups[(r['cohort'],r['role'],lang,'all')].append(r)
   if r['corner']:groups[(r['cohort'],r['role'],lang,'own_C5')].append(r)
 return {'/'.join(k):summary(v) for k,v in sorted(groups.items())}
def pilot():
 assert load(P/'CONTROL_CHECKLIST.json')['status']=='PASS';clock('stage3_pilot_before');d=[x for x in load(P/'INPUTS.json') if x['cohort']=='644'][0];by=collections.defaultdict(dict)
 for p in stream(d['packets']):
  if p['id'] not in ('K0','R_6_3'):continue
  if len(by)>=32 and p['trial'] not in by:break
  c=literal(p['S'],SHORT);assert c==positions(p['S'],SHORT);by[p['trial']][p['id']]=ov(c)
 assert len(by)==32 and all(set(v)=={'K0','R_6_3'} for v in by.values())
 diff=[cmpov((v['K0']['O'],v['K0']['V']),(v['R_6_3']['O'],v['R_6_3']['V'])) for v in by.values()];wins=diff.count(1);loss=diff.count(-1);p=exact_p(wins,loss);med={a:statistics.median(v[a]['Omega'] for v in by.values()) for a in ('K0','R_6_3')};sep=med['K0']>med['R_6_3'] and p<=.002
 save('SAVED_PILOT.json',{'n':32,'medians':med,'K_higher':wins,'R_higher':loss,'ties':diff.count(0),'paired_sign_p':p,'separates':sep,'blocks':dict(by)});clock('stage3_pilot_checkpoint');assert sep,'OBSERVATION_FAILS'

def run():
 assert load(P/'SAVED_PILOT.json')['separates'];clock('stage3_census_before');t=time.monotonic();audit=[];allrows=[]
 with (G/'census_rows.jsonl').open('w') as out:
  for d in load(P/'INPUTS.json'):
   if d['status']=='SKIPPED':audit.append(d);continue
   s=time.monotonic();count=collections.Counter();scored=0;sourcepins=[pin(d['packets'])]+([pin(d['rows'])] if d['rows'] else [])
   rf=iter(load(d['rows'])) if d['rows'] and d['rows'].endswith('.json') else iter(stream(d['rows'])) if d['rows'] else None
   for p in stream(d['packets']):
    r=next(rf) if rf else None
    role=p.get('id',p.get('arm'));trial=p.get('trial',p.get('seed'))
    if r is not None:assert (r.get('id',r.get('arm')),r.get('trial',r.get('seed')))==(role,trial)
    if d['roles'] and role.removesuffix('_NULL') not in d['roles'] and role not in d['roles']:continue
    if 'S' not in p:
     count[role+'_UNREADABLE']+=1
     if d['required']:raise ValueError('required unreadable '+role)
     continue
    if r is None and d['cohort']=='650_lane3':
     import sys
     sys.path.insert(0,str(ROOT/'results/r63_held_out_card_20261030'));import study644
     r=study644.score(p)
    row=packetrow(p,r,d['cohort'],d['extended']);count[role]+=1;allrows.append(row);out.write(json.dumps(row,separators=(',',':'))+'\n');scored+=1
   if rf is not None:assert next(rf,None) is None
   save('CENSUS_CHECKPOINT.json',{'last_cohort':d['cohort'],'completed':audit,'current_counts':dict(count),'elapsed_seconds':time.monotonic()-t})
   a={'cohort':d['cohort'],'status':'DONE' if scored else 'SKIPPED','reason':None if scored else 'No requested arm IDs in the saved cohort.','roles':dict(count),'source_pins':sourcepins,'seconds':time.monotonic()-s};audit.append(a);print(json.dumps(a),flush=True)
   assert time.monotonic()-t<2400,'stage3 time limit'
 for d in load(P/'PROTOCOL.json')['required_roles']:
  found=next(a['roles'] for a in audit if a['cohort']==d)
  for a in load(P/'PROTOCOL.json')['required_roles'][d]:assert found.get(a,0)>=256,(d,a)
 save('CENSUS.json',audit);save('CENSUS_TABLES.json',tables(allrows));clock('stage3_census_checkpoint')
if __name__=='__main__':pilot() if sys.argv[-1]=='pilot' else run()
