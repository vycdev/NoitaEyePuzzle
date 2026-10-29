from step136_run import *
from collections import Counter

def profile(qs):
 lag=[0]*64;opp=[0]*64; attempts=[];cross=[];occ=0;total=0;checks=0
 for q in qs:
  o=O.recount(q['S']);lag=[a+b for a,b in zip(lag,o['lag_counts'])];opp=[a+b for a,b in zip(opp,o['opportunities'])];k=q['key'];K=k['core'];attempts+=k['attempts'];cross+=k['crosses']
  for pt,ct in zip(q['pt'],q['S']):
   for t,(a,c) in enumerate(zip(pt,ct)):
    total+=1
    if k['read'][a] in K:
     occ+=1;i=K.index(k['read'][a]);assert c==k['deck'][K[(i+t)%4]];checks+=1
 return dict(lag_counts=lag,opportunities=opp,core_reader_occurrences=occ,characters=total,core_reader_fraction=occ/total,clock_predictions_verified=checks,proposals=sum(attempts),rejected=sum(attempts)-len(attempts),rejection_fraction=(sum(attempts)-len(attempts))/sum(attempts),accepted_cross_mean=statistics.mean(cross))
def dist(values,target):
 a=sorted(x for x in values if x is not None)
 if len(a)!=64:return dict(missing=64-len(a),inside=None)
 return dict(ranks=[2,63],interval=[a[1],a[62]],inside=a[1]<=target<=a[62])
def main():
 p=read(P/'PILOT.json');assert p['feasible'];arms=['C0']+[c for c in ['C1','C2'] if p['tests'][c]['advance']];assert len(arms)>1
 qs=generate('main',64,arms,136020000);clock('main scoring start');by={c:[q for q in qs if q['id']==c] for c in arms};out={};audit=[]
 for t in {q['trial'] for q in qs}:
  group=[q for q in qs if q['trial']==t];assert len(group)==len(arms) and len({q['source_hash'] for q in group})==1 and len({json.dumps([q['key'][k] for k in ['read','regionF','regionN','deck']]) for q in group})==1
 for c,a in by.items():
  s=[score(q) for q in a];z=summarize(a);z['S2_containment']=dist([x['S2'] for x in s],66);z['E8_containment']=dist([x['E8'] for x in s],15/66);z['C6_median']=statistics.median(x['C6'] for x in s);z['profile']=profile(a);z['per_language']={lang:summarize([q for q in a if q['language']==lang]) for lang in ['en','fi']};z['provisional']=bool(z['card']['pass'] and z['S2_containment']['inside'] and z['card']['doubles']==0 and z['corner']>=3 and z['triple']>=3 and z['onset']>=3);out[c]=z
  for q in a[:8]:
   assert V.decode(q)==q['pt'];v=V.measure(q,OPEN);s0=score(q);err=max(abs(v[k]-s0[k]) for k in v if v[k] is not None);assert err<1e-9; audit.append(dict(id=c,trial=q['trial'],max_error=err))
 save('MAIN.json',dict(status='COMPLETE',cells=out,paired_source_layout=True,independent_audit=audit));clock('main scored and verified checkpoint')
 # First eight generation-order packets per passing core, independent of score.
 jobs=[dict(packet=q,trial=136030000+i) for i,q in enumerate(q for c in arms if c!='C0' for q in by[c][:8])];src=G/'null_jobs.json';dst=G/'null_packets.jsonl';src.write_text(json.dumps(jobs)+'\n');elapsed=clock('null start');env=dict(os.environ,NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',TMPDIR=str(G),XDG_CACHE_HOME=str(G));
 with (G/'null.log').open('w') as f:subprocess.run(['nice','-n','10','node','--single-threaded','--v8-pool-size=1',str(P/'step136_null.cjs'),'null',str(src),str(dst),str(time.time()+CAP-elapsed-1200)],env=env,stdout=f,stderr=f,check=True,timeout=CAP-elapsed-1200)
 null=rows(dst);audit=[]
 for job,n in zip(jobs,null):
  q=job['packet'];assert all(Counter(x)==Counter(y) for x,y in zip(q['S'],n['S']));assert all(V.lcp(q['S'][i],q['S'][j])==V.lcp(n['S'][i],n['S'][j]) for i in range(9) for j in range(i+1,9));assert all(x!=y for a in n['S'] for x,y in zip(a,a[1:]));
  for h in q['H']:
   for i,start in [(h['i'],h['start']),(h['j'],h['other_start'])]:assert q['S'][i][start:start+h['length']]==n['S'][i][start:start+h['length']]
  audit.append(dict(id=n['id'],trial=n['parent_trial'],changed=n['changed'],frozen=n['frozen_positions'],rejections=sum(n['rejections']),S2=O.recount(n['S'])['S2']))
 save('NULLS.json',dict(status='COMPLETE',interpretation='Structure-preserving diagnostics, not exchangeable family evidence.',histograms_openings_doubles_and_original_endpoints='PASS',packets=audit));clock('null checkpoint')
if __name__=='__main__':main()
