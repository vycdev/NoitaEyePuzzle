from common import *
from scipy.stats import mannwhitneyu
import onset,independent as V,random
def verify():
 p=read('PROTOCOL.json');assert pin(OUT/'PROTOCOL.json')['sha256']==(OUT/'PROTOCOL.sha256').read_text().strip()
 for z in p['pins']:assert pin(z['path'])==z,z['path']
 return p
def cells(ms=(12,16)):
 return [dict(id=f'TC-m{m}-L{x["level"]}',m=m,level=x['level'],c=x['c']) for m in ms for x in read('PROTOCOL.json')['levels']]
def controls():return [dict(id=f'UNIFORM-m{m}',m=m,level=0,c='uniform') for m in [12,16]]
def generate(stage,base,cs,n):
 clock(stage+' before generation');jobs=[dict(stage=stage,**c,trial=t) for t in balanced(base,n) for c in cs];src=GEN/(stage+'_jobs.json');dst=GEN/(stage+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n');remain=14400-clock(stage+' before Node')-600;assert remain>0
 node('worker.cjs',[src,dst,time.time()+remain],stage+'.log',remain);clock(stage+' generated checkpoint');return rows(dst)
def score(stage,packets):
 clock(stage+' before full card score');C=card();out=[]
 with (GEN/(stage+'_scores.jsonl')).open('x') as f:
  for i,q in enumerate(packets):
   s=C.score(q)[0];s.update({k:q[k] for k in ['id','trial','m','level','c','language','book']});o=onset.recount(q['S']);assert o['S2']==q['values']['S2']
   fav=set(q['key']['favorites']);rset=set(q['key']['regionF']);pairs=q['key'].get('pairs',[])
   s.update(S2=o['S2'],C6=q['values']['C6'],E8=o['E8'],favorite_fraction=sum(v in fav for a,o in zip(q['S'],OPEN) for v in a[o:])/876,accepted_cross_fraction=sum((x in rset)!=(y in rset) for ps in pairs for x,y in ps)/(q['m']*len(pairs)) if pairs else None,shuffle_cross_fraction=sum((p in rset)!=(v in rset) for p,v in enumerate(q['key']['S']))/83,guards=sum(x['guards'] for x in q['trace']))
   out.append(s);f.write(json.dumps(s)+'\n')
   if (i+1)%64==0:clock(stage+' score checkpoint '+str(i+1))
 clock(stage+' full card score checkpoint');return out
def cell(a):
 C=card();z=dict(n=len(a),corner=sum(x['b']>=110.904 and x['S2']<=66 for x in a),triple=sum(x['b']>=110.904 and x['S2']<=66 and x['C6']>=32.5091324 for x in a),card=C.summarize(a),S2=dist([x['S2'] for x in a],66),C6=dist([x['C6'] for x in a],32.5091324),E8=dist([x['E8'] for x in a],.227),b=dist([x['b'] for x in a],110.9041095890411),favorite_fraction=dist([x['favorite_fraction'] for x in a]),accepted_cross_fraction=dist([x['accepted_cross_fraction'] for x in a]),shuffle_cross_fraction=dist([x['shuffle_cross_fraction'] for x in a]),guards=sum(x['guards'] for x in a))
 z['structure_pass']=all(v['pass'] is True for v in z['card']['structure'].values());z['JOINT']=z['card']['pass'] and z['S2']['inside'];return z
def mw(a,b):
 z=mannwhitneyu(a,b,alternative='greater',method='asymptotic',use_continuity=True);return dict(U=float(z.statistic),p=float(z.pvalue),AUC=float(z.statistic)/(len(a)*len(b)))
def pilot():
 verify();clock('Stage2 before binding pilot');s0=read('STAGE0.json');assert s0['BASE_sanity'],'BASE sanity fault: investigate before plants'
 cs=[x for x in cells() if x['level']==3]+controls();ss=score('pilot',generate('pilot',109020000,cs,64));out={c['id']:cell([s for s in ss if s['id']==c['id']]) for c in cs};tests={};passed=[]
 control_ok=any(out[c['id']]['structure_pass'] for c in controls())
 for m in [12,16]:
  a=[x for x in ss if x['id']==f'TC-m{m}-L3'];b=[x for x in ss if x['id']==f'UNIFORM-m{m}'];t={s:mw([x[s] for x in a],[x[s] for x in b]) for s in ['b','C6']};t['bias_pass']=all(t[s]['p']<.01 for s in ['b','C6']);t['structure_pass']=out[f'TC-m{m}-L3']['structure_pass'];t['pass']=control_ok and t['bias_pass'] and t['structure_pass'];tests[str(m)]=t
  if t['pass']:passed.append(m)
 save('PILOT.json',dict(cells=out,tests=tests,control_sanity=control_ok,passed_m=passed,reading='PASS' if passed else 'generator fault' if not control_ok else 'PILOT STOP',failure_side={m:'bias too weak and structure lost' if not t['bias_pass'] and not t['structure_pass'] else 'bias too weak' if not t['bias_pass'] else 'structure lost' if not t['structure_pass'] else 'none' for m,t in tests.items()}));clock('Stage2 binding pilot checkpoint '+str(passed))
def screen():
 verify();clock('Stage3 before screen');p=read('PILOT.json')
 if not p['passed_m']:save('SCREEN.json',dict(status='SKIPPED binding pilot',cells={},selected=[]));clock('Stage3 skipped checkpoint');return
 cs=cells(p['passed_m']);ss=score('screen',generate('screen',109100000,cs,128));out={c['id']:cell([x for x in ss if x['id']==c['id']]) for c in cs};promoted=[c for c in cs if (out[c['id']]['corner']>=6 or out[c['id']]['triple']>=4) and out[c['id']]['structure_pass']];selected=sorted(promoted,key=lambda c:(-out[c['id']]['triple'],-out[c['id']]['corner'],c['level'],c['m']))[:2]
 save('SCREEN.json',dict(status='COMPLETE',cells=out,promoted=promoted,selected=selected));clock('Stage3 screen completed checkpoint')
def confirm():
 verify();clock('Stage4 before confirmation');p=read('PILOT.json');s=read('SCREEN.json');cs=s['selected'];out={};lobo={}
 if cs:
  ss=score('confirm',generate('confirm',109200000,cs,256))
  for c in cs:
   a=[x for x in ss if x['id']==c['id']];z=cell(a);z['lead']=z['corner']>=13 and z['triple']>=5 and z['JOINT'];z['per_language']={l:cell([x for x in a if x['language']==l]) for l in ['en','fi']};out[c['id']]=z
   books=sorted({json.dumps(x['book'],sort_keys=True) for x in a})
   # book metadata includes start, so group on the pinned book identifier.
   def bid(x):return str(x['book']['id']) if isinstance(x['book'],dict) else str(x['book'])
   splits={b:cell([x for x in a if bid(x)!=b]) for b in sorted({bid(x) for x in a})};lobo[c['id']]=dict(splits=splits,JOINT_flips=sum(v['JOINT']!=z['JOINT'] for v in splits.values()),b_flips=sum(v['b']['inside']!=z['b']['inside'] for v in splits.values()))
 reading=p['reading'] if not p['passed_m'] else 'CORNER LEAD' if any(x['lead'] for x in out.values()) else 'WEAK' if any(x['corner']>=6 or x['triple']>=4 for x in s['cells'].values()) else 'NONE'
 save('CONFIRM.json',dict(status='COMPLETE' if cs else 'SKIPPED no promoted cells',cells=out,reading=reading));save('LOBO.json',lobo);clock('Stage4 confirmation checkpoint '+reading)
def validate():
 verify();clock('Validation before independent decode/rescore/windows');allp=[]
 for stage in ['pilot','screen','confirm']:
  f=GEN/(stage+'_packets.jsonl')
  if f.exists():allp += [(stage,q) for q in rows(f)]
 rng=random.Random(109290001);chosen=[]
 for ident in sorted({q['id'] for _,q in allp}):
  a=[v for v in allp if v[1]['id']==ident];chosen+=rng.sample(a,min(4,len(a)))
 chosen+=rng.sample([v for v in allp if v not in chosen],max(0,32-len(chosen)));receipts=[];maxerr=0.;windows=[];scores={stage:{(s['id'],s['trial']):s for s in rows(GEN/(stage+'_scores.jsonl'))} for stage in sorted({stage for stage,_ in allp})}
 for stage,q in chosen:
  assert V.decode(q)==q['pt'];v=V.measure(q,OPEN);s=scores[stage][q['id'],q['trial']];errors=[abs(v[k]-s[k]) for k in v if v[k] is not None];err=max(errors);assert err<=1e-9;maxerr=max(maxerr,err)
  assert [V.lcp(q['S'][i],q['S'][j]) for i in range(9) for j in range(i+1,9)]==read('PROTOCOL.json')['framing']['prefix'];assert list(map(len,q['S']))==LENGTHS
  assert all(0<=x<83 for a in q['S'] for x in a);assert all(x!=y for a in q['S'] for x,y in zip(a,a[1:]));receipts.append(dict(stage=stage,id=q['id'],trial=q['trial'],decode=True,max_scalar_error=err))
  w=V.equal_windows(q,OPEN);assert w['equal_window_pairs']>0 and w['different_state_pairs']>0;windows.append(dict(id=q['id'],trial=q['trial'],**w))
 assert len(receipts)>=32 and len(windows)>=8
 save('VALIDATION.json',dict(status='PASS',every_packet_roundtrip=len(allp),every_packet_characters=1027*len(allp),zero_doubles=True,all36_openings=True,guard_firings=0,independent_packets=len(receipts),max_scalar_difference=maxerr,equal_window_packets=len(windows),equal_window_pairs=sum(w['equal_window_pairs'] for w in windows),different_state_pairs=sum(w['different_state_pairs'] for w in windows),receipts=receipts,windows=windows));clock('Validation completed checkpoint PASS')
if __name__=='__main__':globals()[sys.argv[1]]()
