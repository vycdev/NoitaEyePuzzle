import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import json,sys,time,datetime,itertools,hashlib,subprocess,math
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent; R=P.parent.parent; G=P/'generated'; START=time.monotonic(); ORIGINAL_START=datetime.datetime.fromisoformat('2026-10-30T08:45:37+00:00'); NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']; SELECT=['full']+NAMES+['pair_E1_W1','pair_E4_E5']; BINS=[(1,4),(5,8),(9,16),(17,32),(33,64)]
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(p):return json.loads(p.read_text())
def clock(s):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':s,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_awake':time.monotonic()-START})+'\n')
def okpair(i,j,sel):
 if sel in NAMES:return NAMES.index(sel) not in (i,j)
 if sel=='pair_E1_W1':return (i,j)!=(0,1)
 if sel=='pair_E4_E5':return (i,j)!=(6,8)
 return True
def literal(S):
 rows=[]
 for i,j in itertools.combinations(range(9),2):
  a,b=S[i],S[j]; m=min(len(a),len(b));d=0
  while d<m and a[d]==b[d]:d+=1
  h=[0]*64;n=[0]*64
  if 0<d<m:
   for k in range(1,65):
    if d+k<m:n[k-1]=1;h[k-1]=int(a[d+k]==b[d+k])
  rows.append({'i':i,'j':j,'h':h,'n':n})
 return rows
def vector(S):
 rows=[]
 for i,j in itertools.combinations(range(9),2):
  a=np.asarray(S[i]);b=np.asarray(S[j]);m=min(len(a),len(b));diff=np.flatnonzero(a[:m]!=b[:m]);h=np.zeros(64,dtype=int);n=h.copy()
  if len(diff) and diff[0]>0:
   d=int(diff[0]);length=min(64,m-d-1);n[:length]=1;h[:length]=(a[d+1:d+1+length]==b[d+1:d+1+length])
  rows.append({'i':i,'j':j,'h':h.tolist(),'n':n.tolist()})
 return rows
def summarize(rows):
 out={}
 for s in SELECT:
  rr=[r for r in rows if okpair(r['i'],r['j'],s)];h=np.sum([r['h'] for r in rr],axis=0).astype(int);n=np.sum([r['n'] for r in rr],axis=0).astype(int);hb=[int(sum(h[a-1:b])) for a,b in BINS];nb=[int(sum(n[a-1:b])) for a,b in BINS];s2=int(sum(h[:32]));out[s]={'h':h.tolist(),'n':n.tolist(),'S2':s2,'E8':float(sum(h[:8])/s2) if s2 else None,'bins':[{'h':x,'n':y,'rate':x/y if y else None} for x,y in zip(hb,nb)]}
 losses=[out['full']['S2']-out[s]['S2'] for s in NAMES];mx=max(losses);out['ranks']={'losses':losses,'max':mx,'winners':[NAMES[i] for i,v in enumerate(losses) if v==mx], 'ranks':[1+sum(x>v for x in losses) for v in losses]}
 return out
def physical(key,seq,decode,lf):
 D=key['deck'][:];history=[];last=-1;out=[];read=key['read'];A=len(read)
 for v in seq:
  shift=sum(history);sites=[read[(shift-a)%A] if lf else read[a] for a in range(A)];faces=[D[s] for s in sites]
  if last in faces:faces[faces.index(last)]=next(D[i] for i in range(len(D)) if i not in read)
  letter=faces.index(v) if decode else v;face=faces[letter];out.append(letter if decode else face);D=[D[x] for x in key['actions'][letter]];history=(history+[letter])[-3:] if lf else [];last=face
 return out
def jobs(seed,n):
 rng=np.random.default_rng(seed);out=[];seen=set()
 for i in range(n):
  book=int(rng.integers(0,3) if i%2==0 else rng.integers(3,9));t=seed+i
  while t%9!=book or t in seen:t+=1
  seen.add(t);out.append({'trial':t,'allocation_index':i,'book_residue':book})
 return out
