"""Complete tiny puzzle controls and deliberately wrong framing adapters."""
from lf1046_io import *
clock('stage1_controls_before')
# 12 complete sets per framing, with all7!namings and all4keywords checked.
# Both raw mechanical likelihood and complete physical replay are independent.
summary=[];allrows=[];faultrows=[];supplied=[]
for fi,frame in enumerate(FRAMES):
 h,mode=parameters(frame);rng=random.Random(1046100000+fi);packets=[];answers=[]
 for i in range(12):
  n,a=7,2;w=[rng.randrange(a),rng.randrange(a),0,0];q=list(range(n));rng.shuffle(q)
  leading=[rng.randrange(a)for _ in range(h)]
  text=[[rng.randrange(a)for _ in range(4)]for _ in range(3)]
  if mode:
   text=[leading+t for t in text];ct=physical('M61_A4',n,a,w,q,text=text)[1];cr=[t[h:]for t in text]
  else:
   tail=physical('M61_A4',n,a,w,q,text=text)[1];leader=rng.sample(range(n),h);ct=[leader+t for t in tail];cr=text
  # Half the cases deliberately make a false complete crib.
  if i%2:cr=[r[:]for r in cr];cr[1][-1]^=1
  packets.append(packet(ct,cr,frame,a,n,cap=20));answers.append(dict(w=w,q=q,text=text))
 out,call=batch('tiny_'+frame,packets);ref,rcall=batch('tiny_brute_'+frame,packets,checker=True,brute=True)
 rootref,rrec=batch('tiny_physical_'+frame,packets,checker=True)
 for i,(o,r,t)in enumerate(zip(out,ref,rootref)):
  assert o['survivor_ids']==r['survivor_ids']==t['survivor_ids'],(frame,i,o,r,t)
  allrows.append(dict(frame=frame,case=i,surviving_roots=o['survivor_ids'],complete_keys=r['complete_keys']))
 # Three brute-selected adapter faults per framing. Use complete sets, and
 # seek one witness under the predeclared100case seed budget. No Eye data.
 for fault in ['SHIFT_OFF_BY_ONE','LEADER_COUNTED_TWICE','FORCE_OLD_LEADER']:
  found=None
  for i in range(100):
   n,a=7,2;w=[rng.randrange(a),rng.randrange(a),0,0];q=list(range(n));rng.shuffle(q)
   lead=[rng.randrange(a)for _ in range(h)];common=rng.randrange(a);text=[[common]+[rng.randrange(a)for _ in range(4)]for _ in range(3)]
   if mode:ct=physical('M61_A4',n,a,w,q,text=[lead+t for t in text])[1]
   else:ct=[rng.sample(range(n),h)+t for t in physical('M61_A4',n,a,w,q,text=text)[1]];ct=[ct[0][:h]+c[h:]for c in ct]
   p=packet(ct,text,frame,a,n,word=w,cap=20)
   # Faults are wrong *adapters*, deliberately supplied to the same proved core.
   m=read_copy=json.loads(canon(p))
   if fault=='SHIFT_OFF_BY_ONE':m['h']=max(0,h-1)
   elif fault=='LEADER_COUNTED_TWICE':m['h']=2*h if 2*h<=2 else 2;m['ct']=[c[:h]+c for c in ct]if h==2 else ct
   else:
    # Wrongly force the unknown leader to the old guessed letters: known-key
    # brute oracle for the entire true text with its first letter altered.
    # For detached mode this also improperly feeds metadata through the cipher.
    m['h']=0;m['mode']=0;m['cr']=[[1-lead[0]]+([lead[1]]if h==2 else[])+t for t in text]
   os,oc=batch(f'fault_{fi}_{fault}_{i}_good',[p]);ms,mc=batch(f'fault_{fi}_{fault}_{i}_bad',[m])
   if os[0]['survivor_ids']!=ms[0]['survivor_ids']:
    br,bc=batch(f'fault_{fi}_{fault}_{i}_oracle',[p,m],checker=True,brute=True)
    assert os[0]['survivor_ids']==br[0]['survivor_ids']and ms[0]['survivor_ids']==br[1]['survivor_ids']
    found=dict(frame=frame,fault=fault,case=i,good=br[0]['survivor_ids'],bad=br[1]['survivor_ids'],oracle=bc);break
  assert found,('FAULT_NOT_CAUGHT',frame,fault);faultrows.append(found)
 # Full-size supplied-key truths. Pick a first-letter representative for the
 # fixed-key test; the equivalence reduction is for free namings only.
 for a in [27,30]:
  rng=random.Random(1046120000+fi*100+a);w=[rng.randrange(a),rng.randrange(a),0,0];q=list(range(83));rng.shuffle(q)
  lead=[(-w[1])%a]+([rng.randrange(a)]if h==2 else[])
  text=[[rng.randrange(a)for _ in range(n-h)]for n in L]
  if mode:
   text=[lead+t for t in text];ct=physical('M61_A4',83,a,w,q,text=text)[1];cr=[t[h:]for t in text]
  else:ct=[rng.sample(range(83),h)+c for c in physical('M61_A4',83,a,w,q,text=text)[1]];ct=[ct[0][:h]+c[h:]for c in ct];cr=text
  p=packet(ct,cr,frame,a,q=q,word=w);o,c=batch(f'supplied_{frame}_{a}',[p]);ref,rc=batch(f'supplied_ref_{frame}_{a}',[p],checker=True)
  trueid=reduced_id(w,lead if mode else[],a);assert trueid in o[0]['survivor_ids']and o[0]['survivor_ids']==ref[0]['survivor_ids']
  physicalct=ct if mode else[c[h:]for c in ct]
  assert physical('M61_A4',83,a,w,q,ct=physicalct)[0]==text
  supplied.append(dict(frame=frame,A=a,characters=sum(map(len,text)),truth_kept=True,physical_roundtrip=True))
 summary.append(dict(frame=frame,status='PASS',complete_reduced_sets=12,physical_full_namings_per_word=5040,keywords_per_set=4,brute_selected_faults=3,supplied_key_truths=2,calls=[call,rcall,rrec]))
write(R/'CONTROLS1046.json',dict(status='PASS',summaries=summary,sets=allrows,faults=faultrows,supplied=supplied))
clock('stage1_controls_complete',sets=len(allrows),faults=len(faultrows),supplied_truths=len(supplied))
