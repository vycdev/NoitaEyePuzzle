#!/usr/bin/env python3
import os,json,sys,time,random,statistics,math,itertools,hashlib,copy,csv
from pathlib import Path
from study import *

# Supplied-state physical machine, independently expressed as label locations.
def machine(key, inputs, shift, inverse=False):
 n=len(key['deck']); deck=[(x+shift)%n for x in key['deck']]; prev=None; read=key['read']; hist=[]; result=[]; states=[]
 assert sorted(deck)==list(range(n)) and len(set(read))==len(read) and all(0<=x<n for x in read)
 for v in inputs:
  states.append({'deck':deck[:], 'previous':prev, 'history':hist[:]})
  loc={label:pos for pos,label in enumerate(deck)}; bank=[deck[p] for p in read]
  if prev is not None and loc[prev] in read:bank[read.index(loc[prev])]=deck[next(i for i in range(n) if i not in read)]
  if inverse:
   if v not in bank:raise ValueError('illegal ciphertext')
   a=bank.index(v); c=v;result.append(a)
  else:
   a=v; c=bank[a];result.append(c)
  assert c!=prev;prev=c;deck=[deck[i] for i in key['actions'][a]];hist=(hist+[a])[-3:]
 return result,states

def carrier(g,positive):
 x=g['factory'];key=x['key8'];p=x['pt'];shifts=(0,17,34);prefix=p[0][:25];motif=[0,1,2,3]*16
 seq=[row[:] for row in p];out=[];w=[]
 for i in range(9):
  if i<3:seq[i]=prefix+(motif if positive else p[i][25:89])+p[i][89:];shift=shifts[i]
  else:shift=0
  c,states=machine(key,seq[i],shift);assert machine(key,c,shift,True)[0]==seq[i]
  shifted=copy.deepcopy(key);shifted['deck']=[(v+shift)%len(key['deck']) for v in key['deck']]
  assert gather(shifted,seq[i],'K0')[0]==c and scatter(shifted,c,'K0',True)[0]==seq[i]
  assert len(c)==LENGTHS[i] and all(a!=b for a,b in zip(c,c[1:]));out.append(c)
  if i<3:w.append(states[25])
 for i in (1,2):
  delta=shifts[i];assert w[i]['deck']==[(v+delta)%83 for v in w[0]['deck']]
  assert w[i]['previous']==(w[0]['previous']+delta)%83 and w[i]['history']==w[0]['history']
 return {'trial':g['trial'],'positive':positive,'plaintext':seq,'shifts':list(shifts)+[0]*6,'state_at_25':w,'S':out}

def control_metrics(c):
 S=c['S'];H=fast([S])[0];M=metrics(S,H); pairs=[]
 for i,j in itertools.combinations(range(3),2):
  xs=S[i][25:89];ys=S[j][25:89];f=dict(zip(xs,ys));assert len(xs)==64 and len(xs)-len(set(xs))>=3 and 4*sum(a==b for a,b in zip(xs,ys))<=64
  assert len(f)==len(set(xs)) and len(set(f.values()))==len(f) and all(f[a]==b for a,b in zip(xs,ys))
  pairs.append(any(h['i']==i and h['j']==j and h['offset']==0 and h['start']<=25 and h['end']>=89 for h in H))
 return H,M,pairs

