from common import *
import shape, onset, independent as V, random
from scipy.stats import mannwhitneyu
ARMS=['B1','B2','SP3','D4','MX','P12']

def verify():
 p=read('protocol.json');assert pin(OUT/'protocol.json')['sha256']==(OUT/'protocol.sha256').read_text().strip()
 for x in p['pins']:assert pin(x['path'])==x,x['path']
 return p

def independent_lags(S):
 # Independent vectorized positional comparison, no first-mismatch code import.
 import numpy as np
 counts=np.zeros(64,dtype=int);opp=np.zeros(64,dtype=int)
 for i,a in enumerate(S):
  for b in S[:i]:
   n=min(len(a),len(b));different=np.flatnonzero(np.asarray(a[:n])!=np.asarray(b[:n]))
   if not len(different) or different[0]==0:continue
   d=int(different[0]);positions=d+np.arange(1,65);valid=positions<n
   opp+=valid;counts[valid]+=np.asarray(a)[positions[valid]]==np.asarray(b)[positions[valid]]
 return list(map(int,counts)),list(map(int,opp))

def independent_shape(c,n):
 total=sum(c[:4])
 if not total:return shape.EMPTY
 # Separate expected-count Poisson formula on normalized 66-count table.
 x=[66*v/total for v in c[:4]];w=[n[0]*14/31,*n[1:4]];mu=[66*v/sum(w) for v in w]
 return 2*math.fsum(a*math.log(a/b)-a+b if a else b for a,b in zip(x,mu))

def region(s):return s['shape']<=shape.REGION and s['S2']>0
def corner(s):return s['b']>=110.904 and s['S2']<=66
def triple(s):return corner(s) and s['C6']>=32.5091324
def oc(s):return triple(s) and s['E8'] is not None and s['E8']<=.227

def cell(a):
 C=card();ca=C.summarize(a)
 z=dict(n=len(a),corner=sum(corner(s) for s in a),triple=sum(triple(s) for s in a),onset_corner=sum(oc(s) for s in a),onset_shape=sum(oc(s) and region(s) for s in a),shape_hits=sum(region(s) for s in a),card=ca,
        S2=dist([s['S2'] for s in a],66),C6=dist([s['C6'] for s in a],32.5091324),b=dist([s['b'] for s in a],110.9041095890411),E8=dist([s['E8'] for s in a],.227),shape=dist([s['shape'] for s in a],shape.EYE['shape']),R_early=dist([s['R_early'] for s in a],shape.EYE['R_early']),R_flat=dist([s['R_flat'] for s in a],shape.EYE['R_flat']),
        attempts=sum(s['attempts'] for s in a),rejections={k:sum(s['rejections'][k] for s in a) for k in ['opening_tree','doubles']},guards=sum(s['guards'] for s in a),bins=[sum(s['bins'][k] for s in a) for k in range(5)],bin_opportunities=[sum(sum(s['opportunities'][lo:hi]) for s in a) for lo,hi in [(0,4),(4,8),(8,16),(16,32),(32,64)]])
 z['bin_rates']=[c/n if n else None for c,n in zip(z['bins'],z['bin_opportunities'])]
 z['structure_pass']=all(x['pass'] is True for x in ca['structure'].values()) and ca['doubles']==0
 z['JOINT']=ca['pass'] and z['S2']['inside']
 z['conditioning_reject_rate']=z['rejections']['opening_tree']/z['attempts']
 z['shape']['eye_lower_addone']=(1+sum(s['shape']<=shape.EYE['shape'] for s in a))/(len(a)+1)
 return z

def add_strata(a,z):
 z['per_language']={l:cell([s for s in a if s['language']==l]) for l in ['en','fi']}
 return z

