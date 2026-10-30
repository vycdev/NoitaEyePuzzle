import run730 as R, json,collections,os,time,subprocess,pathlib
P=R.P; O=P/'generated'; clock=time.monotonic()
def inv(p):
 assert sorted(p)==list(range(len(p))); z=[0]*len(p)
 for i,x in enumerate(p):z[x]=i
 return z
def phys(p):
 k=p['key'];pos0=inv(k['deck']);acts=[inv(x) for x in k['actions']];read=k['read']; n=len(pos0); chars=0
 if 'tapes' in k:
  for tape,action in zip(k['tapes'],k['actions']):
   order=list(range(n))
   for x,y in tape:order[x],order[y]=order[y],order[x]
   assert [k['S'][x] for x in order]==action
 for plain,cipher in zip(p['pt'],p['S']):
  pos=pos0[:];last=None;q=[None]*k.get('d',0);hist=[]
  for a,c in zip(plain,cipher,strict=True):
   if k.get('kind') in ('RAIL','K0','LF4','QT'):
    kind=k['kind'];shift=0 if kind=='K0' else sum(hist) if kind=='LF4' else sum(x+1 for x in q if x is not None)
    sites=[2*((j+shift)%(n//2)) if kind=='RAIL' else read[(shift-j if kind=='LF4' else j+shift)%len(read)] for j in range(len(read))]
    sites=[k['spare'] if k['guard'] and last is not None and pos[last]==site else site for site in sites]
    sinv=inv(k['S']);old=a if not q else q.pop(0);move=sinv if old is None else acts[old]
    if k['d']:q.append(a)
    if kind=='LF4':hist=(hist+[a])[-3:]
   else:
    sites=read[:]
    if last is not None and pos[last] in sites:sites[sites.index(pos[last])]=next(i for i in range(n) if i not in read)
    move=acts[a]
   assert pos[c]==sites[a] and sites.index(pos[c])==a
   pos=[move[x] for x in pos];last=c;chars+=1
 return chars
def third(ss):
 nodes=[]
 for i,s in enumerate(ss):
  per=[]
  for t in range(len(s)):
   members=tuple(j for j,z in enumerate(ss) if len(z)>t and z[:t+1]==s[:t+1]);per.append((t,members))
  nodes.append(per)
 raw=[0]*11;rem=[0]*11; uniq=[set() for _ in range(11)];op=[0]*11;du=[set() for _ in range(11)]
 for b,s in enumerate(ss):
  for i,x in enumerate(s):
   for j in range(i+2,min(len(s),i+13)):
    k=j-i-2;pair=(nodes[b][i],nodes[b][j]);du[k].add(pair)
    if len(nodes[b][j][1])==1:op[k]+=1
    if x==s[j]:
     raw[k]+=1;uniq[k].add(pair)
     if len(nodes[b][j][1])==1:rem[k]+=1
 return raw,([*rem],[len(x) for x in uniq],op,[len(x) for x in du])
def readlines(p):
 with open(p) as f:
  for x in f:yield json.loads(x)
summary={}
for cohort,base,packets,jobs in [('644',R.A,'generated/main/packets.jsonl','generated/main/jobs.json'),('703',R.B,'generated/main_packets.jsonl','generated/main_packets.jobs.json')]:
 alljobs=json.loads((base/jobs).read_text()); selection=[];counts=collections.Counter()
 for q in alljobs:
  trial=q['trial'];lang='en' if trial%9<3 else 'fi'
  if trial not in selection and counts[lang]<8 and (cohort=='644' or q['null']):selection.append(trial);counts[lang]+=1
  if len(selection)==16:break
 assert counts=={'en':8,'fi':8};replay=[];rc=collections.Counter()
 for trial in selection:
  lang='en' if trial%9<3 else 'fi'
  if rc[lang]<4:replay.append(trial);rc[lang]+=1
 src=[p for p in readlines(base/packets) if p['trial'] in selection]; assert len({p['trial'] for p in src})==16
 wanted={};old={};roles=collections.Counter();chars=0
 for p in src:
  trial=p['trial'];role=p['id'];roles[role]+=1;old[trial,role]=p
  if not role.endswith('_NULL'):chars+=phys(p)
  x,y=third(p['S']);assert (x,y)==R.check(p['S']), (cohort,trial,role)
  wanted.setdefault(trial,set()).add(role)
 for trial,rs in wanted.items():
  if cohort=='644':assert {'R_6_3','R_6_3_NULL','K0','LF4_TC6','QT_TC6_3','R_4_3','R_8_0'}==rs
  else:assert {'WF11','WF11_NULL','K0','K0_NULL'}==rs
 # Assertions actually reject null mutation and role omission.
 pp=next(p for p in src if p['id'].endswith('_NULL'));parent=old[pp['trial'],pp['id'].removesuffix('_NULL')];bad=json.loads(json.dumps(pp));bad['S'][0][0]=1000
 try:R.nullcheck(parent,bad);raise RuntimeError('undetected null mutation')
 except AssertionError:pass
 assert len(wanted[selection[0]]-{'K0'})<len(wanted[selection[0]])
 root=O/('replay'+cohort);j=[q for q in alljobs if q['trial'] in replay]; jobfile=root/'jobs.json';jobfile.write_text(json.dumps(j));out=root/'packets.jsonl'; assert not out.exists()
 env=os.environ.copy();env.update(EDIT_NAMESPACE=cohort+'000000',NOITA_DATA_ROOT=str(root/('public' if cohort=='644' else 'generated/public')),PYTHONDONTWRITEBYTECODE='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',TMPDIR=str(O),XDG_CACHE_HOME=str(O))
 worker=root/('worker621.cjs' if cohort=='644' else 'worker703.cjs');
 with open(root/'worker.log','w') as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(worker),str(jobfile),str(out),str(int(time.time()+3600))],env=env,stdout=log,stderr=log,check=True)
 actual=list(readlines(out));expected=[p for p in src if p['trial'] in replay]; assert actual==expected,(cohort,len(actual),len(expected))
 summary[cohort]={'selected_trials':selection,'seed_replayed_trials':replay,'roles':dict(roles),'third_literal_packets':len(src),'physical_original_characters':chars,'canonical_full_packet_seed_replay':len(actual),'null_mutation_and_missing_role':'pass'}
 print(cohort,summary[cohort],flush=True)
R.dump('VALIDATION.json',{'cohorts':summary,'seconds':time.monotonic()-clock})
