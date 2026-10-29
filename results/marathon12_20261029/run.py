from common import *
from scipy.stats import mannwhitneyu
import onset,independent as V,random

def score(stage,packets):
 clock(stage+' before scoring');C=card();out=[]
 with (GEN/(stage+'_scores.jsonl')).open('x') as f:
  for i,q in enumerate(packets):
   s=C.score(q)[0];s.update({k:q[k] for k in ['id','trial','language','book','source_hash','base_source_hash','key_hash']});o=onset.recount(q['S']);assert o['S2']==q['values']['S2'];s.update(S2=o['S2'],E8=o['E8'],P8=o['P8'],C6=q['values']['C6'])
   s['corner']=s['b']>=110.9041095890411 and s['S2']<=66;s['triple']=s['corner'] and s['C6']>=32.5091324;s['onset_corner']=s['triple'] and s['E8'] is not None and s['E8']<=.227
   out.append(s);f.write(json.dumps(s)+'\n')
   if (i+1)%16==0:clock(stage+' scoring checkpoint '+str(i+1))
 clock(stage+' scored checkpoint');return out
def cell(a):
 C=card();z=dict(n=len(a),corner=sum(x['corner'] for x in a),triple=sum(x['triple'] for x in a),onset_corner=sum(x['onset_corner'] for x in a),card=C.summarize(a))
 for k,eye in [('E8',15/66),('S2',66),('C6',32.5091324),('b',110.9041095890411)]:z[k]=dist([x[k] for x in a],eye)
 z['JOINT']=z['card']['pass'] and z['S2']['inside'];z['structure_pass']=all(x['pass'] is True for x in z['card']['structure'].values());return z
def generate(stage,n,cs,base):
 p=verify();jobs=[dict(id=c,trial=t,stage=stage,cross_mean=p['toy']['cross_mean']) for t in balanced(base,n) for c in cs];return node(jobs,stage)
def mw(a,b,alt):
 if any(x is None for x in a+b):return dict(status='FAIL undefined',p=1.,U=None)
 z=mannwhitneyu(a,b,alternative=alt,method='asymptotic',use_continuity=True);return dict(p=float(z.pvalue),U=float(z.statistic),AUC=float(z.statistic)/(len(a)*len(b)),alternative=alt)
def pilot():
 p=verify();clock('Stage3 before binding pilot');ss=score('pilot',generate('pilot',32,['POS','TC','M16'],124010000));groups={c:[s for s in ss if s['id']==c] for c in ['POS','TC','M16']};tests=dict(E8=mw([x['E8'] for x in groups['POS']],[x['E8'] for x in groups['TC']],'less'),triple=mw([int(x['triple']) for x in groups['POS']],[int(x['triple']) for x in groups['TC']],'greater'))
 paired=all(a['key_hash']==b['key_hash'] and a['base_source_hash']==b['base_source_hash'] for a,b in zip(groups['POS'],groups['TC']));assert paired
 ok=all(t['p']<.01 for t in tests.values());save('PILOT.json',dict(status='PASS' if ok else 'PILOT STOP',cells={c:cell(g) for c,g in groups.items()},tests=tests,paired_key_and_base_source=paired,n_per_cohort=32,missing_E8=sum(x['E8'] is None for x in ss),triple_score='Frozen binary conjunction, ties retained. No continuous replacement.'))
 clock('Stage3 binding pilot checkpoint '+('PASS' if ok else 'STOP'));print(json.dumps(read('PILOT.json')['tests']))
 if not ok:
  save('SCREEN.json',dict(status='NOT_RUN binding pilot failed',cells={c:dict(n=0,status='NOT_RUN',corner=None,triple=None,onset_corner=None,E8=None) for c in IDS},selected=[]))
  save('CONFIRM.json',dict(status='NOT_RUN binding pilot failed',cells={},reading='PILOT STOP'))
  save('LOBO.json',dict(status='NOT_RUN binding pilot failed'))