def summarize(rows,dest):
 dest.mkdir(parents=True,exist_ok=True);out={};by={(r['trial'],r['arm'],r['control']):r for r in rows}; ids=sorted({r['trial'] for r in rows});rng=random.Random(374200000)
 def desc(v):
  s=sorted(v);n=len(s);return {'values':v,'median':statistics.median(v),'central95':[s[math.ceil(.025*n)-1],s[math.ceil(.975*n)-1]],'zeros':sum(x==0 for x in v)}
 for a in ARMS:
  for c in (False,True):
   key=a+('/null' if c else '/original');q=[by[(i,a,c)] for i in ids];out[key]={k:desc([r['graph']['passage'][k] for r in q]) for k in ('R','J','M')}
   for k,e in [('R',363),('J',111),('M',252)]:out[key][k]['inclusive_rank_le']=sum(r['graph']['passage'][k]<=e for r in q);out[key][k]['inclusive_rank_ge']=sum(r['graph']['passage'][k]>=e for r in q)
   out[key]['joint_R_J_M_ge']=sum(all(r['graph']['passage'][k]>=e for k,e in [('R',363),('J',111),('M',252)]) for r in q)
  out[a+'/paired_original_minus_null']={}
  for k in ('R','J','M'):
   d={i:by[(i,a,False)]['graph']['passage'][k]-by[(i,a,True)]['graph']['passage'][k] for i in ids}; cell=desc(list(d.values()));langs={l:[i for i in ids if by[(i,a,False)]['language']==l] for l in ('en','fi')};boot=sorted(statistics.mean(d[rng.choice(langs[l])] for l in ('en','fi') for _ in langs[l]) for _ in range(2000));cell.update(mean=statistics.mean(d.values()),bootstrap95=[boot[49],boot[1949]]);out[a+'/paired_original_minus_null'][k]=cell
 for a,b in itertools.combinations(ARMS,2):
  d={i:by[(i,a,False)]['graph']['passage']['M']-by[(i,b,False)]['graph']['passage']['M'] for i in ids};langs={l:[i for i in ids if by[(i,a,False)]['language']==l] for l in ('en','fi')};boot=sorted(statistics.mean(d[rng.choice(langs[l])] for l in ('en','fi') for _ in langs[l]) for _ in range(2000));out[a+'-'+b]={'mean_M_difference':statistics.mean(d.values()),'bootstrap95':[boot[49],boot[1949]],'values':list(d.values())}
 (dest/'SUMMARY.json').write_text(json.dumps(out,indent=2)+'\n')
 with (dest/'GROUPS.csv').open('w') as f:
  w=csv.writer(f);w.writerow(['trial','language','book','arm','null','R','J','M','opening_R','opening_J','opening_M','protected_R','protected_J','protected_M','union_R','union_J','union_M'])
  for r in rows:
   p=r['graph']['passage'];o=r['graph']['opening'];wg=r.get('witness_graph',{});ug=r.get('witness_union',{});w.writerow([r['trial'],r['language'],r['book'],r['arm'],int(r['control'])]+[p[k] for k in ('R','J','M')]+[o[k] for k in ('R','J','M')]+[wg.get(k,'') for k in ('R','J','M')]+[ug.get(k,'') for k in ('R','J','M')])
 return out

def strict(path,ids,groups):
 rows=finalizer(path,ids,groups)
 for q in rows:
  if q['control']:
   orig=next(r for r in rows if r['trial']==q['trial'] and r['arm']==q['arm'] and not r['control']); t,info=make(orig['S'],orig['H'],q['trial'],q['arm']);assert t==q['S'] and canon(info)==canon(q['null_info'])
 return rows