def generate(name,arr):
 save(G/(name+'_jobs.json'),arr);env=os.environ.copy();env['NOITA_DATA_ROOT']=str(R);subprocess.run(['node',str(P/'generate604.cjs'),str(G/(name+'_jobs.json')),str(G/(name+'_packets.jsonl'))],check=True,env=env)
def packets(name):return [json.loads(x) for x in (G/(name+'_packets.jsonl')).open()]
def score(pk,verify=True):
 out=[]
 for p in pk:
  assert len(p['packets'])==2 and len(p['pt'])==9
  for z in p['packets']:
   S=z['S'];a=literal(S);b=vector(S);assert a==b
   if verify:
    for pt,c in zip(p['pt'],S):
     lf=z['family']=='LF4-TC6';assert physical(z['key'],pt,False,lf)==c and physical(z['key'],c,True,lf)==pt and all(x!=y for x,y in zip(c,c[1:]))
   out.append({'trial':p['trial'],'language':p['language'],'book':p['book']['id'],'family':z['family'],'pairs':a,'selectors':summarize(a)})
 return out
def controls():
 # All other bodies are unrelated, leaving exactly one eligible pair with a 13-hit run.
 a=[1,2]+list(range(10,80));b=[1,9]+list(range(10,80));S=[a,b]+[[1000+i,2000+i] for i in range(7)]
 x=literal(S);assert x==vector(S);z=summarize(x);assert z['full']['S2']==32 and z['E1']['S2']==0 and z['W1']['S2']==0 and z['pair_E1_W1']['S2']==0
 # A 13-hit window and no other hits; endpoint removal deletes exactly 13.
 b=[1,9]+[a[t] if 12<=t-1<=24 else 5000+t for t in range(2,len(a))];S[1]=b;z=summarize(literal(S));assert z['full']['S2']==13 and z['E1']['S2']==z['W1']['S2']==0
 # Explicit boundaries and pure opportunity loss.
 b=[1,9]+[a[t] if t-1 in (4,5,8,9,32,33,64) else 5000+t for t in range(2,len(a))];S[1]=b;x=literal(S);assert x==vector(S);z=summarize(x);assert [k+1 for k,v in enumerate(x[0]['h']) if v]==[4,5,8,9,32,33,64];assert z['full']['S2']==5
 S[1]=[1,9]+[9999]*68;z=summarize(literal(S));assert z['full']['S2']==0 and z['full']['E8'] is None and z['full']['bins'][0]['n']==4 and z['pair_E1_W1']['bins'][0]['n']==0 and z['pair_E1_W1']['bins'][0]['rate'] is None
 S[1]=[1,9,10];z=summarize(literal(S));assert z['full']['n'][0]==1 and sum(z['full']['n'])==1
 S[1]=a[:];assert sum(literal(S)[0]['n'])==0;S[1]=[99]+a[1:];assert sum(literal(S)[0]['n'])==0
 # Three identical-prefix bodies: pair cut retains the other incident comparisons.
 S=[[1,2,3,4],[1,9,3,4],[1,8,3,4]]+[[100+i] for i in range(6)];z=summarize(literal(S));assert z['full']['S2']==6 and z['pair_E1_W1']['S2']==4 and z['E1']['S2']==2;assert z['ranks']['winners']==NAMES[:3] and z['ranks']['ranks'][:3]==[1,1,1]
 # Archived independently regenerated LF and K0 physical controls, matched by exact seeds.
 base=R/'results/lf4_k0_fresh_replication_20261030/generated';ks=[json.loads(x) for x in (base/'k0_control.jsonl').open()][:2];ls=[json.loads(x) for x in (base/'lf_control.jsonl').open()][:2];trials=sorted(set(x['trial'] for x in ks+ls));generate('archive',[{'trial':t} for t in trials]);reg={x['trial']:x for x in packets('archive')}
 for family,arr in [('K0',ks),('LF4-TC6',ls)]:
  for old in arr:
   p=reg[old['trial']];new=next(x for x in p['packets'] if x['family']==family);assert new['S']==old['S'];score([p])
 # Exercise actual compact export, undefined values, tied ranks, and complete table pipeline.
 toy=[]
 for i in range(128):
  for fam in ('K0','LF4-TC6'):
   pairrows=literal(S);toy.append({'trial':i,'language':'en' if i%2==0 else 'fi','book':1,'family':fam,'pairs':pairrows,'selectors':summarize(pairrows)})
 exported=compact(toy);save(G/'preflight_rows.json',exported);assert expand(load(G/'preflight_rows.json'))==toy
 tab=tables(toy);save(G/'preflight_tables.json',tab);assert load(G/'preflight_tables.json')==tab
 assert tab['placements']['K0']['body_winner_frequencies']['E1']==128
 try: tables([]);raise RuntimeError('missing-main not caught')
 except ValueError:pass
 save(P/'CONTROLS.json',{'status':'PASS','hand_fixtures':'nine bodies, incident contributions, 13-run, pure exposure loss, truncation, identical/no-prefix, 4/5/8/9/32/33/64, zero and ties, pair versus body','archived_trials':trials,'physical':'two archived groups per family regenerated and physically replayed','fixes':['First pilot was excluded and aborted main after preflight omission: ordinary table/export path had not been exercised. Added full table, serialization, rank, undefined and missing-main controls; reran all controls and fresh pilot with new seeds. No first-attempt main summary was examined.']});clock('controls_pass')