def stage1():
 verify();clock('Stage1 before complete saved score checks')
 old=ROOT/'results/tc_late_onset_20261029';manifest=json.loads((old/'GENERATED_MANIFEST.json').read_text())
 receipts=[];results={};all_scores=[];C=card();maxerr=0.;checked=0
 for stage,arms in [('confirm',['TB3','TB6']),('pilot',['T0'])]:
  for name in [stage+'_packets.jsonl',stage+'_scores.jsonl']:
   x=pin(old/'generated'/name);expected=next(v for v in manifest['files'] if Path(v['path']).name==name);assert x==expected;receipts.append(x)
  packets=rows(old/'generated'/(stage+'_packets.jsonl'));scores={(s['id'],s['trial']):s for s in rows(old/'generated'/(stage+'_scores.jsonl'))}
  for arm in arms:
   selected=[q for q in packets if q['id']==arm];assert len(selected)==(256 if stage=='confirm' else 32)
   zs=[]
   for q in selected:
    ref=scores[q['id'],q['trial']];o=onset.recount(q['S']);lag,opp=independent_lags(q['S'])
    assert lag==o['lag_counts']==ref['lag_counts'];assert opp==o['opportunities']==ref['opportunities']
    for k in ['S2','E8','P8','median_onset','pairs_with_returns','bins']:assert o[k]==ref[k],k
    ca=C.score(q)[0]
    for k,v in ca.items():
     if isinstance(v,float):err=abs(v-ref[k]);maxerr=max(maxerr,err);assert err<1e-9,(arm,k,err)
     else:assert v==ref[k],(arm,k)
    sh=shape.from_lags(lag,opp);err=abs(independent_shape(sh['counts'],sh['opportunities'])-sh['shape']);assert err<1e-9;maxerr=max(maxerr,err)
    z={**ref,**{k:sh[k] for k in ['shape','R_early','R_flat']}};zs.append(z);all_scores.append(z);checked+=1
    if checked%64==0:clock('Stage1 saved scoring checkpoint '+str(checked))
   results[arm]=add_strata(zs,cell(zs))
 dst=GEN/'saved_shape_scores.jsonl';dst.write_text(''.join(json.dumps(s)+'\n' for s in all_scores))
 save('SAVED_CHECKS.json',dict(status='PASS',all_complete_before_fresh=True,packets=checked,all64lags_and_opportunities=True,all_card_fields=True,max_error=maxerr,authenticated=receipts,cells=results,score_file=pin(dst),hand_fixture=pin(OUT/'HAND_FIXTURE.json')))
 save('STAGE1_SEAL.json',dict(sealed_utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(OUT/'SAVED_CHECKS.json'),pin(dst),pin(OUT/'protocol.json'),pin(OUT/'HAND_FIXTURE.json')]))
 clock('Stage1 complete saved checks sealed checkpoint')

