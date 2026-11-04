"""Frozen blank-field owner gates for this Noita puzzle; no Eye input access."""
from sf1028_common import *
from sf1028_menu import entries,skeleton,signature,input_file,accepts
from sf1028_constructor import make_return
from sf1028_nulls import null904
from sf1028_null959 import certificate as null_certificate
from sf1028_plants import PAIRS
from sf1028_controls import verify,parse
from sf1028_certificate import certificate,passes

def freeze():
 clock('stage3_freeze_start');assert not(R/'GATE_FREEZE1028.json').exists()and not any((G/'answers').glob('GATE*')),'one-shot gate freeze must precede every fresh plant';assert any(r['stage']=='stage2_done'for r in records(R/'CLOCK1028.jsonl'));assert read(R/'FRESHNESS_BEFORE_GATE1028.json')['passed']and read(R/'PILOT_AUDIT1028.json')['passed'];p=read(R/'PRUNE1028.json');assert read(R/'CONTROLS1028.json')['passed'];pilot=read(R/'PILOT1028.json');allowed=[int(A)for A,r in p['selected'].items()if r]
 allowed.sort(key=lambda A:(-['F1','F3','F3S'].index(p['selected'][str(A)]),-next(a['recoveries']for a in pilot['arms']if a['A']==A and a['rung']==p['selected'][str(A)]),next(a['seconds']for a in pilot['arms']if a['A']==A and a['rung']==p['selected'][str(A)]),A))
 assert allowed,'no pilot-qualified alphabet'
 write(R/'GATE_FREEZE1028.json',dict(input_scope_deviation_sha256=sha(R/'INPUT_SCOPE_DEVIATION1028.json'),alphabets=allowed,alphabet_order_rule='larger qualifying rung,then more pilot recoveries,then lower pilot wall time,then A',rungs=p['selected'],C=600,gate_seconds=3600,second_gate_start_before_awake_seconds=8100,research_deadline_seconds=10200,stage_deadline_seconds=11100,books=read(R/'RESERVATIONS1028.json')['fresh_books'],engine_sha256=sha(G/'engine'),menus1026_sha256=p['menus_sha256'],prune_sha256=sha(R/'PRUNE1028.json'),scripts={str(s.relative_to(ROOT)):sha(s)for s in sorted((ROOT/'scripts').glob('sf1028_*.py'))if s.name not in ['sf1028_close.py','sf1028_recount.py','sf1028_checkpoint.py','sf1028_regenerate.py']},menu_hashes={str(A):sha(G/f'MENU_A{A}_{p["selected"][str(A)]}.json')for A in allowed},positive_draw='uniform effective real skeleton entry, then first real original label supplies plant constants;20 distinct effectively different wrong skeletons chosen uniformly excluding true rank;sorted21 guesses;4 independent fresh books',construction='unchanged1017 return-conditioned constructor and full keyword/naming priors;no source prior supplied to solver',seeds=dict(hidden='1028300000+100*A+i',source='1028310000+100*A+i',nulls='1028400000+100*A+4*i+k',eye_nulls='1028900000+4*j+i'),gate_rule='>=3/4 >=1007/1027;all residuals certified by1011checker;all9bodies exact physical reencryption;248 negatives exhaustively empty;unknown is not empty',eye_alphabet_order='after each passing gate, prioritize its one conditional Eye sweep;second gate optional and starts only before135minutes',order='4 true positives first,stop after2no-witness positives or60machine minutes including construction;then80wrong and168null calls;stronger pilot alphabet first',selection='lexicographic(w,q) over complete emitted witnesses from all21 guesses;no language selection;incomplete positive census disclosed',seal='output hashes written before any answer-file grading read;procedural separation',eye_rule='only alphabet gate pass;4 independently certified959Eye-parent nulls exhaust complete frozen rung menu before oneEye menu;40machine minutes including build;global budget still applies;no unrun or capped range empty'))
 clock('stage3_gate_frozen',alphabets=allowed)
def checkfreeze():
 f=read(R/'GATE_FREEZE1028.json');p=read(R/'GATE_FREEZE_PUSHED1028.json');assert p['pushed_before_plants']and p['freeze_sha256']==sha(R/'GATE_FREEZE1028.json')
 assert sha(G/'engine')==f['engine_sha256']
 for n,h in f['scripts'].items():assert sha(ROOT/n)==h,n
 for A in f['alphabets']:assert sha(G/f'MENU_A{A}_{f["rungs"][str(A)]}.json')==f['menu_hashes'][str(A)]
 return f