def pilot():
 t=time.monotonic();generate('pilot',jobs(604000100,16));rr=score(packets('pilot'));elapsed=time.monotonic()-t
 # Paired whole-group empirical bootstrap under additive 13 hits and .05 rate shifts.
 rng=np.random.default_rng(604009);sim=2000;power={}
 for f in ('K0','LF4-TC6'):
  rows=[r for r in rr if r['family']==f];loss=np.array([r['selectors']['ranks']['losses'][0] for r in rows]);rate=np.array([r['selectors']['full']['bins'][1]['rate'] for r in rows]);draw=rng.integers(0,16,size=(sim,128));baseline=loss[draw].mean(axis=1);ratebase=rate[draw].mean(axis=1)
  # Independent group sampling from the empirical law; normal critical value for fixed mean shift.
  sd=float(np.std(loss,ddof=1));sr=float(np.std(rate,ddof=1));power[f]={'S2':float(np.mean((baseline+13-loss.mean())>1.96*sd/math.sqrt(128))),'rate':float(np.mean((ratebase+.05-rate.mean())>1.96*sr/math.sqrt(128))),'pilot_sd_loss':sd,'pilot_sd_rate':sr}
 fits=2*(elapsed*8+max(20,elapsed))+1200 < 7200-(datetime.datetime.now(datetime.timezone.utc)-ORIGINAL_START).total_seconds();passed=all(v['S2']>=.8 and v['rate']>=.8 for v in power.values());status='PASS' if fits and passed else ('RUNTIME_STOP' if not fits else 'UNPOWERED');save(P/'PILOT.json',{'status':status,'excluded_blocks':16,'power':power,'simulations':sim,'power_method':'independent empirical whole-group sampling, additive mean shift, one-sided comparison to 1.96 standard-error critical bound; pilot SD plugged in','seconds':elapsed,'conservative_double_forecast_plus_reserve':2*(elapsed*8+max(20,elapsed))+1200,'remaining':7200-(datetime.datetime.now(datetime.timezone.utc)-ORIGINAL_START).total_seconds()});clock('pilot_'+status);return status
def quant(v):
 v=[x for x in v if x is not None];return [float(x) for x in np.quantile(v,[.025,.5,.975])] if v else None
