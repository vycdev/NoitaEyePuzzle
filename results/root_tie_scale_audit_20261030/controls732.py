from run732 import *
import copy

def expect_fault(name,clean,bad,expected,receipts):
 good=clean();wrong=bad();assert good==expected,(name,'clean failed',good,expected);assert wrong!=expected,(name,'fault not detected',wrong,expected)
 row=dict(name=name,status='REJECTED_FAULT',expected=expected,clean=good,faulty=wrong);path=f'generated/controls/{name}.json';save(path,row);receipts[name]=dict(status='DONE',receipt=path,sha256=digest(ROOT/path))

def canon_tsv(path):
 tab=collections.defaultdict(collections.Counter)
 for line in path.read_text().splitlines():
  state,text,count,*_=line.split('\t');tab[text][str(int(state))]+=int(count)
 return canonical(dict(tab))

def tiny():
 receipts=[]
 # Two independent stated key seeds per N/A. All nine reset outputs of each
 # deterministic sample are retained, including varied first letters.
 for n,A in [(5,3),(7,3),(5,4),(7,4),(5,5),(7,5)]:
  for rep in range(2):
   tag=732010000+n*100+A*10+rep;r=random.Random(tag)
   if A==n:
    # Empty legal family: no-double cannot move a reader outside all N sites.
    ct=[[b%n,(b+1)%n,(b+2)%n] for b in range(9)]
   else:
    p=parameters(n,A);key=old.make_key(p,r) if n-A>1 else None
    if key is None:
     # For g=1 the inherited sampler can request an empty within-G partner;
     # choose a legal supported key directly, without claiming that sampler.
     S=list(range(n));R=list(range(A));pairs=[[[a,A]] for a in range(A)];acts=[]
     for ps in pairs:u=S.copy();x,y=ps[0];u[x],u[y]=u[y],u[x];acts.append(u)
     key=dict(n=n,a=A,m=1,F=R,read=R,S=S,actions=acts,pairs=pairs,deck=list(range(n)))
    text=[[b%A,(b+rep+1)%A,(b*2+rep)%A,(b+2)%A] for b in range(9)];ct=physical(key,text)
   labels=[]
   for b in ct:
    for x in b:
     if x not in labels:labels.append(x)
   labels+=sorted(set(range(n))-set(labels));q=[[labels.index(x) for x in b] for b in ct]
   native=ROOT/f'generated/controls/tiny_{n}_{A}_{rep}.native';native.parent.mkdir(parents=True,exist_ok=True);native.write_text(str(n)+'\n'+'\n'.join(' '.join(map(str,[len(b),*b])) for b in q)+'\n')
   outputs=[];stats=[]
   for binary in ['enumerate732','brute732']:
    target=native.with_suffix('.'+binary+'.tsv');proc=subprocess.run([str(ROOT/'generated'/binary),str(native),str(target),'300',str(A)],capture_output=True,text=True,check=True,timeout=300);outputs.append(canon_tsv(target));stats.append(json.loads(proc.stderr))
   assert outputs[0]==outputs[1],('FAILED_CONTROL_tiny',n,A,rep)
   receipts.append(dict(N=n,A=A,rep=rep,equal=True,classes=len(json.loads(outputs[0])),canonical_sha256=hashlib.sha256(outputs[0].encode()).hexdigest(),stats=stats))
   save('TINY_BRUTEFORCE.json',dict(status='IN_PROGRESS',rows=receipts));print('tiny',n,A,rep,stats,flush=True)
 save('TINY_BRUTEFORCE.json',dict(status='PASS',rows=receipts,sample='Two stated key seeds per N/A, all9 reset outputs length4; N=A empty legal family length3. Complete key enumeration in both programs.'))


def saved_adapters():
 rows=[];reg=[]
 chosen=[(FAST,f'613100{i:03}_L13') for i in (0,1,4,5,6,11,13,20)]
 for root,stem in chosen:
  pkt=json.loads((root/f'generated/solver/{stem}.input.json').read_text());ans=json.loads((root/f'generated/evaluator/{stem}.answer.json').read_text());out=json.loads((root/f'generated/solver/{stem}.output.json').read_text())
  oldcat=json.loads((root/f'generated/solver/{stem}.catalogue.json').read_text());rebuild=enumerate_packet(pkt,'reg_'+stem,300)
  assert cat_canonical(rebuild['rows'])==cat_canonical(oldcat['classes']),('FAILED_CONTROL_regression',stem)
  assert [r['class_mass'] for r in rebuild['rows']]==[r['class_mass'] for r in oldcat['classes']]
  assert [r['A_weight'] for r in rebuild['rows']]==[r['A_weight'] for r in out['rows']],('FAILED_CONTROL_probability',stem)
  m=metric(pkt,ans,rebuild['rows'],True,stem);rows.append(m);reg.append(dict(id=stem,equal=True,canonical_sha256=rebuild['canonical_sha256'],runtime=rebuild['seconds']))
  save('SAVED_ADAPTERS_PROGRESS.json',dict(rows=reg));print('saved',stem,rebuild['seconds'],flush=True)
 save('SAVED_ADAPTERS.json',dict(status='PASS',rows=reg,metrics=rows))

