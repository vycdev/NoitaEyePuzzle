import hashlib,json,random,subprocess,importlib.util
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path
OUT=Path(__file__).resolve().parent; ROOT=OUT.parents[2]
SOLVER=ROOT/'results/fixed_insertion_exact_v2/solver.py'; CLANG=Path('C:/Program Files/LLVM/bin/clang++.exe')
N=83; M=[20,26,30,20,26,30]; K=[0,20,41,41,62,82]; LS=[98,102,117,101,136,123,118,119]; SEEDS=list(range(2026100900,2026100906)); OSEEDS=list(range(2026100910,2026100916)); ALPH='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(name,obj):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,indent=2);f.write('\n')
def encrypt(deck,k,key,plain):
 d=deck[:];o=[]
 for ch in plain:
  q=d[key[ch]];o.append(q);d.pop(key[ch]);d.insert(k,q)
 return o
def main():
 spec=importlib.util.spec_from_file_location('pinned_solver',SOLVER);solver=importlib.util.module_from_spec(spec);spec.loader.exec_module(solver)
 # Tiny affine check against literal ranks before freezing the menu.
 deck=list(range(83));random.Random(17).shuffle(deck);key={'A':19,'B':2,'C':71,'D':44}; tiny=['ABCDABCD','ACBDACBD'];cipher=[encrypt(deck,41,key,b) for b in tiny];pivot=cipher[0][0];labels,forms=solver.exprs(cipher[0],83);d=deck[:];q=d.pop(key['A']);d.insert(41,q);bits=[int(d.index(x)<41) for x in labels];checked=0
 for cb,pb in zip(cipher,tiny):
  _,fs=solver.exprs(cb,83)
  for ch,f in zip(pb,fs):
   if f:
    a,co=f;assert 2*a+sum(co.values())==82
    assert a+sum(co.get(x,0)*bits[j] for j,x in enumerate(labels))==key[ch];checked+=1
 pins={p.name:sha(p) for p in [Path(__file__),OUT/'search.cpp',SOLVER]};tmp=OUT/'compiler_tmp';tmp.mkdir(exist_ok=True)
 import os
 env=dict(os.environ,TEMP=str(tmp),TMP=str(tmp))
 compiled=subprocess.run([str(CLANG),'-std=c++17','-O2',str(OUT/'search.cpp'),'-o',str(OUT/'search.exe')],capture_output=True,text=True,env=env)
 save('COMPILE.json',{'returncode':compiled.returncode,'stdout':compiled.stdout,'stderr':compiled.stderr})
 if compiled.returncode:raise RuntimeError('compile failed; preserve this attempt')
 menu={'N':83,'planted_k':K,'inventories':M,'plant_seeds':SEEDS,'optimizer_seeds':OSEEDS,'body_lengths':LS,'alphabet':ALPH,'deck':'shuffle 0..82 with seeded RNG','ranklist':'[0,82]+sample(1..81,m-2), then shuffle; zip alphabet prefix','bodies':'8 independent A+uniform alphabet-prefix bodies; reset common deck for each','optimizer':'8 restarts x 100000 proposals; fair iid bit initialization; proposal 1/2 single flip, otherwise swap opposite bits when both exist and else flip; T=6*(1/120)^(step/99999)','objective':'events outside top m occupied ranks + 0.01*occupied ranks','input':'only N, m, event count, coefficient rows; no k/deck/plaintext'}
 save('STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'source_pins':pins,'compiler':'C:/Program Files/LLVM/bin/clang++.exe','menu':menu,'affine_literal_selfcheck':{'events_checked':checked,'result':'PASS'}})
 save('EXECUTION.json',{'utc':datetime.now(timezone.utc).isoformat(),'pins':pins,'binary_sha256':sha(OUT/'search.exe'),'status':'frozen before control generation'})
 controls=[]
 for i,(seed,m,k) in enumerate(zip(SEEDS,M,K)):
  rng=random.Random(seed);deck=list(range(N));rng.shuffle(deck);ranklist=[0,82]+rng.sample(range(1,82),m-2);rng.shuffle(ranklist);key=dict(zip(ALPH[:m],ranklist));bodies=['A'+''.join(rng.choice(ALPH[:m]) for _ in range(n-1)) for n in LS];ciphers=[encrypt(deck,k,key,b) for b in bodies]
  coverage=len(set(x for cb in ciphers for x in cb)); literal_count=0
  for body,cb in zip(bodies,ciphers):
   d=deck[:]; replay=[]
   for ch in body:
    label=d[key[ch]]; replay.append(label); d.pop(key[ch]); d.insert(k,label)
   assert replay==cb; literal_count+=len(body)-1
  controls.append({'index':i,'seed':seed,'k':k,'m':m,'deck':deck,'key':key,'bodies':bodies,'ciphers':ciphers,'literal_postfirst_events':literal_count,'observed_cipher_label_coverage':coverage,'full_83_coverage':coverage==83})
 save('CONTROLS.json',controls)
 prepared=[]
 for c in controls:
  rows=[]
  for cb,b in zip(c['ciphers'],c['bodies']):
   labels,forms=solver.exprs(cb,83)
   for ch,f in zip(b,forms):
    if f is None:continue
    a,co=f;assert 2*a+sum(co.values())==82;rows.append(([co.get(label,0) for label in labels],ch,a,co,labels))
  postdeck=c['deck'][:]; pivot_label=postdeck.pop(c['key']['A']); postdeck.insert(c['k'],pivot_label); truebits=[int(postdeck.index(label)<c['k']) for label in labels]
  literal_rank_checks=0
  for row,ch,a,co,rowlabels in rows:
   literal_rank=a+sum(co.get(label,0)*truebits[j] for j,label in enumerate(rowlabels)); assert literal_rank==c['key'][ch]; literal_rank_checks+=1
  unique=list(dict.fromkeys(tuple(r[0]) for r in rows));i=c['index'];inp=OUT/f'case_{i:02d}.txt';out=OUT/f'case_{i:02d}_search.json'
  with inp.open('x',encoding='ascii',newline='\n') as f:f.write(f'83 {c["m"]} {len(unique)}\n');f.writelines(' '.join(map(str,r))+'\n' for r in unique)
  prepared.append((c,rows,unique,inp,out))
 save('PRECOMPUTE.json',{'literal_postfirst_replay_event_counts':[c['literal_postfirst_events'] for c in controls],'planted_affine_literal_rank_checks':[len(x[1]) for x in prepared],'row_counts':[len(x[2]) for x in prepared],'input_sha256':[sha(x[3]) for x in prepared],'coverage':[x[0]['observed_cipher_label_coverage'] for x in prepared]})
 selected=[]
 for i,(c,rows,unique,inp,out) in enumerate(prepared):
  p=subprocess.run([str(OUT/'search.exe'),str(inp),str(OSEEDS[i]),str(out),str(c['m'])],capture_output=True,text=True)
  if p.returncode:
   save(f'case_{i:02d}_FAILURE.json',{'returncode':p.returncode,'stdout':p.stdout,'stderr':p.stderr});raise RuntimeError('optimizer failed; preserve attempt')
  s=json.loads(out.read_text());b=s['side_bits'];assert len(b)==82 and set(b)<={0,1};selected.append({'index':i,'seed':c['seed'],'optimizer_seed':OSEEDS[i],'bits':b,'reported_k':sum(b),'support':s['best_support'],'input_sha256':sha(inp),'output_sha256':sha(out)})
 save('SELECTIONS.json',{'selections':selected,'status':'all six selections frozen before truth comparison'})
 verdict=[]
 for (c,rows,unique,inp,out),s in zip(prepared,selected):
  bits=s['bits'];pr=[];tr=[]
  for row,ch,a,co,labels in rows:pr.append(a+sum(co.get(label,0)*bits[j] for j,label in enumerate(labels)));tr.append(c['key'][ch])
  pred_counts=Counter(pr);top=sorted(pred_counts,key=lambda x:(-pred_counts[x],x))[:c['m']];uniqpred=[(82+sum(row[j]*(2*bit-1) for j,bit in enumerate(bits)))//2 for row in unique];uc=Counter(uniqpred);utop=sorted(uc,key=lambda x:(-uc[x],x))[:c['m']];deck=c['deck'][:];pivot=deck.pop(c['key']['A']);deck.insert(c['k'],pivot);truth=[int(deck.index(label)<c["k"]) for label in range(83) if label!=pivot];correct=sum(x==y for x,y in zip(bits,truth));mirror=82-correct;rankcorrect=sum(x==y for x,y in zip(pr,tr));rankmirror=sum(82-x==y for x,y in zip(pr,tr))
  verdict.append({'index':c['index'],'planted_k':c['k'],'recovered_k':sum(bits),'recovered_k_up_to_global_mirror':min(sum(bits),82-sum(bits)),'true_k_up_to_mirror':min(c['k'],82-c['k']),'side_bits_correct_up_to_mirror':max(correct,mirror),'exact_side_recovery_up_to_mirror':correct in (0,82),'full_83_label_coverage':c['full_83_coverage'],'observed_label_coverage':c['observed_cipher_label_coverage'],'eligible_events':len(rows),'unique_coefficient_rows':len(unique),'exact_rank_events_up_to_global_mirror':max(rankcorrect,rankmirror),'event_rank_support':len(pred_counts),'event_rows_outside_top_m':len(pr)-sum(pred_counts[x] for x in top),'unique_row_rank_support':len(uc),'unique_rows_outside_top_m':len(unique)-sum(uc[x] for x in utop),'unique_support_within_m':len(uc)<=c['m'],'objective_score':len(unique)-sum(uc[x] for x in utop)+0.01*len(uc)})
 save('RESULT.json',{'status':'COMPLETED_PROSPECTIVE_SYNTHETIC_CALIBRATION','cases':verdict,'full_83_coverage_count':sum(x['full_83_label_coverage'] for x in verdict),'exact_rank_count':sum(x['exact_rank_events_up_to_global_mirror']==x['eligible_events'] for x in verdict),'limits':['positive calibration only; no null controls','relaxed rank objective can accept inconsistent ranks for repeated plaintext symbols','no first-occurrence constraints, injectivity, full key recovery, or literal complete witness','fixed finite six-plant menu and eight restarts; failure is UNKNOWN, not exclusion'],'decision':'This calibration can establish prospective optimizer recovery behavior on the frozen synthetic menu only; it does not validate exclusion of any unknown/actual case.'})
if __name__=='__main__':main()


