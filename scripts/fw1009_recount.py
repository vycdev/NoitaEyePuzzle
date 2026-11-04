"""Independent input/output, cap, coverage, certificate and witness recount."""
from fw1009_common import *
from fw1009_physical import encrypt,decode

def parse(p):
 it=iter(p.read_text().split());N,A,B,base=[int(next(it))for _ in range(4)];cap=float(next(it));limit,mode,fault,skip=[int(next(it))for _ in range(4)];domains=[[int(next(it))for _ in range(int(next(it)))]for _ in range(4)];q=[int(next(it))for _ in range(83)];ct=[];crib=[]
 for _ in range(B):
  n,c=int(next(it)),int(next(it));ct.append([int(next(it))for _ in range(n)]);crib.append([int(next(it))for _ in range(c)])
 assert not list(it);return A,cap,ct,crib,domains,q

def main():
 clock('stage4_recount_before');calls=[json.loads(x)for x in(G/'calls1009.jsonl').read_text().splitlines()];byname={s['name']:s for s in calls};assert len(byname)==len(calls);witnesses=chars=0;classes=collections.defaultdict(lambda:dict(calls=0,keys=0,caps=0,native_seconds=0))
 logical=[json.loads(x)for x in(G/'logical_calls1009.jsonl').read_text().splitlines()];assert len({x['name']for x in logical})==len(logical);menus={};parents={};artifacts=[]
 for s in calls:
  ip=G/'inputs'/(s['name']+'.in');op=G/'outputs'/(s['name']+'.jsonl');assert sha(ip)==s['input_sha256']and sha(op)==s['output_sha256'];raw=[json.loads(t)for t in op.read_text().splitlines()];stat=raw[-1];hh=raw[:-1];A,cap,ct,crib,domains,q=parse(ip)
  assert stat['hits']==s['hits']==len(hh)and stat['exhaustive']==s['exhaustive']and cap==s['cap_seconds']
  if stat['exhaustive']:assert stat['words']==math.prod(map(len,domains))
  for h in hh:
   assert sorted(h['q'])==list(range(83))and all(v in d for v,d in zip(h['w'],domains));assert all(b[:len(c)]==c for b,c in zip(h['text'],crib));assert decode(s['model'],h['w'],h['q'],ct,A)==h['text'];assert encrypt(s['model'],h['w'],h['q'],h['text'],A)==ct;witnesses+=1;chars+=sum(map(len,h['text']))
  key='REPLAY'if s['name'].startswith('REPLAY')else'EYE_NULL'if s['name'].startswith('EYE_NULL')else'EYE';v=classes[key];v['calls']+=1;v['keys']+=len(hh);v['caps']+=not stat['exhaustive'];v['native_seconds']+=stat['seconds']
  artifacts.extend([dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))for p in [ip,op]])
 print('PHYSICAL_RECOUNT',len(calls),witnesses,flush=True)
 # Separately authenticate the2336 inherited logical calls and all their raw
 # physical artifacts, rather than relying solely on the1004 receipt.
 inherited_rows=read(G/'INHERITED_KAL_FI_R2_A27.json');assert len(inherited_rows)==2336
 reused=[x for x in read(OG/'EYE_KANTELETAR_R2_A30_logical.json')if x['phase']=='EYE_NULL'];assert len(reused)==8400;inherited_rows+=reused
 assert sha(OG/'EYE_KANTELETAR_R2_A30_logical.json')==read(OLD/'EYE_KANTELETAR_R2_A30_OUTPUT_SEAL1004.json')['sha256']
 assert sha(OG/'EYE_KAL_FI_R2_A27_logical.json')==read(OLD/'EYE_KAL_FI_R2_A27_OUTPUT_SEAL1004.json')['sha256']
 wanted={n for x in inherited_rows for n in x['rungs']};old_by={}
 with(OG/'calls1004.jsonl').open()as f:
  for line in f:
   x=json.loads(line)
   if x['name']in wanted:old_by[x['name']]=x
 assert set(old_by)==wanted
 for row in inherited_rows:
  arm,i,kind,k=row['arm'],row['plant'],row['kind'],row['index'];mp=OG/f'EYE_NULL_menu_{arm}_{i}.json';pp=OG/'inputs'/f'EYE_NULL_{arm}_{i}.json'
  if str(mp)not in menus:menus[str(mp)]=read(mp)
  if str(pp)not in parents:parents[str(pp)]=read(pp)
  e=menus[str(mp)][kind][k];assert e['id']==row['entry']
  for n in row['rungs']:
   x=old_by[n];ip=OG/'inputs'/(n+'.in');op=OG/'outputs'/(n+'.jsonl');assert sha(ip)==x['input_sha256']and sha(op)==x['output_sha256'];raw=[json.loads(t)for t in op.read_text().splitlines()];assert len(raw)==1 and raw[0]['hits']==0 and raw[0]['exhaustive'];A,cap,ct,crib,dom,q=parse(ip);assert ct==parents[str(pp)]['ct']and crib==[[ALPH[A].index(c)for c in b]for b in e['prefixes']];assert raw[0]['words']==math.prod(map(len,dom))
 print('INHERITED_RECOUNT',len(inherited_rows),len(wanted),flush=True)
 for s in logical:
  rr=[byname[n]for n in s['rungs']];assert len(rr)in[1,2]and rr[0]['cap_seconds']==60
  if len(rr)==2:assert not rr[0]['exhaustive']and rr[0]['status']=='UNKNOWN'and rr[1]['cap_seconds']==600
  assert s['exhaustive']==rr[-1]['exhaustive']and s['cap']==(not rr[-1]['exhaustive'])
  hh={digest([h['w'],h['q']])for r in rr for h in[json.loads(t)for t in(G/'outputs'/(r['name']+'.jsonl')).read_text().splitlines()][:-1]};assert s['hits']==len(hh)
  arm,phase,i=s['arm'],s['phase'],s['plant']
  if arm=='KANTELETAR_R2_A30_REMAINDER':mp=G/'menu_KANTELETAR_REMAINDER.json';pp=G/'EYE_INPUT.json'
  else:mp=G/(f'EYE_NULL_menu_{arm}_{i}.json'if phase=='EYE_NULL'else f'menu_{arm}.json');pp=G/'inputs'/f'EYE_NULL_{arm}_{i}.json'if phase=='EYE_NULL'else G/'EYE_INPUT.json'
  if str(mp)not in menus:menus[str(mp)]=read(mp)
  if str(pp)not in parents:parents[str(pp)]=read(pp)
  e=menus[str(mp)][s['kind']][s['index']];assert e['id']==s['entry'];ct=parents[str(pp)].get('ct',parents[str(pp)].get('ciphertext'))
  for n in s['rungs']:
   A,cap,actual,crib,dom,q=parse(G/'inputs'/(n+'.in'));assert actual==ct and crib==[[ALPH[A].index(c)for c in b]for b in e['prefixes']]
 from fw1009_nulls import certificate,generate
 certs=0
 for arm in ['KAL_FI_R2_A27','KAL_FI_R1_A27']:
  p=G/f'COMPLETE_{arm}.json'
  if not p.exists():continue
  rr=read(p);names=[x['name']for x in rr];assert len(set(names))==len(names);inherited=read(G/f'INHERITED_{arm}.json');new=[x for x in logical if x['arm']==arm];assert rr==inherited+new
  for i in range(4):
   pp=G/'inputs'/f'EYE_NULL_{arm}_{i}.json';x=read(pp);c=x['certificate'];cc=certificate(read(G/'EYE_INPUT.json')['ciphertext'],x['ct'],c['permutation']);assert cc['label']=='NULL_CERTIFIED'and cc['null_sha256']==c['null_sha256'];certs+=1
   regenerated,cert=generate(read(G/'EYE_INPUT.json')['ciphertext'],c['seed']);assert regenerated==x['ct']and cert==c
   # Rebuild the frozen1004 null submenu from its seed and canonical base.
   from fw1009_menuutil import d1_entry
   f=read(OLD/'FREEZE1004.json');j=next(j for j,a in enumerate(f['arms'])if a['arm']==arm);base=read(OG/f'menu_{arm}.json');rng=random.Random(1004700000+10000*j+i);truth=rng.choice(base['real']);pool=[e for e in base['real']if e['id']!=truth['id']];real=rng.sample(pool,999)+[truth];D1=[];seen={tuple(e['prefixes'])for e in real}
   for k,e in enumerate(real):
    d=d1_entry(e,27,1004100000+10000*27+k,seen);D1.append(d);seen.add(tuple(d['prefixes']))
   D2=rng.sample(base['D2'],100);assert read(G/f'EYE_NULL_menu_{arm}_{i}.json')==dict(real=real,D1=D1,D2=D2)
 for path,h in read(R/'PINS1009.json')['files'].items():assert sha(ROOT/path)==h['sha256']
 for x in read(R/'INPUTS1009.json')['files']:assert sha(ROOT/x['path'])==x['sha256']
 pushed=read(R/'KANTELETAR_PUSHED1009.json');raw=subprocess.check_output(['git','show',pushed['commit']+':'+str((R/'KANTELETAR_ADDENDUM1009.json').relative_to(ROOT))]);assert hashlib.sha256(raw).hexdigest()==pushed['protocol_sha256'];frozen=json.loads(raw);current=read(R/'KANTELETAR_ADDENDUM1009.json');assert frozen=={k:v for k,v in current.items()if k!='result'};assert sha(ROOT/frozen['menu_path'])==frozen['menu_sha256']
 for n in ['common','models','physical','search','continue','addendum','menuutil']:
  path=f'scripts/fw1009_{n}.py';assert sha(ROOT/path)==frozen['owned_scripts_sha256'][path]

 report=dict(passed=True,new_physical_calls=len(calls),new_logical_calls=len(logical),inherited_logical_calls=2336,inherited_physical_calls_independently_checked=2336,reused_kanteletar_null_calls_independently_checked=8400,total_inherited_physical_calls_checked=len(wanted),physical_caps=sum(not x['exhaustive']for x in calls),logical_rung1_caps=sum(x['rung1_cap']for x in logical),unresolved_logical_caps=sum(x['cap']for x in logical),witnesses=witnesses,independently_reencrypted_characters=chars,classes=dict(classes),null_certificates=certs,all_input_output_hashes=True,all_new_parent_and_menu_bindings=True,all_logical_rungs=True,all_historical_pins_unchanged=True)
 if(R/'KILL_RESUME1009.json').exists():
  from fw1009_models import catalog
  from fw1009_longrun import records
  tb=read(G/'TOY_BUNDLE1009.json');tw=G/'toy_execution';tp=tl=tk=0
  for spec in tb['shards']:
   dat=read(ROOT/spec['path']);tasks={}
   for i,n in enumerate(dat['nulls']):
    for kind,es in n['menu'].items():
     for k,e in enumerate(es):tasks[f'{spec["id"]}_NULL_p{i}_{kind}_{k:06d}']=(n['ct'],e)
   for kind,es in dat['menu'].items():
    for k,e in enumerate(es):tasks[f'{spec["id"]}_EYE_p0_{kind}_{k:06d}']=(dat['ct'],e)
   ph=records(tw/spec['id']/'PHYSICAL.jsonl');ll=records(tw/spec['id']/'COVERAGE.jsonl');assert len(ll)==len(tasks)and{r['name']for r in ll}==set(tasks)
   for r in ph:
    ct,e=tasks[r['name'].rsplit('_r',1)[0]];A=spec['A'];domains=next(a['domains']for a in catalog(A)if a['id']=='M61_A4');args=[83,A,9,A,r['cap_seconds'],1000,0,0,-1]
    for d in domains:args.extend([len(d),*d])
    args.extend([-1]*83)
    for body,ss in zip(ct,e['prefixes']):c=[ALPH[A].index(z)for z in ss];args.extend([len(body),len(c),*body,*c])
    assert hashlib.sha256((' '.join(map(str,args))+'\n').encode()).hexdigest()==r['input_sha256'];assert hashlib.sha256(r['output'].encode()).hexdigest()==r['output_sha256'];data=[json.loads(t)for t in r['output'].splitlines()];assert data[-1]==r['summary']and data[:-1]==r['witnesses']and data[-1]['hits']==len(data[:-1])
    if data[-1]['exhaustive']:assert data[-1]['words']==math.prod(map(len,domains))
    for h in data[:-1]:
     assert sorted(h['q'])==list(range(83))and all(v in d for v,d in zip(h['w'],domains));assert encrypt('M61_A4',h['w'],h['q'],h['text'],A)==ct and decode('M61_A4',h['w'],h['q'],ct,A)==h['text'];tk+=1
   tp+=len(ph);tl+=len(ll)
  report['kill_resume']=read(R/'KILL_RESUME1009.json');report['independent_toy_recount']=dict(physical_calls=tp,logical_calls=tl,keys=tk,reencrypted_characters=tk*1027,all_parent_input_output_hashes=True);report['combined_physical_calls_including_toy']=len(calls)+tp;report['toy_interrupted_attempts']=report['kill_resume']['interrupted_attempts']
  stop=read(G/'stoptest_execution/STOP.json');dat=read(G/'toy_bundle/stoptest.json');h=stop['witness'];assert encrypt('M61_A4',h['w'],h['q'],h['text'],27)==dat['ct']and digest(h['text'])==dat['expected_text_sha256'];assert sorted(h['q'])==list(range(83))and all(v in d for v,d in zip(h['w'],next(a['domains']for a in catalog(27)if a['id']=='M61_A4')));report['stop_rule_test']=read(R/'STOP_RULE_TEST1009.json');report['all_engine_attempts_including_reused_and_tests']=len(calls)+len(wanted)+tp+report['toy_interrupted_attempts']+1
 write(R/'RECOUNT1009.json',report);print(canon(report),flush=True)
 # Full manifest only inside this step's owned generated tree. Never walk results
 # or another task's generated storage. Exclude transient cache/tmp and itself.
 full=[]
 for p in sorted(G.rglob('*')):
  if p.is_file()and not{'tmp','cache'}&set(p.relative_to(G).parts)and p.name!='GENERATED_MANIFEST_FULL1009.json':
   full.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 fp=G/'GENERATED_MANIFEST_FULL1009.json';write(fp,full);write(R/'GENERATED_MANIFEST1009.json',dict(files=len(full),bytes=sum(x['bytes']for x in full),manifest_path=str(fp.relative_to(ROOT)),manifest_sha256=sha(fp),dependencies='Python3.12stdlib; frozenMacarm64consumersandtables copied byteforbyte from1004; noinstallation',regenerate='fw1009_precheck.py;fw1009_continue.py ONLYunderfreshownercontinuationauthorization;fw1009_addendum.py prepare,pushfreeze,run;fw1009_wordstarts.py;fw1009_package.py build,toy;fw1009_killresume.py;fw1009_recount.py. Do not rerun Eye sweeps as reproduction.',seeds='Frozen continuation uses 1004 seeds. Addendum/package use declared 1009 seeds. Synthetic toy uses key seeds 1009800000/1 and null seeds 1009850000/1, with zero fresh gate credit.',offline_longjob_command=read(R/'REQUEST_DRAFT_1009.json')['command']if(R/'REQUEST_DRAFT_1009.json').exists()else None))
 clock('stage4_recount_checkpoint',**report)
if __name__=='__main__':main()
