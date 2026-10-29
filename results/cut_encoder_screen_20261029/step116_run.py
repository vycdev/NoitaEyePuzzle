import os,sys,json,time,datetime,hashlib,collections,statistics,math,subprocess,importlib.util
from pathlib import Path
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent;G=O/'generated';sys.path.insert(0,str(R/'scripts'));sys.path.insert(0,str(R/'results/marathon9_20261029'))
import marathon8b_card_20261029 as C
import marathon9_validate as V
from scipy.stats import mannwhitneyu
IDS=['CH9','PS','TA','RB','BX']; start=datetime.datetime.fromisoformat('2026-10-29T13:50:48+00:00');mono=time.monotonic();anchor=datetime.datetime.now(datetime.timezone.utc)
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);n=max((now-start).total_seconds(),(anchor-start).total_seconds()+time.monotonic()-mono);assert n<10800; q={'stage':stage,'utc':now.isoformat(),'charged_seconds':n};print(q,flush=True)
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
def save(n,x):(O/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def rows(p):return [json.loads(x) for x in Path(p).open()]
def pin(p):
 p=Path(p);b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def balanced(base,n):
 en=[];fi=[]
 while min(len(en),len(fi))<n//2:
  q=en if base%9<3 else fi
  if len(q)<n//2:q.append(base)
  base+=1
 return [v for z in zip(en,fi) for v in z]
def node(jobs,name):
 (G/(name+'_jobs.json')).write_text(json.dumps(jobs));env=C.env();env.update(TMPDIR=str(G),XDG_CACHE_HOME=str(G),PYTHONPYCACHEPREFIX=str(G/'pycache'),NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle')
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'step116_worker.cjs'),str(G/(name+'_jobs.json')),str(G/(name+'.jsonl'))],check=True,env=env,timeout=9000);return rows(G/(name+'.jsonl'))
def onset(S):
 a=b=0
 for i,s in enumerate(S):
  for t in S[i+1:]:
   n=min(len(s),len(t));d=next((k for k in range(n) if s[k]!=t[k]),n)
   if d==0 or d==n:continue
   for k in range(1,min(33,n-d)):
    if s[d+k]==t[d+k]:b+=1;a+=k<=8
 return b,(a/b if b else None)
def score(z):
 p=z['packet'];s=C.score(p)[0];s2,e=onset(p['S']);assert s2==p['values']['S2'];s.update(id=p['id'],trial=p['trial'],language=p['language'],book=p['book'],S2=s2,E8=e,C6=z['C6']);return s
def physical(z):
 p=z['packet'];assert all(V.physical_decode(z['key'],b)[0]==pt for b,pt in zip(p['S'],z['plaintext']));assert V.s2(p['S'])==p['values']
def audit(z,s):
 S=z['packet']['S'];a=V.scalar_audit(S);assert abs(a['b']-s['b'])<1e-9
 counts=[collections.Counter(x[o:]) for x,o in zip(S,C.OPEN)];N=sum(map(sum,[x.values() for x in counts]));pool=sum(counts,collections.Counter());cross=sum(pool[x]**2 for x in range(83))-sum(sum(c[x]**2 for x in range(83)) for c in counts);n2=N*N-sum(sum(c.values())**2 for c in counts);c6=(83*cross-n2)/N
 assert abs(c6-s['C6'])<1e-9,(c6,s['C6']);assert onset(S)==(s['S2'],s['E8'])