def consumers():
 receipts={};p=[0,0,1,1,2,2];q=[2,2,0,0,1,1]
 expect_fault('wrong_global_naming',lambda:align(p,q,3)[0],lambda:sum(x!=y for x,y in zip(p,q)),0,receipts)
 truth=[0,1,2,0,1,2];other=[0,1,2,1,2,0]
 expect_fault('per_message_naming',lambda:align(truth,other,3)[0],lambda:sum(align(truth[j:j+3],other[j:j+3],3)[0] for j in (0,3)),3,receipts)
 rs=[dict(A_weight='1/3'),dict(A_weight='2/3'),dict(A_weight='2/3')]
 expect_fault('A_top',lambda:top_set(rs),lambda:[max(range(len(rs)),key=lambda i:F(rs[i]['A_weight']))],[1,2],receipts)
 expect_fault('tie_materiality',lambda:50*9>125,lambda:50*1>125,True,receipts)
 t=[0,1,2,0,1,2];o=[0,1,1,0,1,2]
 expect_fault('clock_assignment',lambda:anatomy(t,o,[3,3],3,[1,1])['clocks'],lambda:[j%2 for j,(a,b) in enumerate(zip(t,o)) if a!=b],[2],receipts)
 xs=[dict(gate_safe=True,complete=True),dict(gate_safe=False,complete=False)]
 expect_fault('attempted_denominator',lambda:sum(x['gate_safe'] for x in xs)/len(xs),lambda:sum(x['gate_safe'] for x in xs)/sum(x['complete'] for x in xs),.5,receipts)
 ref=next((root,r) for root,n,r in saved_refs() if r.get('complete',True));root,r=ref;stem=r['stem'];pkt=json.loads((root/f'generated/solver/{stem}.input.json').read_text());ans=json.loads((root/f'generated/evaluator/{stem}.answer.json').read_text())
 def bad_physical():
  # Actual wrong consumer updates before emitting.
  k=ans['key'];out=[]
  for body in ans['plaintext']:
   d=k['deck'].copy();b=[]
   for a in body:d=[d[x] for x in k['actions'][a]];b.append(d[k['read'][a]])
   out.append(b)
  return out==pkt['ciphertext']
 expect_fault('physical_reencryption',lambda:physical(ans['key'],ans['plaintext'])==pkt['ciphertext'],bad_physical,True,receipts)
 expect_fault('rational_boundary',lambda:[F(v,450)>=F(49,50) for v in (441,440)],lambda:[round(v/450,2)>=.98 for v in (441,440)],[True,False],receipts)
 expect_fault('binomial_threshold',lambda:threshold(32),lambda:next(s for s in range(33) if tail(32,s+1,F(3,4))<F(1,20)),29,receipts)
 def arm(n=32,s=29,inc=0,beyond=0):return dict(attempted=n,safe=s,incomplete=inc,beyond_root_packets=beyond,threshold_met=s>=threshold(n))
 fixtures=[dict(id='FAILED_CONTROL',data=dict(control=False,arms={})),dict(id='ENUMERATOR_LIMITED',data=dict(control=True,arms=dict(SHARED=arm(31),TAIL=arm()))),dict(id='GATE_SAFE_AT_LENGTH',data=dict(control=True,arms=dict(SHARED=arm(),TAIL=arm()))),dict(id='GATE_SAFE_ONE_ARM',data=dict(control=True,arms=dict(SHARED=arm(),TAIL=arm(s=28)))),dict(id='TIES_WIDEN',data=dict(control=True,arms=dict(SHARED=arm(s=20,beyond=4),TAIL=arm(s=20)))),dict(id='SOLVER_COST',data=dict(control=True,arms=dict(SHARED=arm(s=20,inc=12),TAIL=arm(s=20,inc=12)))),dict(id='NONE',data=dict(control=True,arms=dict(SHARED=arm(s=28),TAIL=arm(s=28))))]
 save('FINALIZER_FIXTURES.json',fixtures);serialized=read('FINALIZER_FIXTURES.json')
 for row in serialized:
  # Faulty decision code really bypasses this verdict branch.
  def wrong(d,branch=row['id']):
   v=verdict(d)
   if v==branch:return 'NONE' if branch!='NONE' else 'SOLVER_COST'
   return v
  expect_fault('verdict_'+row['id'],lambda row=row:verdict(row['data']),lambda row=row:wrong(row['data']),row['id'],receipts)
 md=render_verdicts(serialized);save('generated/controls/finalizer_output.json',[dict(id=r['id'],verdict=verdict(r['data'])) for r in serialized]);(ROOT/'FINALIZER_REHEARSAL.md').write_text(md)
 assert [r['id'] for r in serialized]==[r['id'] for r in read('generated/controls/finalizer_output.json')]
 for r in serialized:assert '| '+r['id']+' | '+r['id']+' |' in md
 save('CONSUMER_CONTROLS.json',dict(status='PASS',receipts=receipts,renderer_sha256=digest(ROOT/'FINALIZER_REHEARSAL.md')))

def finish():
 checklist=read('CONTROL_CHECKLIST.json');receipts=read('CONSUMER_CONTROLS.json')['receipts']
 for name,file in [('tiny_bruteforce','TINY_BRUTEFORCE.json'),('eight_saved_adapters','SAVED_ADAPTERS.json'),('serialized_finalizer_renderer','generated/controls/finalizer_output.json')]:receipts[name]=dict(status='DONE',receipt=file,sha256=digest(ROOT/file))
 assert set(checklist['required'])==set(receipts)
 checklist.update(status='PASS',receipts=receipts,checkpoint=clock('stage2_complete'));save('CONTROL_CHECKLIST.json',checklist)

if __name__=='__main__':
 try:
  clock('stage2_controls_before');consumers();tiny();saved_adapters();finish()
 except Exception as e:save('FAILED_CONTROL.json',dict(reason=repr(e),checkpoint=clock('controls_failed')));raise
