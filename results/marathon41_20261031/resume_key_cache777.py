print('777_RESUME_KEY_CACHE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from campaign777 import *
def prefix_hash(p,n):
 h=hashlib.sha256()
 with p.open('rb')as f:
  while n:
   b=f.read(min(n,1048576));assert b;h.update(b);n-=len(b)
 return h.hexdigest()
def main():
 clock('key_cache_resume_before');assert not(D/'MAIN_TIMING.json').exists(),'not a recovery path for a completed cohort';native();a=read(D/'MAIN_ALLOCATION.json');n=a['n'];arms=a['cells']+a['refs'];nulln={c:a['nulln']for c in a['cells']};folder=G/'main';rr=list(rows(folder/'rows.jsonl'));counts=collections.Counter(r['id']for r in rr);partial=counts[arms[0]];assert partial<n and all(counts[x]==partial for x in arms);validate(rr,dict(counts),'main');langs=collections.Counter(r['language']for r in rr if r['id']==arms[0]);nulls=collections.Counter((r['id'].removesuffix('_NULL'),r['language'])for r in rr if r['control']);drops=read(D/'MAIN_DROPS.json')['drops']if(D/'MAIN_DROPS.json').exists()else[];i=max([n+64,*[r['index']+1 for r in rr],*[x['index']+1 for x in drops]]);base=777700000
 pins={p.name:dict(bytes=p.stat().st_size,sha256=sha(p))for p in [folder/'rows.jsonl',folder/'packets.jsonl',folder/'sources.jsonl']};r=read(D/'REPAIRS.json');r['no_value_repairs']+=1;assert r['no_value_repairs']<=4;r['events'].append(dict(kind='post_stage5_no_value',number=r['no_value_repairs'],description='Fixed candidate-key cache exhausted before equal-language accepted quotas because source rejections were uneven. Extend deterministic candidate sequence; preserve every accepted packet/source/row byte. No rule, generator, key law, seed sequence, measurement or output value changes.',accepted_prefix=partial,next_index=i));save('REPAIRS.json',r);st=state();st['no_value_repairs']=r['no_value_repairs'];st['complete']=False;seal(st);secs=collections.Counter();kk={};accepted=partial
 with(folder/'packets.jsonl').open('a')as pf,(folder/'rows.jsonl').open('a')as rf,(folder/'sources.jsonl').open('a')as sf:
  while accepted<n:
   assert(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()<12900
   lang='en'if i%2==0 else'fi'
   if langs[lang]>=n//2:i+=1;continue
   t=base+i
   if t not in kk:kk.update(keys([dict(trial=base+j,index=j,A=len(S.book_for(j)['alphabet']))for j in range(i,i+128)],folder/('extra_keys_'+str(i))))
   sources,why=prepare_sources(t,i,arms,secs);packets=[];records=[];newnulls=[]
   if why is None:
    try:
     for arm in arms:
      s=sources['BACK3'if arm in BUILT else arm.split('_')[-1]];k=make_key(arm,kk[t]['keys']['R_6_3'],t)if arm in BUILT else kk[t]['keys']['R_6_3'if arm=='R_6_3_W2'else'K0'];q=packet_for(s,k,arm,'main');v=measured(q);rowcheck(v,'main');packets.append(q);records.append(v)
      if nulls[arm,lang]<nulln.get(arm,0)//2:
       qn=B.null_packet(q);qn.update(settling=q['settling'],back=q['back'])
       if arm in BUILT:qn['fair_plan_hash']=q['fair_plan_hash']
       vn=measured(qn);rowcheck(vn,'main');packets.append(qn);records.append(vn);newnulls.append((arm,lang))
    except AssertionError as e:
     if len(e.args)==1 and isinstance(e.args[0],tuple)and len(e.args[0])==2 and e.args[0][1]==-2:why=dict(kind='no_value_null',detail=str(e))
     else:raise
   if why is not None:drops.append(dict(trial=t,index=i,why=why,all_cells=True,attempted_packets=[dict(id=q['id'],hash=digest(q))for q in packets],all_sources_checked_before_cipher=True));save('MAIN_DROPS.json',dict(drops=drops));i+=1;continue
   for s in sources.values():sf.write(canon(s)+'\n')
   for q,v in zip(packets,records):pf.write(canon(q)+'\n');rf.write(canon(v)+'\n');counts[v['id']]+=1
   for key in newnulls:nulls[key]+=1
   accepted+=1;langs[lang]+=1;i+=1
   if accepted%16==0:pf.flush();rf.flush();sf.flush();clock('main_cache_resume_progress',accepted=accepted,counts=dict(counts),drops=len(drops))
 for name,pin in pins.items():assert prefix_hash(folder/name,pin['bytes'])==pin['sha256']
 expected={x:n for x in arms};expected.update({x+'_NULL':nn for x,nn in nulln.items()});rs=list(rows(folder/'rows.jsonl'));validate(rs,expected,'main');z=tables(rs,expected,'main');save('MAIN_TABLES.json',z);oldclock=next(x for x in reversed(list(rows(D/'CLOCK.jsonl')))if x['stage']=='main_before');elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()-oldclock['awake_seconds'];save('MAIN_TIMING.json',dict(n=n,arms=arms,nulln=nulln,expected=expected,actual=dict(counts),seconds=elapsed,components='PREFIX_COMPONENT_TIMERS_NOT_RECOVERABLE_AFTER_NO_VALUE_CONTROLLER_EXIT; initial measured forecast preserved in MAIN_ALLOCATION',resume_source_seconds=dict(secs),drops=drops,drop_fraction=len(drops)/(n+len(drops)),incomplete_from_drop=len(drops)/(n+len(drops))>.01,balanced=dict(langs),attempted=i));st=state();st['complete']=n>=2048 and len(drops)/(n+len(drops))<=.01;st['killed']=False;seal(st);labels={c:finalizer(z,c)for c in a['cells']};save('VERDICT.json',dict(cells=labels,ledger_hash=sha(D/'CONTROL_LEDGER.json'),primitives={c:primitives(z,c)for c in a['cells']},scoreboard_for_lead_review_only=True));(D/'MAIN_TABLES.md').write_text(renderer(z,labels));save('MAIN_STATUS.json',dict(status='COMPLETE'if st['complete']else'INCOMPLETE',n=n));save('KEY_CACHE_VALUE_PRESERVATION.json',dict(passed=True,all_prefix_bytes_unchanged=True,prefix=pins,extra_candidates_continue_same_sequence=True,changed_scientific_values=0));checkpoint('stage6',labels=labels,n=n,no_value_cache_fix=True)
if __name__=='__main__':main()