def full_boundary():
 r=random.Random(374000003); lengths=LENGTHS
 def padded(a,b):
  # Disjoint high labels in remaining positions, full nine-body shape.
  S=[[r.randrange(40,83) for _ in range(n)] for n in lengths];S[0][:len(a)]=a;S[1][:len(b)]=b; S[0][len(a)]=a[0]; S[1][len(b)]=next(v for v in range(83) if v!=b[0]);return S
 def seq(n,repeats):return list(range(n-repeats))+list(range(repeats))
 a=seq(24,3);b=seq(24,2);rot=lambda v:(v+17)%83
 fixtures=[padded(a,list(map(rot,a))),padded(a[:23],list(map(rot,a[:23]))),padded(b,list(map(rot,b)))]
 m=list(range(83));rem=[i for i in range(83) if i not in range(3,9)];rotated=rem[1:]+rem[:1]
 for x,y in zip(rem,rotated):m[x]=y
 fixtures += [padded(a,[m[x] for x in a]),padded(a,a)]
 for i,S in enumerate(fixtures):
  H=fast([S])[0];D=direct(S);assert sorted(H,key=canon)==sorted(D,key=canon)
  hit=[h for h in H if h['i']==0 and h['j']==1 and h['offset']==0 and h['start']==0];assert bool(hit)==(i in (0,3)),(i,hit)
  if i==3:assert hit[0]['literal_equalities']==6
 base=seq(28,5)
 for reverse in (False,True):
  x=[80,81,82]+base;y=list(map(rot,base))+[80,81,82];S=padded(*( (y,x) if reverse else (x,y)));H=fast([S])[0];assert any(abs(h['offset'])==3 and h['i']==0 and h['j']==1 for h in H);assert sorted(H,key=canon)==sorted(direct(S),key=canon)
 assert test_graph()==1024
 e=[((0,0),(1,0)),((0,0),(1,0)),((1,0),(2,0)),((2,0),(0,0))];assert graph(e)['edge_origins']==4 and graph(e)['M']==2
 S=fixtures[0];assert metrics(S,fast([S])[0])['opening']!=metrics(S,fast([S])[0])['passage']
 return {'full_shape_cases':7,'exhaustive_graphs':1024,'offsets':True,'duplicate_cycle':True,'distinct_layers':True}

def barrier():
 clock('before_barrier',1200);result=full_boundary();g=pack(374000001); physical=carrier(g,True); baseline=carrier(g,False); physical_h,physical_m,physical_pairs=control_metrics(physical); assert any(physical_pairs); assert canon(carrier(g,True))==canon(physical) and canon(carrier(g,False))==canon(baseline); result.update(physical_replay=True,physical_detected_pairs=sum(physical_pairs));groups=[g];rs=records(groups);p=G/'barrier.jsonl';save(p,rs);strict(p,[g['trial']],groups); idx=next(i for i,x in enumerate(rs) if x['row']['H']);rejected=[]
 def bad(name,items,gg=groups):
  save(G/'fault.jsonl',items)
  try:strict(G/'fault.jsonl',[g['trial']],gg)
  except (AssertionError,ValueError,KeyError,IndexError):rejected.append(name)
  else:raise AssertionError(name)
 def seal(row):return {'row':row,'sha256':sha(row)}
 bad('missing',rs[:-1]);bad('duplicate',rs+[rs[0]])
 for name in ('endpoint','layer','class'):
  z=copy.deepcopy(rs);q=z[idx]['row']
  if name=='endpoint':q['H'][0]['end']+=1
  if name=='layer':q['graph']['opening']=q['graph']['passage']
  if name=='class':q['graph']['passage']['classes'][0][0]=[99,99]
  z[idx]=seal(q);bad(name,z)
 z=copy.deepcopy(groups);z[0]['factory']=factory(374000002);bad('seed',rs,z)
 perm=list(range(83));random.Random(374000004).shuffle(perm);S=g['arms']['K0'];T=[[perm[x] for x in s] for s in S];assert metrics(S,fast([S])[0])['passage']==metrics(T,fast([T])[0])['passage']
 # Exercise report and full regeneration twice, to an empty owned destination.
 times=[];reports=[]
 for j in range(2):
  t=time.monotonic();fresh=pack(g['trial']);assert canon(fresh)==canon(g) and canon(records([fresh]))==canon(rs);rows=strict(p,[g['trial']],[fresh]);d=G/('rehearsal'+str(j));summarize(rows,d);times.append(time.monotonic()-t);reports.append([(d/n).read_bytes() for n in ('SUMMARY.json','GROUPS.csv')])
 assert reports[0]==reports[1];result.update(rejected=rejected,relabel=True,twice_regen_report_seconds=times,report_byte_equal=True)
 (O/'BARRIER.json').write_text(json.dumps(result,indent=2)+'\n');clock('after_barrier');return result