def summary(ss):
 card=C.summarize(ss);fail=card['failed'][:]; vals={}
 for k,eye in [('S2',66),('E8',15/66),('C6',32.5091324)]:
  v=sorted(s[k] for s in ss if s[k] is not None);lo=v[3] if len(v)==128 else None;hi=v[124] if len(v)==128 else None;vals[k]={'median':statistics.median(v) if v else None,'central95':[lo,hi],'inside':lo<=eye<=hi if lo is not None else False,'defined':len(v)}
 if not vals['S2']['inside']:fail.append('S2')
 corner=lambda s:s['b']>=C.SCALARS['b'] and s['S2']<=66
 triple=lambda s:corner(s) and s['C6']>=32.5091324
 counts={'corner':sum(map(corner,ss)),'triple':sum(map(triple,ss)),'onset_corner':sum(triple(s) and s['E8'] is not None and s['E8']<=15/66 for s in ss)}
 joint=not fail and card['pass'] is True;lead=joint and counts['corner']>=6 and counts['triple']>=4
 passed=sum(x['pass'] is True for x in card['scalars'].values())+sum(x['pass'] is True for x in card['structure'].values())+vals['S2']['inside']
 return {'card':card,'values':vals,'failed':fail,'joint':joint,'reading':('LATE SCREEN LEAD' if vals['E8']['inside'] else 'SCREEN LEAD') if lead else ('PARTIAL' if passed else 'NONE'),**counts,'strata':{lang:{'n':len(q),'corner':sum(map(corner,q)),'triple':sum(map(triple,q)),'onset_corner':sum(triple(s) and s['E8'] is not None and s['E8']<=15/66 for s in q),'medians':{k:statistics.median(v) if (v:=[s[k] for s in q if s[k] is not None]) else None for k in ['b','S2','C6','E8']}} for lang in ['en','fi'] if (q:=[s for s in ss if s['language']==lang])}}