def screen():
 verify();assert read('PILOT.json')['status']=='PASS';clock('Stage4 before screen');ss=score('screen',generate('screen',64,IDS+['TC','M16'],124100000));out={c:cell([x for x in ss if x['id']==c]) for c in IDS+['TC','M16']};eligible=[c for c in IDS if (out[c]['onset_corner']>=2 or out[c]['triple']>=4) and out[c]['E8']['median'] is not None and out[c]['E8']['median']<=.35];selected=sorted(eligible,key=lambda c:(-out[c]['onset_corner'],-out[c]['triple'],IDS.index(c)))[:2]
 save('SCREEN.json',dict(status='COMPLETE',cells=out,eligible=eligible,selected=selected));clock('Stage4 screen checkpoint')
def confirm():
 verify();cs=read('SCREEN.json')['selected'];out={};lobo={};clock('Stage4 before confirmation')
 if cs:
  ss=score('confirm',generate('confirm',256,cs+['TC','M16'],124200000))
  for c in cs+['TC','M16']:
   a=[x for x in ss if x['id']==c];z=cell(a);z['lead']=c in cs and z['onset_corner']>=5 and z['JOINT'];z['per_language']={lang:cell([x for x in a if x['language']==lang]) for lang in ['en','fi']};out[c]=z
   splits={b:cell([x for x in a if str(x['book']['id'])!=b]) for b in sorted({str(x['book']['id']) for x in a})};lobo[c]=dict(splits=splits,JOINT_flips=sum(v['JOINT']!=z['JOINT'] for v in splits.values()))
 reading='LEAD' if any(z['lead'] for z in out.values()) else 'WEAK' if cs else 'NONE';save('CONFIRM.json',dict(status='COMPLETE' if cs else 'NOT_RUN no promotion',cells=out,reading=reading));save('LOBO.json',lobo);clock('Stage4 confirmation checkpoint '+reading)
def validate():
 verify();clock('Validation before independent physical/scalar check');allp=[];scores={}
 for stage in ['pilot','screen','confirm']:
  f=GEN/(stage+'_packets.jsonl')
  if f.exists():
   a=rows(f);allp.extend((stage,q) for q in a);scores[stage]={(s['id'],s['trial']):s for s in rows(GEN/(stage+'_scores.jsonl'))}
 rng=random.Random(124290001);chosen=rng.sample(allp,min(32,len(allp)));receipt=[];maxerr=0.;windows=[]
 for stage,q in chosen:
  assert V.decode(q)==q['pt'];v=V.measure(q,OPEN);s=scores[stage][q['id'],q['trial']];err=max(abs(v[k]-s[k]) for k in v if v[k] is not None);assert err<1e-9;maxerr=max(maxerr,err)
  assert [V.lcp(q['S'][i],q['S'][j]) for i in range(9) for j in range(i+1,9)]==read('protocol.json')['framing']['prefix'];assert list(map(len,q['S']))==LENGTHS;assert all(0<=x<83 for a in q['S'] for x in a);assert all(x!=y for a in q['S'] for x,y in zip(a,a[1:]));receipt.append(dict(stage=stage,id=q['id'],trial=q['trial'],decode=True,max_error=err));windows.append(V.equal_windows(q,OPEN))
 # Exactly replay existing cases, never new draws after a pilot STOP.
 replay=[]
 for c in sorted({q['id'] for _,q in allp}):
  replay.extend([q for _,q in allp if q['id']==c][:2])
 jobs=[{k:q[k] for k in ['id','trial','stage','cross_mean']} for q in replay];replayed=node(jobs,'seed_replay');assert replayed==replay
 save('VALIDATION.json',dict(status='PASS',packets=len(allp),roundtrip_characters=1027*len(allp),independent_packets=len(receipt),max_scalar_error=maxerr,seed_replays=len(replay),zero_doubles=True,all36_openings=True,physical_decode='separate inverse/scatter implementation',equal_window_pairs=sum(x['equal_window_pairs'] for x in windows),different_state_pairs=sum(x['different_state_pairs'] for x in windows),receipts=receipt));clock('Validation checkpoint PASS')
if __name__=='__main__':globals()[sys.argv[1]]()