def runpilot():
 clock('before_pilot',1200);t0=time.monotonic();ids=select(374010000,8);groups=[pack(t) for t in ids];save(G/'pilot_groups.jsonl',groups);rr=records(groups);save(G/'pilot_records.jsonl',rr);rows=strict(G/'pilot_records.jsonl',ids,groups);controls=[];effects=[];detections=[]
 for g in groups:
  pos=carrier(g,True);base=carrier(g,False);H,m,pairs=control_metrics(pos);BH=fast([base['S']])[0];bm=metrics(base['S'],BH);effects.append(m['passage']['M']-bm['passage']['M']);detections.append(any(pairs));controls.append({'positive':pos,'baseline':base,'H':H,'graph':m,'baseline_H':BH,'baseline_graph':bm,'pairs':pairs})
 save(G/'pilot_controls.jsonl',controls);rng=random.Random(374030000);hits=0
 for _ in range(1000):
  z=[rng.choice([v for v,g in zip(effects,groups) if g['language']==l]) for l in ('en','fi') for i in range(16)];p=sum(v>0 for v in z);n=sum(v<0 for v in z);N=p+n;pv=min(1,2*sum(math.comb(N,k) for k in range(min(p,n)+1))/2**N);hits+=pv<.01
 for g,c in zip(groups,controls):assert canon(carrier(g,True))==canon(c['positive']) and canon(carrier(g,False))==canon(c['baseline'])
 fresh=[pack(i) for i in ids];assert canon(fresh)==canon(groups) and canon(records(fresh))==canon(rr)
 duration=time.monotonic()-t0;elapsed=time.time()-json.loads((O/'START.json').read_text())['epoch'];forecast=2*(duration*4)+1200;fit=elapsed+forecast<10800
 result={'ids':ids,'controls_detected':sum(detections),'effects':effects,'power':hits/1000,'records':len(rows),'seconds':duration,'remaining_forecast_plus_reserve':forecast,'budget_fit':fit,'gate_pass':all(detections) and hits>=800 and fit}
 (O/'PILOT.json').write_text(json.dumps(result,indent=2)+'\n');clock('after_pilot');return result

def runmain():
 clock('before_main',1200);assert json.loads((O/'PILOT.json').read_text())['gate_pass'];ids=select(374100000,32);gs=[pack(i) for i in ids];save(G/'main_groups.jsonl',gs);rs=records(gs);save(G/'main_records.jsonl',rs);(O/'MAIN_SEAL.json').write_text(json.dumps({'groups':sha(gs),'records':sha(rs),'before_summary':True},indent=2)+'\n');rows=strict(G/'main_records.jsonl',ids,gs);summarize(rows,O);clock('after_main')

def rebuild():
 clock('before_rebuild',1200);ids=select(374100000,32);gs=[pack(i) for i in ids];orig=[json.loads(s) for s in (G/'main_groups.jsonl').read_text().splitlines()];assert canon(gs)==canon(orig);rs=records(gs);assert canon(rs)==canon([json.loads(s) for s in (G/'main_records.jsonl').read_text().splitlines()]);save(G/'rebuild_records.jsonl',rs);rows=strict(G/'rebuild_records.jsonl',ids,gs);d=G/'clean_rebuild';assert not d.exists();summarize(rows,d)
 for n in ('SUMMARY.json','GROUPS.csv'):assert (d/n).read_bytes()==(O/n).read_bytes()
 (O/'REBUILD.json').write_text(json.dumps({'main_groups':len(gs),'records':len(rs),'fresh_sources_keys_packets_nulls':True,'report_bytes_equal':True},indent=2)+'\n');clock('after_rebuild')
if __name__=='__main__':
 action=sys.argv[1];print(json.dumps({'barrier':barrier,'pilot':runpilot,'main':runmain,'rebuild':rebuild}[action](),sort_keys=True))