def fields(z):return {'S2':z['S2'],'E8':z['E8'],**{f'bin{i+1}_hits':v['h'] for i,v in enumerate(z['bins'])},**{f'bin{i+1}_rate':v['rate'] for i,v in enumerate(z['bins'])}}
def tables(rows):
 if len(rows)!=256:raise ValueError('missing main')
 out={'distributions':{},'paired_K0_minus_LF4':{},'placements':{},'bootstrap':{}};rng=np.random.default_rng(60412345)
 for family in ('K0','LF4-TC6'):
  for lang in ('en','fi','pooled'):
   rr=[r for r in rows if r['family']==family and (lang=='pooled' or r['language']==lang)];assert len(rr)==(128 if lang=='pooled' else 64);key=family+'/'+lang;d={}
   for sel in SELECT:
    vs=[fields(r['selectors'][sel]) for r in rr];full=[fields(r['selectors']['full']) for r in rr];d[sel]={'distribution':{k:quant([v[k] for v in vs]) for k in vs[0]},'cut_minus_full':{k:quant([a[k]-b[k] if a[k] is not None and b[k] is not None else None for a,b in zip(vs,full)]) for k in vs[0]},'exposures':{str(i+1):sorted(set(v['selectors'][sel]['bins'][i]['n'] for v in rr)) for i in range(5)}}
   d['largest_body_loss']=quant([r['selectors']['ranks']['max'] for r in rr]);out['distributions'][key]=d
   if lang=='pooled':
    drop=[66-x for x in [41,39,59,55,59,59,46,56,48]];syn=np.array([r['selectors']['ranks']['losses'] for r in rr]);out['placements'][family]={'body_drop_unadjusted_inclusive_upper':[(1+int(sum(syn[:,i]>=v)))/129 for i,v in enumerate(drop)],'max_drop_observed':27,'max_drop_inclusive_upper':(1+int(sum(np.max(syn,axis=1)>=27)))/129,'simultaneous_95_envelope':'Per-group maximum of nine body losses; 2.5%, 50%, 97.5% quantiles: '+str(quant(np.max(syn,axis=1).tolist())),'body_winner_frequencies':{name:sum(name in r['selectors']['ranks']['winners'] for r in rr) for name in NAMES}}
    published={'full':{'S2':66,'E8':15/66,'bin1_rate':4/144,'bin2_rate':11/144,'bin3_rate':17/288,'bin4_rate':34/576,'bin5_rate':17/1152},'pair_E1_W1':{'S2':48,'E8':11/48,'bin1_rate':3/140,'bin2_rate':8/140,'bin3_rate':12/280,'bin4_rate':25/560,'bin5_rate':16/1120}}
    out['placements'][family]['scalar_inclusive_lower_ranks']={s:{k:(1+sum(fields(r['selectors'][s])[k] is not None and fields(r['selectors'][s])[k]<=v for r in rr))/129 for k,v in vals.items()} for s,vals in published.items()}
 for lang in ('en','fi','pooled'):
  aa={r['trial']:r for r in rows if r['family']=='K0' and (lang=='pooled' or r['language']==lang)};bb={r['trial']:r for r in rows if r['family']=='LF4-TC6' and (lang=='pooled' or r['language']==lang)};assert aa.keys()==bb.keys();ids=sorted(aa);d={};boot={}
  # Stratified by language so pooled resampling retains 64/64 and keeps all selectors and both families together.
  strata=[[i for i,t in enumerate(ids) if aa[t]['language']==l] for l in ('en','fi')];strata=[x for x in strata if x];indices=np.concatenate([rng.choice(x,size=(2000,len(x)),replace=True) for x in strata],axis=1)
  for sel in SELECT:
   va=[fields(aa[t]['selectors'][sel]) for t in ids];vb=[fields(bb[t]['selectors'][sel]) for t in ids];d[sel]={};boot[sel]={}
   for k in va[0]:
    x=[a[k]-b[k] if a[k] is not None and b[k] is not None else None for a,b in zip(va,vb)];d[sel][k]=quant(x)
    if all(v is not None for v in x):v=np.array(x);boot[sel][k]={'mean':float(v.mean()),'paired_block_mean_ci95':quant(v[indices].mean(axis=1).tolist())}
  out['paired_K0_minus_LF4'][lang]=d;out['bootstrap'][lang]=boot
 return out
