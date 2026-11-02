"""Stage2 freeze/generate, input-only search, seal, then grade (distinct modes)."""
from short_rule_crib_common import *
import short_rule_crib_check as independent

def pins():
 paths=[ROOT/'scripts'/x for x in['short_rule_crib_common.py','short_rule_crib923.cpp','short_rule_crib_check.py','short_rule_crib_gate.py']]+[G/'search923.dylib',G/'MENU.json',R/'SOURCES.json',R/'PINS.json']
 return{str(p.relative_to(ROOT)):sha(p)for p in paths}

def generate():
 checkpoint('stage2_generation_before');t=time.monotonic();build=read(R/'BUILD.json');menu=read(G/'MENU.json');f=filler();null=kernel(f);ref,_=marathon();commit=[]
 for ri,rule in enumerate(RULES):
  if build[rule]['build']!='PASS':continue
  checkpoint('stage2_'+rule+'_freeze_before');p=R/f'GATE923_{rule}.md';assert not p.exists()
  p.write_text(f'''# Frozen {rule} crib gate — step923\n\nCopies919 GATE.md: unchanged83-card framing, exact all-key enumeration with120s/entry, no score, OPEN_6 plus exact OPEN_SHARED_6 filtering, four fresh plants and four paired904-kernel synthetic nulls per alphabet. Changed rule only; the task explicitly changes fresh books and wrong-menu source to frozen921. A27 books76/120 (Huckleberry Finn, Treasure Island); A30 books36190/45046 (Välskärin kertomuksia1, Koti-satuja). All book IDs disjoint from902/919/921 including921 reference books5186/7000. Segmented word-aligned source uses unchanged904 filler and complete36 opening/fork checks.\n\nPlant/key seeds923100000+100000*rule_index+100*A+i, i0..3, rule_index frozen T1/H2/H3/B3/L1. Source seed as given; key seed+1; null seed+10000. Each64-entry menu comprises true six-character opening and63 distinct wrong entries sampled from921 with seed+20000; shuffle seed+30000. Exclude only equality to true prefix before search. Identical menu per plant and paired null.\n\nAll input-only outputs for all plants and nulls in this rule are hash-sealed before any answer file is opened by grading. Same-executor procedural separation, not OS-enforced blindness. Every admitted key is retained, no top-score selection. True-key witnesses get exact independent re-encryption over all9 bodies. Pass peralphabet: all4 plants admit only the true menu entry and contain the planted key; all admitted plaintexts recover>=98% with every residual difference certified in the same ciphertext-equivalence class by a legal-key exact re-encryption; at least3of4 exact plaintext recoveries; all252 wrong entries and256 null entries exhaustive zero; no caps. Exact output supplies trivial residual certificate; no global uniqueness theorem is assumed. Both shapes must pass. Any fail RULE_GATE_FAILS, no Eye run. Caps fail gate and remain UNKNOWN for exclusion. Recovery gate unchanged.\n\nNo Eye input, B2 fit or922 output access. Frozen pins in GATE_FREEZE_{rule}.json; source and code cannot change after plants.\n''')
  frozen=pins();frozen[str(p.relative_to(ROOT))]=sha(p);frozen[str((R/f'CRIB_MODE923_{rule}.md').relative_to(ROOT))]=sha(R/f'CRIB_MODE923_{rule}.md');write(R/f'GATE_FREEZE_{rule}.json',dict(files=frozen,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
  rows=[]
  for A in[27,30]:
   bids=[76,120]if A==27 else[36190,45046]
   for i in range(4):
    seed=923100000+ri*100000+A*100+i;p=f.natural(A,bids[i%2],seed);key=sample(A,seed+1);cipher=encrypt(p['plaintext'],ref.expand(params(key,rule)));p=dict(kind='PLANT',key=key,ciphertext=cipher,**p);q=null.output759(p,seed+10000);true=p['plaintext'][0][:6]
    choices=[e['symbols']for e in menu['alphabets'][str(A)]if e['symbols']!=true];ms=random.Random(seed+20000).sample(choices,63)+[true];random.Random(seed+30000).shuffle(ms);truth_index=ms.index(true)
    for kind,packet in[('PLANT',p),('NULL',q)]:
     case=f'{rule}_{A}_{i}_{kind}';ip=G/f'gate_inputs/{case}.json';ap=G/f'gate_answers/{case}.json';ip.parent.mkdir(exist_ok=True);ap.parent.mkdir(exist_ok=True);assert not ip.exists()and not ap.exists();write(ip,dict(case=case,rule=rule,A=A,ciphertext=packet['ciphertext'],menu=ms));write(ap,dict(packet=packet,true_index=truth_index));rows.append(dict(case=case,input=str(ip.relative_to(G)),input_sha256=sha(ip),answer=str(ap.relative_to(G)),answer_sha256=sha(ap)))
  write(G/f'gate_{rule}_manifest.json',rows);commit.append(dict(rule=rule,manifest_sha256=sha(G/f'gate_{rule}_manifest.json'),rows=rows));checkpoint('stage2_'+rule+'_generation_complete',packets=len(rows))
 write(R/'GATE_INPUT_COMMITMENT.json',commit);charge('stage2_freeze_generation',time.monotonic()-t);checkpoint('stage2_generation_complete',rules=len(commit))

def search():
 checkpoint('stage2_search_before');native=Native()
 for rule in RULES:
  mp=G/f'gate_{rule}_manifest.json'
  if not mp.exists():continue
  checkpoint('stage2_'+rule+'_search_before');t=time.monotonic();sealed=[]
  for p,h in read(R/f'GATE_FREEZE_{rule}.json')['files'].items():assert sha(ROOT/p)==h,('PIN',p)
  for row in read(mp):
   reserve(120+time.monotonic()-t);q=read(G/row['input']);assert sha(G/row['input'])==row['input_sha256'];op=G/f'gate_outputs/{q["case"]}.json';op.parent.mkdir(exist_ok=True);assert not op.exists();out=[]
   for j,crib in enumerate(q['menu']):
    z=native.search(q['ciphertext'],q['A'],rule,crib);z['index']=j;out.append(z)
   write(op,dict(case=q['case'],rule=rule,A=q['A'],searches=out));sealed.append(dict(case=q['case'],sha256=sha(op),entries=len(out)));print(q['case'],'keys',sum(z['count']for z in out),'caps',sum(z['capped']for z in out),flush=True)
   write(R/f'GATE_PROGRESS_{rule}.json',sealed)
  write(R/f'GATE_SEAL_{rule}.json',dict(outputs=sealed,all_rule_outputs_sealed_before_answers=True,manifest_sha256=sha(mp)));charge('stage2_'+rule+'_search',time.monotonic()-t);checkpoint('stage2_'+rule+'_search_complete',packets=len(sealed))
 checkpoint('stage2_search_complete')

def grade():
 checkpoint('stage2_grade_before');t=time.monotonic();out={}
 for rule in RULES:
  sp=R/f'GATE_SEAL_{rule}.json'
  if not sp.exists():continue
  seal=read(sp);assert len(seal['outputs'])==16;rows=[];alphas={}
  for row in read(G/f'gate_{rule}_manifest.json'):
   q=read(G/row['input']);op=G/f'gate_outputs/{q["case"]}.json';z=read(op);assert sha(op)==next(r['sha256']for r in seal['outputs']if r['case']==q['case']);ap=G/row['answer'];assert sha(ap)==row['answer_sha256'];a=read(ap);packet=a['packet'];allre=True;ex=True;accuracy=1.;contains=False
   for r in z['searches']:
    for h in r['hits']:
     assert independent.physical(h['plaintext'],h['key'],rule)==q['ciphertext'],'PHYSICAL_REENCRYPT';allre &= True
     if packet['kind']=='PLANT':
      acc=sum(x==y for x,y in zip(sum(h['plaintext'],[]),sum(packet['plaintext'],[])))/1027;accuracy=min(accuracy,acc);ex &= acc==1;contains |=h['key']==packet['key']and h['plaintext']==packet['plaintext']
   counts=[r['count']for r in z['searches']];shared=[r['shared_count']for r in z['searches']];caps=sum(r['capped']for r in z['searches']);isplant=packet['kind']=='PLANT';wrong=sum(v for j,v in enumerate(counts)if j!=a['true_index'])if isplant else 0
   success=isplant and contains and counts[a['true_index']]>0 and shared[a['true_index']]==counts[a['true_index']]and accuracy>=.98 and not caps and not wrong
   rows.append(dict(case=q['case'],A=q['A'],kind='PLANT'if isplant else'NULL',count=sum(counts),shared_count=sum(shared),wrong_keys=wrong,caps=caps,true_key_present=contains,all_admitted_exact=ex if isplant else None,min_accuracy=accuracy if isplant else None,all_independently_reencrypt=allre,success=success,entries=64))
  for A in[27,30]:
   ps=[r for r in rows if r['A']==A and r['kind']=='PLANT'];ns=[r for r in rows if r['A']==A and r['kind']=='NULL'];passed=sum(r['success']for r in ps)==4 and sum(r['all_admitted_exact']for r in ps)>=3 and not sum(r['count']+r['caps']for r in ns)
   alphas[str(A)]=dict(passed=passed,successful_plants=sum(r['success']for r in ps),exact_plants=sum(r['success']and r['all_admitted_exact']for r in ps),wrong_entries=252,wrong_keys=sum(r['wrong_keys']for r in ps),null_entries=256,null_keys=sum(r['count']for r in ns),caps=sum(r['caps']for r in ps+ns),shapes=['OPEN_6','OPEN_SHARED_6'])
  out[rule]=dict(label='CRIB_GATE_PASSES'if all(a['passed']for a in alphas.values())else'RULE_GATE_FAILS',alphabets=alphas,rows=rows)
 write(R/'GATE.json',out);charge('stage2_independent_grade',time.monotonic()-t);checkpoint('stage2_complete',labels={r:v['label']for r,v in out.items()})
if __name__=='__main__':{'generate':generate,'search':search,'grade':grade}[sys.argv[1]]()