def commitment():
 # Code/source bytes sealed after saved checks, before any new packet.
 stage1=read('STAGE1_SEAL.json')
 for x in stage1['files']:assert pin(x['path'])==x
 p=verify();files=[pin(OUT/n) for n in ['common.py','run.py','shape.py','onset.py','independent.py','worker.cjs']]
 for x in p['source']['books']:
  actual=pin(L1/x['path']);assert actual['sha256']==x['sha256'];files.append(actual)
 save('IMPLEMENTATION_COMMITMENT.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_new_draws=True,stage1_seal=pin(OUT/'STAGE1_SEAL.json'),files=files))

def check_commitment():
 for x in read('IMPLEMENTATION_COMMITMENT.json')['files']:assert pin(x['path'])==x

def generate(stage,base,arms,n):
 clock(stage+' before generation');jobs=[dict(id=a,trial=t,m=16,level=3,c=.015673386,stage=stage) for t in balanced(base,n) for a in arms]
 src=GEN/(stage+'_jobs.json');dst=GEN/(stage+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n');remaining=12600-clock(stage+' before worker')-900
 node('worker.cjs',[src,dst,time.time()+remaining],stage+'.log',remaining);clock(stage+' generated checkpoint');return rows(dst)

def score(stage,packets):
 clock(stage+' before scoring');C=card();out=[]
 with (GEN/(stage+'_scores.jsonl')).open('x') as f:
  for i,q in enumerate(packets):
   s=C.score(q)[0];o=onset.recount(q['S']);assert o['S2']==q['values']['S2'];sh=shape.from_lags(o['lag_counts'],o['opportunities'])
   s.update({k:q[k] for k in ['id','trial','book','language']});s.update({k:o[k] for k in ['S2','E8','P8','median_onset','pairs_with_returns','lag_counts','opportunities','bins']});s.update({k:sh[k] for k in ['shape','R_early','R_flat']})
   s.update(C6=q['values']['C6'],attempts=q['structural_attempts'],rejections=q['rejections'],guards=sum(x['guards'] for x in q['trace']))
   out.append(s);f.write(json.dumps(s)+'\n')
   if(i+1)%32==0:clock(stage+' score checkpoint '+str(i+1))
 clock(stage+' scored checkpoint');return out

def pilot():
 verify();assert read('SAVED_CHECKS.json')['status']=='PASS';clock('Stage2 before binding pilot');commitment();check_commitment()
 ss=score('pilot',generate('pilot',140020000,ARMS,32));baseline=[s['shape'] for s in rows(GEN/'saved_shape_scores.jsonl') if s['id']=='TB3'];assert len(baseline)==256
 out={a:add_strata([s for s in ss if s['id']==a],cell([s for s in ss if s['id']==a])) for a in ARMS};tests={};passed=[]
 for a in ARMS:
  r=mannwhitneyu([s['shape'] for s in ss if s['id']==a],baseline,alternative='less',method='asymptotic',use_continuity=True)
  t=dict(U=float(r.statistic),p=float(r.pvalue),shape_pass=bool(r.pvalue<.01),structure_pass=out[a]['structure_pass']);t['pass']=t['shape_pass'] and t['structure_pass'];tests[a]=t
  if t['pass']:passed.append(a)
 save('PILOT.json',dict(cells=out,tests=tests,passed=passed,baseline=read('SAVED_CHECKS.json')['cells']['TB3']['shape'],reading='ADVANCE' if passed else 'SHAPE PARTIAL structure lost' if any(t['shape_pass'] for t in tests.values()) else 'SHAPE OBSTRUCTION; no knob moves the shape'))
 clock('Stage2 binding pilot checkpoint '+str(passed))

def screen():
 verify();check_commitment();clock('Stage3 before screen');arms=read('PILOT.json')['passed']
 if not arms:save('SCREEN.json',dict(status='NOT_RUN binding pilot stop',cells={},selected=[]));clock('Stage3 skipped checkpoint');return
 ss=score('screen',generate('screen',140100000,arms,128));out={a:add_strata([s for s in ss if s['id']==a],cell([s for s in ss if s['id']==a])) for a in arms}
 selected=sorted(arms,key=lambda a:(-out[a]['onset_shape'],-out[a]['onset_corner'],-out[a]['triple'],-out[a]['corner'],ARMS.index(a)))[:2]
 save('SCREEN.json',dict(status='COMPLETE',cells=out,selected=selected));clock('Stage3 screen checkpoint '+str(selected))

def confirm():
 verify();check_commitment();clock('Stage4 before confirmation');arms=read('SCREEN.json')['selected'];out={}
 if arms:
  ss=score('confirm',generate('confirm',140200000,arms,256))
  for a in arms:
   xs=[s for s in ss if s['id']==a];z=add_strata(xs,cell(xs));z['reading']='SHAPE LEAD' if z['onset_shape']>=5 and z['JOINT'] and z['structure_pass'] else 'SHAPE PARTIAL';out[a]=z
 overall='SHAPE LEAD' if any(z['reading']=='SHAPE LEAD' for z in out.values()) else 'SHAPE PARTIAL' if out else read('PILOT.json')['reading']
 save('CONFIRM.json',dict(status='COMPLETE' if arms else 'NOT_RUN binding pilot stop',cells=out,reading=overall));clock('Stage4 confirmation checkpoint '+overall)

def validate():
 verify();check_commitment();clock('Stage5 before independent validation');rng=random.Random(140290001);receipts=[];n=0;maxerr=0.;replay=[];replay_src=[]
 for stage in ['pilot','screen','confirm']:
  path=GEN/(stage+'_packets.jsonl')
  if not path.exists():continue
  qs=rows(path);n+=len(qs);ss={(s['id'],s['trial']):s for s in rows(GEN/(stage+'_scores.jsonl'))}
  for q in qs:
   assert list(map(len,q['S']))==LENGTHS;assert all(0<=x<83 for a in q['S'] for x in a)
   assert all(x!=y for a in q['S'] for x,y in zip(a,a[1:]));assert [V.lcp(q['S'][i],q['S'][j]) for i in range(9) for j in range(i+1,9)]==read('protocol.json')['framing']['prefix']
  for a in sorted({q['id'] for q in qs}):
   for q in rng.sample([q for q in qs if q['id']==a],16 if stage=='confirm' else 4):
    assert V.decode(q)==q['pt'];v=V.measure(q,OPEN);s=ss[q['id'],q['trial']];err=max(abs(v[k]-s[k]) for k in v if v[k] is not None);assert err<=1e-9;maxerr=max(maxerr,err)
    lag,opp=independent_lags(q['S']);assert lag==s['lag_counts'] and opp==s['opportunities'];sh=shape.from_lags(lag,opp);err=abs(independent_shape(sh['counts'],sh['opportunities'])-s['shape']);assert err<1e-9;maxerr=max(maxerr,err)
    receipts.append(dict(stage=stage,id=a,trial=q['trial'],decode=True,shape_error=err));
  if stage=='pilot':replay_src=rng.sample(qs,16)
 src=GEN/'validation_replay_jobs.json';dst=GEN/'validation_replay_packets.jsonl';src.write_text(json.dumps([{k:q[k] for k in ['id','trial','m','level','c','stage']} for q in replay_src]))
 node('worker.cjs',[src,dst,time.time()+300],'validation_replay.log',300)
 for a,b in zip(replay_src,rows(dst)):assert a==b;replay.append(dict(id=a['id'],trial=a['trial'],complete_packet_exact=True))
 save('VALIDATION.json',dict(status='PASS',packets=n,every_packet_roundtrip_characters=1027*n,all_length_range_tree_double_checks=True,independent_rescores=len(receipts),max_error=maxerr,receipts=receipts,seed_replays=replay))
 clock('Stage5 validation checkpoint PASS')

if __name__=='__main__':globals()[sys.argv[1]]()