def compact(rows):
 return [{**{k:r[k] for k in ('trial','language','book','family')},'pairs':[[x['i'],x['j'],format(sum(v<<i for i,v in enumerate(x['h'])),'x'),format(sum(v<<i for i,v in enumerate(x['n'])),'x')] for x in r['pairs']]} for r in rows]
def expand(c):
 rr=[]
 for r in c:
  p=[{'i':i,'j':j,'h':[(int(h,16)>>k)&1 for k in range(64)],'n':[(int(n,16)>>k)&1 for k in range(64)]} for i,j,h,n in r['pairs']];rr.append({**{k:r[k] for k in ('trial','language','book','family')},'pairs':p,'selectors':summarize(p)})
 return rr
def main():
 clock('before_main');generate('main',jobs(604100100,128));pk=packets('main');assert len(pk)==128 and sum(p['language']=='en' for p in pk)==64;rr=score(pk);c=compact(rr);save(P/'ROWS.json',c);assert expand(c)==rr;tab=tables(rr);save(P/'TABLES.json',tab);clock('main_scored_and_synthetic_summaries_frozen')
 clock('before_rebuild');replay=score(pk);assert replay==rr;dest=G/'rebuild';assert not dest.exists();dest.mkdir();save(dest/'jobs.json',load(G/'main_jobs.json')[:8]);env=os.environ.copy();env['NOITA_DATA_ROOT']=str(R);subprocess.run(['node',str(P/'generate604.cjs'),str(dest/'jobs.json'),str(dest/'packets.jsonl')],check=True,env=env);new=[json.loads(x) for x in (dest/'packets.jsonl').open()];assert new==pk[:8] and score(new)==rr[:16];assert tables(expand(load(P/'ROWS.json')))==load(P/'TABLES.json');save(P/'REBUILD.json',{'status':'PASS','all_main_physical_replay_blocks':128,'regenerated_paired_blocks':8,'checks':'canonical parsed JSON equality of packets, separate counters, all exposures, ranks, rows, tables and bootstrap; table reconstruction from per-pair bitsets'});clock('rebuild_pass')
def manifest():
 data=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():data.append({'path':str(p.relative_to(R)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
 save(P/'BULK_MANIFEST.json',data)
if __name__=='__main__':
 clock('start');pins=load(R/'results/lf4_k0_fresh_replication_20261030/FACTORY_PINS.json')['pins'];assert all(hashlib.sha256((R/k).read_bytes()).hexdigest()==v for k,v in pins.items());save(P/'FREEZE.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'start_utc':'2026-10-30T08:45:37Z','selectors':SELECT,'rules':'positive original LCP then first mismatch d; k=1..64 from d+k; no concatenation; remove all incident pairs for body or only named pair','bins':BINS,'pilot':{'seed':604000100,'n':16,'excluded':True,'power':'>=.80 on both shifts for each family','simulation_seed':604009},'main':{'seed':604100100,'n':128,'en':64,'fi':64,'books':'independently uniform among 3 English or 6 Finnish by residue with unique trial assignment','paired':'same source and base key per block'},'resampling':{'seed':60412345,'replicates':2000,'unit':'paired block, stratified by language; selectors jointly'},'runtime':'twice pilot-based full generation/recount/replay forecast plus 1200s reserve within 7200s','factory_pins':pins,'source_files_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [P/'run604.py',P/'generate604.cjs',P/'lf_encoder594.cjs']}});clock('freeze');controls();status=pilot();
 if status=='PASS':main();status='COMPLETE_MATCHED_DELETION'
 manifest();save(P/'STATUS.json',{'status':status,'elapsed_awake_seconds':time.monotonic()-START});clock('finish')