def prepare(A,f):
 rung=f['rungs'][str(A)];menu=read(G/f'MENU_A{A}_{rung}.json');real=[e for e in menu if any(l['kind']=='real'for l in e['labels'])];original=entries(A);books=[b for b in f['books']if b['A']==A];assert len(books)==4;jobs=[];partition={};seals=[];certs=[]
 for i,book in enumerate(books):
  check(620);rng=random.Random(1028300000+100*A+i);true=rng.choice(real);label=next(l for l in true['labels']if l['kind']=='real');entry=next(e for e in original if e['id']==label['id']and e['family']==label['family']and e['kind']=='real');src=ROOT/book['path'];assert sha(src)==book['normalized_sha256'];ans,ct=make_return(entry,src.read_text(),A,1028310000+100*A+i);assert accepts(ans['text'],true);idx=true['rank'];ans.update(book=book['book'],hidden_index=idx,rung=rung);path=G/'answers'/f'GATE_A{A}_{i}.json';assert not path.exists();write(path,ans);seals.append(dict(path=str(path.relative_to(ROOT)),sha256=sha(path)));partition[str(i)]=idx
  indices=sorted(rng.sample([e['rank']for e in menu if e['rank']!=idx],20)+[idx]);parents=[(f'p{i}',ct)]
  for k in range(2):
   nul,cert=null904(ct,1028400000+100*A+4*i+k,PAIRS);assert nul is not None,cert;cc=null_certificate(ct,nul,cert['permutation'],extra_pairs=PAIRS);assert all(v for key,v in cc['checks'].items()if key not in ['labels','nontrivial_change']);certs.append(dict(plant=i,null=k,production=cert,independent=cc));parents.append((f'n{i}_{k}',nul))
  for tag,cipher in parents:
   for index in indices:jobs.append(dict(name=f'GATE_A{A}_{tag}_m{index:03}',A=A,tag=tag,plant=i,index=index,entry=menu[index],ct=cipher))
 write(G/f'GATE_A{A}_JOBS1028.json',jobs);write(G/f'GATE_A{A}_PARTITION1028.json',partition);write(R/f'GATE_INPUT_SEAL_A{A}_1028.json',dict(answers=seals,jobs_sha256=sha(G/f'GATE_A{A}_JOBS1028.json'),sealed_before_calls=True));write(R/f'GATE_NULL_CERTIFICATES_A{A}_1028.json',certs);return jobs,partition

def grade(A,jobs,rows,halt,used):
 write(R/f'GATE_OUTPUT_SEAL_A{A}_1028.json',dict(outputs=[dict(name=r['name'],sha256=r['output_sha256'])for r in rows],sealed_before_answer_read=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));grades=[];negs=[]
 for i in range(4):
  ans=read(G/'answers'/f'GATE_A{A}_{i}.json');positive=[r for r in rows if r['tag']==f'p{i}'];hs=[dict(call=r['name'],**h)for r in positive for h in records(ROOT/r['output'])if 'q'in h];hs.sort(key=lambda h:(h['w'],h['q']));c=certificate(hs[0],ans,next(j['ct']for j in jobs if j['name']==hs[0]['call']),A)if hs else None
  neg=[r for r in rows if r['plant']==i and(r['tag']!=f'p{i}'or r['index']!=ans['hidden_index'])];negs+=neg;grades.append(dict(plant=i,book=ans['book'],passed=bool(c and passes(c)),correct=c['correct']if c else None,keys=len(hs),certificate=c,selected_call=hs[0]['call']if hs else None))
 ok=len(rows)==252 and sum(g['passed']for g in grades)>=3 and len(negs)==248 and all(r['exhaustive']and not r['hits']for r in negs)
 return dict(A=A,passed=ok,status='PASS'if ok else halt or'FAIL',calls=len(rows),remaining_calls=252-len(rows),plant_passes=sum(g['passed']for g in grades),grades=grades,negative_calls=len(negs),negative_empty=sum(r['exhaustive']and not r['hits']for r in negs),negative_keys=sum(r['hits']for r in negs),negative_caps=sum(not r['exhaustive']for r in negs),caps=sum(not r['exhaustive']for r in rows),keys=sum(r['hits']for r in rows),seconds=used)

def run(A):
 clock('stage3_gate_start',A=A);f=checkfreeze();assert A in f['alphabets'];old=read(R/'GATE1028.json')if(R/'GATE1028.json').exists()else dict(arms=[]);assert all(a['A']!=A for a in old['arms']);assert len(old['arms'])<2
 if old['arms']:assert elapsed()<8100,'second gate start deadline'
 start=time.monotonic();jobs,partition=prepare(A,f);rows=[];halt=None;positives=[next(j for j in jobs if j['tag']==f'p{i}'and j['index']==partition[str(i)])for i in range(4)];queue=positives+[j for j in jobs if j not in positives];empty=0
 for j in queue:
  if time.monotonic()-start+620>=3600 or elapsed()+620>=10200:halt='60_MINUTE_OR_MACHINE_RESEARCH_DEADLINE';break
  clock('stage3_gate_before_call',name=j['name']);ip=input_file(j['name'],j['ct'],j['entry'],A,cap=600);s,hs=execute(j['name'],ip,A,cap=600);verify(hs,parse(ip));rows.append(dict(tag=j['tag'],plant=j['plant'],index=j['index'],**s));write(G/f'GATE_A{A}_ROWS1028.json',rows)
  if len(rows)<=4:
   empty+=not bool(hs)
   if empty>=2:halt='TWO_NO_WITNESS_POSITIVES';break
 arm=grade(A,jobs,rows,halt,time.monotonic()-start);old['arms'].append(arm);old['authorized']=[a['A']for a in old['arms']if a['passed']];write(R/'GATE1028.json',old);clock('stage3_gate_done',A=A,passed=arm['passed'],calls=arm['calls'],status=arm['status']);return arm
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 elif sys.argv[1]=='mark_pushed':write(R/'GATE_FREEZE_PUSHED1028.json',dict(pushed_before_plants=True,freeze_sha256=sha(R/'GATE_FREEZE1028.json'),commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()))
 else:run(int(sys.argv[1]))
