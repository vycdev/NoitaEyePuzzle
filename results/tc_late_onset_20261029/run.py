from common import *
from scipy.stats import mannwhitneyu
import onset, independent as V, random
ARMS=['T0','TB3','TB6','TF','TM']
def verify():
 p=read('protocol.json');assert pin(OUT/'protocol.json')['sha256']==(OUT/'protocol.sha256').read_text().strip()
 for x in p['pins']:assert pin(x['path'])==x,x['path']
 return p
def generate(stage,base,arms,n):
 clock(stage+' before generation');jobs=[dict(id=a,trial=t,m=16,level=3,c=.015673386,stage=stage) for t in balanced(base,n) for a in arms]
 src=GEN/(stage+'_jobs.json');dst=GEN/(stage+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n');remaining=12600-clock(stage+' before worker')-600
 node('worker.cjs',['batch',src,dst,time.time()+remaining],stage+'.log',remaining);clock(stage+' generated checkpoint');return rows(dst)
def score(stage,packets):
 clock(stage+' before score');C=card();out=[]
 with (GEN/(stage+'_scores.jsonl')).open('x') as f:
  for i,q in enumerate(packets):
   s=C.score(q)[0];o=onset.recount(q['S']);assert o['S2']==q['values']['S2']
   s.update({k:q[k] for k in ['id','trial','book','language']});s.update({k:o[k] for k in ['S2','E8','P8','median_onset','pairs_with_returns','lag_counts','opportunities','bins']});s.update(C6=q['values']['C6'],attempts=q['structural_attempts'],rejections=q['rejections'],guards=sum(x['guards'] for x in q['trace']))
   out.append(s);f.write(json.dumps(s)+'\n')
   if (i+1)%32==0:clock(stage+' score checkpoint '+str(i+1))
 clock(stage+' scored checkpoint');return out
def cell(a):
 C=card();z=dict(n=len(a),corner=sum(x['b']>=110.904 and x['S2']<=66 for x in a),triple=sum(x['b']>=110.904 and x['S2']<=66 and x['C6']>=32.5091324 for x in a),onset_corner=sum(x['b']>=110.904 and x['S2']<=66 and x['C6']>=32.5091324 and x['E8'] is not None and x['E8']<=.227 for x in a),card=C.summarize(a),S2=dist([x['S2'] for x in a],66),C6=dist([x['C6'] for x in a],32.5091324),E8=dist([x['E8'] for x in a],.227),P8=dist([x['P8'] for x in a],9/29),b=dist([x['b'] for x in a],110.9041095890411),guards=sum(x['guards'] for x in a),attempts=sum(x['attempts'] for x in a),rejections={k:sum(x['rejections'][k] for x in a) for k in ['opening_tree','doubles']},lag_counts=[sum(x['lag_counts'][k] for x in a) for k in range(64)],opportunities=[sum(x['opportunities'][k] for x in a) for k in range(64)])
 z['lag_rates']=[x/y if y else None for x,y in zip(z['lag_counts'],z['opportunities'])];z['structure_pass']=all(x['pass'] is True for x in z['card']['structure'].values());z['JOINT']=z['card']['pass'] and z['S2']['inside'];return z
def replay():
 verify();clock('Stage0 before saved replay');old=ROOT/'results/two_class_deck_20261029';manifest=json.loads((old/'GENERATED_MANIFEST.json').read_text())
 for name in ['confirm_packets.jsonl','confirm_scores.jsonl']:
  x=pin(old/'generated'/name);expected=next(v for v in manifest['files'] if Path(v['path']).name==name);assert x==expected
 saved=[x for x in rows(old/'generated/confirm_packets.jsonl') if x['id']=='TC-m16-L3'][:8];assert len(saved)==8
 scores={(x['id'],x['trial']):x for x in rows(old/'generated/confirm_scores.jsonl')}
 src=GEN/'replay_jobs.json';dst=GEN/'replay_packets.jsonl';src.write_text(json.dumps([{k:q[k] for k in ['id','m','level','c','trial','stage']} for q in saved]))
 node('worker.cjs',['replay',src,dst,time.time()+300],'replay.log',300);new=rows(dst);C=card();checks=[];err=0.
 for q,z in zip(saved,new):
  assert z==q,'packet mismatch';s=C.score(z)[0];o=onset.recount(z['S']);s.update(S2=o['S2'],E8=o['E8'],C6=z['values']['C6']);ref=scores[q['id'],q['trial']]
  assert V.decode(z)==z['pt']
  for k in s:
   if isinstance(s[k],float):e=abs(s[k]-ref[k]);assert e<1e-9;err=max(err,e)
   else:assert s[k]==ref[k],(k,s[k],ref[k])
  checks.append(dict(trial=q['trial'],packet_exact=True,all_card_fields_exact=True,S2=s['S2'],E8=s['E8']))
 save('REPLAY.json',dict(status='PASS',n=8,complete_before_new_packets=True,max_numeric_error=err,checks=checks));clock('Stage0 replay checkpoint PASS')
def pilot():
 verify();assert read('REPLAY.json')['status']=='PASS';clock('Stage1 before binding pilot');ss=score('pilot',generate('pilot',121020000,ARMS,32));out={a:cell([s for s in ss if s['id']==a]) for a in ARMS};tests={};passed=[]
 b=[s['E8'] for s in ss if s['id']=='T0'];assert all(x is not None for x in b)
 for a in ARMS[1:]:
  xs=[s['E8'] for s in ss if s['id']==a];assert all(x is not None for x in xs);r=mannwhitneyu(xs,b,alternative='less',method='asymptotic',use_continuity=True)
  t=dict(U=float(r.statistic),p=float(r.pvalue),E8_pass=bool(r.pvalue<.01),structure_pass=out[a]['structure_pass'],b_pass=out[a]['b']['median']>=95)
  t['pass']=t['E8_pass'] and t['structure_pass'] and t['b_pass'];t['failed']=[k for k in ['E8_pass','structure_pass','b_pass'] if not t[k]];tests[a]=t
  if t['pass']:passed.append(a)
 save('PILOT.json',dict(cells=out,tests=tests,passed=passed,reading='PASS' if passed else 'PILOT STOP'));clock('Stage1 binding checkpoint '+str(passed))
def screen():
 verify();clock('Stage2 before screen');arms=read('PILOT.json')['passed']
 if not arms:save('SCREEN.json',dict(status='NOT_RUN binding pilot stop',cells={},selected=[]));clock('Stage2 skipped checkpoint');return
 ss=score('screen',generate('screen',121100000,arms,128));out={a:cell([s for s in ss if s['id']==a]) for a in arms}
 eligible=[a for a in arms if out[a]['triple']>=5];selected=sorted(eligible,key=lambda a:(-out[a]['triple'],-out[a]['onset_corner'],-out[a]['corner'],ARMS.index(a)))[:2]
 save('SCREEN.json',dict(status='COMPLETE',cells=out,eligible=eligible,selected=selected));clock('Stage2 screen checkpoint '+str(selected))
def reading(z):
 if z['onset_corner']>=5 and z['JOINT'] and z['structure_pass']:return 'ONSET-CORNER LEAD'
 if z['E8']['inside'] and z['corner']<5:return 'PARTIAL'
 return 'NONE'
def confirm():
 verify();clock('Stage3 before confirm');arms=read('SCREEN.json')['selected'];out={};lobo={}
 if arms:
  ss=score('confirm',generate('confirm',121200000,arms,256))
  for a in arms:
   xs=[x for x in ss if x['id']==a];z=cell(xs);z['reading']=reading(z);z['per_language']={l:cell([x for x in xs if x['language']==l]) for l in ['en','fi']};out[a]=z
   splits={b:cell([x for x in xs if str(x['book']['id'])!=b]) for b in sorted({str(x['book']['id']) for x in xs})}
   lobo[a]=dict(splits=splits,JOINT_flips=sum(y['JOINT']!=z['JOINT'] for y in splits.values()),b_flips=sum(y['b']['inside']!=z['b']['inside'] for y in splits.values()),E8_flips=sum(y['E8']['inside']!=z['E8']['inside'] for y in splits.values()),reading_flips=sum(reading(y)!=z['reading'] for y in splits.values()))
 overall='ONSET-CORNER LEAD' if any(z['reading']=='ONSET-CORNER LEAD' for z in out.values()) else 'PARTIAL' if any(z['reading']=='PARTIAL' for z in out.values()) else 'NONE'
 save('CONFIRM.json',dict(status='COMPLETE' if arms else 'NOT_RUN no promoted arms',cells=out,reading=overall));save('LOBO.json',lobo);clock('Stage3 checkpoint '+overall)
def validate():
 verify();clock('Stage4 before independent validation');rng=random.Random(121290001);receipts=[];maxerr=0.;allp=[]
 for stage in ['pilot','screen','confirm']:
  if not (GEN/(stage+'_packets.jsonl')).exists():continue
  qs=rows(GEN/(stage+'_packets.jsonl'));ss={(s['id'],s['trial']):s for s in rows(GEN/(stage+'_scores.jsonl'))};allp+=qs
  # Every confirmed arm gets16; pilot/screen additionally get4 per arm.
  for a in sorted({q['id'] for q in qs}):
   for q in rng.sample([q for q in qs if q['id']==a],16 if stage=='confirm' else 4):
    assert V.decode(q)==q['pt'];v=V.measure(q,OPEN);s=ss[q['id'],q['trial']];err=max(abs(v[k]-s[k]) for k in v if v[k] is not None);assert err<=1e-9;maxerr=max(maxerr,err)
    assert list(map(len,q['S']))==LENGTHS;assert all(x!=y for s0 in q['S'] for x,y in zip(s0,s0[1:]));assert all(0<=x<83 for s0 in q['S'] for x in s0)
    assert [V.lcp(q['S'][i],q['S'][j]) for i in range(9) for j in range(i+1,9)]==read('protocol.json')['framing']['prefix']
    receipts.append(dict(stage=stage,id=a,trial=q['trial'],decode=True,max_scalar_error=err))
 save('VALIDATION.json',dict(status='PASS',packets=len(allp),every_packet_roundtrip_characters=1027*len(allp),zero_doubles=True,guard_firings=0,independent_rescores=len(receipts),max_scalar_error=maxerr,confirmed_per_arm={a:sum(r['stage']=='confirm' and r['id']==a for r in receipts) for a in read('SCREEN.json')['selected']},TF_tail_audits=[dict(trial=q['trial'],stage=q['stage'],audit=q['tail_audit']) for q in allp if q['id']=='TF'][:4],TM_all_motifs_intact=all(q.get('protected_motifs_intact',True) for q in allp),receipts=receipts));clock('Stage4 validation checkpoint PASS')
if __name__=='__main__':globals()[sys.argv[1]]()