def main():
 clock('before freeze and replay');hist=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon9_20261029');p=json.loads((hist/'PROTOCOL.json').read_text());pins=[]
 for x in p['pins']:
  f=Path(x['path']);f=f if f.is_absolute() else Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')/f
  z=pin(f);assert z['sha256']==x['sha256'] and z['bytes']==x['bytes'],str(f);pins.append(z)
 manifest=json.loads((hist/'GENERATED_MANIFEST.json').read_text());file=hist/'generated/pilot_packets.jsonl';item=next(x for x in manifest['files'] if x['path'].endswith('/pilot_packets.jsonl'));assert pin(file)['sha256']==item['sha256'] and file.stat().st_size==item['bytes']
 ref=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/finite_m_card_s2_20261029/generated');lines=file.read_text().splitlines();selected=[]
 for id in IDS:selected.extend([line for line in lines if json.loads(line)['id']==id][:4])
 assert len(selected)==20
 freeze={'start_utc':start.isoformat(),'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'namespace':116000000,'pilot_base':116010000,'main_base':116100000,'arms':IDS,'historical_protocol':pin(hist/'PROTOCOL.json'),'historical_pilot':pin(file),'historical_pins':pins,'own_code':[pin(O/'step116_run.py'),pin(O/'step116_worker.cjs')],'source_and_key_priors':'unchanged historical protocol and worker; common source trials across arms, balanced EN/FI using trial mod 9, all nine books; historical key RNG formula unchanged','pilot_gate':'all six structure hits >=4/32 OR two-sided asymptotic continuity-corrected MW p*35<.05 for any of six scalars/S2 against first32 m16 pilot','main':'128 per passing arm; ranks 4/125; each structure >=13 and zero triangle failures for hits; exact b/S2 corner, exact C6 triple, onset triple and E8<=15/66; joint plus corner>=6 and triple>=4 for lead','limits':'3h awake including delivery; one worker, no Eye data, no retuning'}
 save('FREEZE.json',freeze);clock('freeze complete; before replay')
 jobs=[{k:q[k] for k in ['id','trial','stage']} for q in map(json.loads,selected)];out=node(jobs,'historical_replay');replays={}
 for id in IDS:
  pairs=[(old,z) for old,z in zip(selected,out) if z['packet']['id']==id];ok=True;reason=[]
  for old,z in pairs:
   try:assert z['serialized']==old;physical(z)
   except Exception as e:ok=False;reason.append(str(e))
  replays[id]={'n':len(pairs),'byte_exact_and_physical':ok,'error':reason}
 save('REPLAY.json',replays);eligible=[i for i in IDS if replays[i]['byte_exact_and_physical']];clock('replay complete; before pilot')
 jobs=[dict(id=i,trial=t,stage='pilot116') for t in balanced(116010000,32) for i in eligible];out=node(jobs,'pilot') if jobs else [];ss=[score(z) for z in out]
 oldp=[x for x in rows(ref/'pilot_packets.jsonl') if x['law']=='m16'][:32];olds=[x for x in rows(ref/'pilot_scores.jsonl') if x['law']=='m16'][:32];assert len(oldp)==len(olds)==32
 pilot={}
 for id in eligible:
  zs=[z for z in out if z['packet']['id']==id];q=[s for s in ss if s['id']==id];hits={k:sum(s['hits'][k] is True for s in q) for k in C.THRESHOLDS};tests={}
  for k in list(C.SCALARS)+['S2']:
   a=[s[k] for s in q];b=[s[k] for s in olds] if k!='S2' else [p['values']['S2'] for p in oldp];u=mannwhitneyu(a,b,alternative='two-sided',method='asymptotic',use_continuity=True);tests[k]={'U':float(u.statistic),'p':float(u.pvalue),'adjusted':min(1.,35*float(u.pvalue))}
  valid=all(z['packet']['doubles']==0 and z['packet']['roundtrip_characters']==1027 for z in zs);power=min(hits.values())>=4 or min(x['adjusted'] for x in tests.values())<.05
  pilot[id]={'n':len(q),'valid':valid,'structure_hits':hits,'tests':tests,'pass':valid and power}
 for z,s in list(zip(out,ss))[:16]:physical(z);audit(z,s)
 save('PILOT.json',pilot);clock('pilot and 16 direct checks complete')
 passing=[i for i in eligible if pilot[i]['pass']];save('RUNTIME.json',{'pilot_completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'passing':passing,'pilot_packets':len(out),'remaining_main_allocation':128*len(passing),'main_budget_seconds':10800-(datetime.datetime.now(datetime.timezone.utc)-start).total_seconds()-900,'basis':'conservative 900 seconds reserved for validation and delivery; historical 768 scored main packets in about 331 seconds; abort on cap'})
 results={i:{'reading':'INCOMPLETE','reason':'replay failed'} for i in IDS if i not in eligible};results.update({i:{'reading':'STOPPED','reason':'binding pilot failed'} for i in eligible if i not in passing})
 if passing:
  clock('before main');jobs=[dict(id=i,trial=t,stage='main116') for t in balanced(116100000,128) for i in passing];out=node(jobs,'main');ss=[]
  for j,z in enumerate(out):
   ss.append(score(z))
   if (j+1)%128==0:clock('main scoring '+str(j+1))
  for id in passing:
   q=[s for s in ss if s['id']==id];results[id]=summary(q)
  (G/'main_scores.jsonl').write_text(''.join(json.dumps(s)+'\n' for s in ss));save('MAIN.json',results);clock('main complete before validation')
  chosen=[z for id in passing for z in [x for x in out if x['packet']['id']==id][:4]]
  for z in chosen:physical(z);audit(z,next(s for s in ss if (s['id'],s['trial'])==(z['packet']['id'],z['packet']['trial'])))
  replay=node([{k:z['packet'][k] for k in ['id','trial','stage']} for z in chosen],'main_replay');assert all(a['serialized']==b['serialized'] for a,b in zip(chosen,replay));save('VALIDATION.json',{'main_physical_and_direct':len(chosen),'main_seed_replays':len(replay),'pilot_direct':min(16,len(out)),'byte_exact':True,'tolerance':1e-9});clock('validation complete')
 else:save('MAIN.json',results)
 files=[pin(f) for f in G.iterdir() if f.is_file()];save('GENERATED_MANIFEST.json',{'files':files,'total_bytes':sum(x['bytes'] for x in files)});clock('manifest complete')
if __name__=='__main__':main()
