from bf1080_solver import *
import ijson,numpy as np
def stream(p):
 with Path(p).open('rb')as f:yield from ijson.items(f,'classes.item',use_float=True)
def ct_from_native(p):
 lines=Path(p).read_text().splitlines();b=int(lines[0]);return [list(map(int,x.split()[1:]))for x in lines[1:1+b]]
def old_ranking(path,label):
 """Rank every saved1076class with its byte-identical frozen scorer."""
 ip=G/f'outputs/{label}.old_score_input.txt';sp=G/f'outputs/{label}.old_scores.txt'
 if not sp.exists():
  with ip.open('w')as f:
   f.write(str(len(L))+' '+' '.join(map(str,L))+'\n')
   for c in stream(path):
    for v in c['variants']:f.write(c['core']+' '+v['first']+'\n')
  with ip.open()as f,sp.open('w')as g:subprocess.run([str(G/'score'),str(OG/'selector27.bin'),'27','5'],stdin=f,stdout=g,check=True)
 return sp
def compare_old(row,out):
 path=ROOT/row['call']['output']['path'];label=f'compare_{row["model"]}_{row["case"]}';sp=old_ranking(path,label);top=[];above=0;contained=0;classes=0;variants=0;fifth=out['classes'][-1]['log_likelihood']if len(out['classes'])==TOP else -math.inf;returned={c['core']for c in out['classes']}
 with sp.open()as f:
  for c in stream(path):
   classes+=1;best=None
   for vi,v in enumerate(c['variants']):
    score=float(next(f));variants+=1
    if best is None or score>best[0]:
     pt=class_plain(c,v);text=''.join(chr(97+x)for x in sum(pt,[]));best=(score,text,v['representative'])
    elif score==best[0]:
     pt=class_plain(c,v);text=''.join(chr(97+x)for x in sum(pt,[]))
     if text<best[1]:best=(score,text,v['representative'])
   val,text,solution=best
   if val>fifth:above+=1;contained+=c['core']in returned
   if len(top)<TOP or(-val,text)<(-top[-1]['log_likelihood'],top[-1]['text']):
    top.append(dict(core=c['core'],text=text,log_likelihood=val,solution=solution));top.sort(key=lambda z:(-z['log_likelihood'],z['text']));top=top[:TOP]
  assert not f.read().strip()
 op=G/f'outputs/{label}.top5.json';write(op,dict(classes=top))
 if row['call']['status']=='COMPLETE':
  assert [{k:c[k]for k in ['core','text','log_likelihood','solution']}for c in out['classes']]==top,(label,'COMPLETE_TOPK_DISAGREEMENT')
 else:assert contained==above,(label,above,contained)
 return dict(previous_status=row['call']['status'],previous_classes=classes,previous_variants=variants,complete_top5_equal=row['call']['status']=='COMPLETE',prefix_above_fifth=above,prefix_above_fifth_contained=contained,reference_top5=pin(op),frozen_scores=pin(sp))
def tiny():
 clock('stage1_reduced_before');table=G/'tiny_selector.bin';old=np.memmap(OG/'selector27.bin',dtype='<f8',mode='r');offset=0
 with table.open('wb')as f:
  for n in range(1,6):
   t=np.asarray(old[offset:offset+27**n]).reshape((27,)*n);np.ascontiguousarray(t[(slice(0,3),)*n],dtype='<f8').ravel().tofile(f);offset+=27**n
 rows=[]
 for mi,m in enumerate(MODELS):
  for ci in range(2):
   rng=random.Random(1080100000+100*mi+ci);k=sizes(m,7)[0];key=[rng.randrange(k),rng.randrange(k),rng.randrange(7)];pt=[[rng.randrange(3)for _ in range(n)]for n in [17,14]];naming=list(range(7));rng.shuffle(naming);rank,_=encode(m,key,pt,n=7,a=3);ct=[[naming[x]for x in row]for row in rank]
   packet='2\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in ct)+'\n';oracle=json.loads(subprocess.check_output([str(G/'tiny'),str(mi),'7','3'],input=packet,text=True));classes={};lp=np.fromfile(table,dtype='<f8');offs=[0,0,3,12,39,120]
   for u,v,q,*iv in oracle:
    text=decode(m,ct,dict(key=[u,v,q],inverse=iv),3,7);core=coreof(text);flat=''.join(chr(97+x)for x in sum(text,[]));score=0.
    for body in text:
     context=0
     for t,ch in enumerate(body):
      n=min(5,t+1);context=(context*3+ch)%(3**n);score+=float(lp[offs[n]+context])
    if core not in classes or(-score,flat)<(-classes[core][0],classes[core][1]):classes[core]=(score,flat)
   expected=sorted(classes.values(),key=lambda z:(-z[0],z[1]))[:TOP]
   for tight in [False,True]:
    out,call=solve(m,ct,f'tiny_{m}_{ci}_{int(tight)}',n=7,a=3,framing=False,tight=tight,table=table,order=5);assert out['status']=='CERTIFIED_TOPK';verify(m,ct,out,3,7)
    assert [(z['log_likelihood'],z['text'])for z in out['classes']]==expected,(m,ci,tight)
    rows.append(dict(model=m,case=ci,tight=tight,oracle_keys=len(oracle),oracle_classes=len(classes),all_5040_label_permutations=True,topk_exact=True,call=call))
   bad=copy.deepcopy(ct);bad[0][1]=bad[0][0];packet='2\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in bad)+'\n';empty=json.loads(subprocess.check_output([str(G/'tiny'),str(mi),'7','3'],input=packet,text=True));assert not empty
   out,call=solve(m,bad,f'tiny_empty_{m}_{ci}',n=7,a=3,framing=False,tight=False,table=table,order=5);assert out['status']=='EMPTY';rows.append(dict(model=m,case=ci,emptiness_equal=True,oracle_all_label_permutations=True,call=call))
  rng=random.Random(1080110000+mi);k=sizes(m)[0];key=[rng.randrange(k),rng.randrange(k),rng.randrange(83)];pt=[[rng.randrange(27)for _ in range(n)]for n in L];ct=physical(m,key,pt);assert literal_decode(m,key,ct)==pt
  badclock=[(key[0]+1)%k,*key[1:]];assert literal_decode(m,badclock,ct)!=pt
  badreset=[*key[:2],ct[0][0]];assert literal_decode(m,badreset,ct)is None
  bad=copy.deepcopy(ct);bad[0].pop();out,call=solve(m,bad,'fault_frame_'+m,tight=False);assert out['status']=='EMPTY'
  rows.append(dict(model=m,supplied_key_characters=sum(L),three_faults_miss=['wrong_clock','reset_equals_first_emission','truncated_body'],framing_fault_call=call))
 write(R/'REDUCED_ORACLES1080.json',dict(status='PASS',rows=rows,selector_subset=pin(table),oracle=pin(ROOT/'scripts/fn1074_tiny.cpp')));clock('stage1_reduced_complete')
def engineering():
 clock('stage1_saved_before');rows=[];capped=read(OLD/'ENUM1076.json')['rows'];tight=False
 for row in capped:
  ct=ct_from_native(ROOT/row['call']['input']['path']);out,call=solve(row['model'],ct,f'saved_{row["model"]}_{row["case"]}',tight=False);legal=verify(row['model'],ct,out)
  if out['status']=='UNRESOLVED':
   out,call2=solve(row['model'],ct,f'saved_tight_{row["model"]}_{row["case"]}',tight=True);legal=verify(row['model'],ct,out);call['tighter_retry']=call2;active=call2;tight=True
  else:active=call
  comparison=compare_old(row,out)if out['status']=='CERTIFIED_TOPK'else dict(status='UNRESOLVED_NO_TOPK_CREDIT')
  rows.append(dict(model=row['model'],case=row['case'],prior_complete=row['call']['status']=='COMPLETE',call=call,active_call=active,legal_reencrypted_classes=legal,comparison=comparison))
  write(R/'SAVED_CONTROLS1080.json',dict(status='IN_PROGRESS',rows=rows));print('SAVED',row['model'],row['case'],active['status'],active['seconds'],flush=True)
 complete=[z for z in rows if z['prior_complete']];cappedrows=[z for z in rows if not z['prior_complete']];weak=sum(z['active_call']['status']=='UNRESOLVED'for z in cappedrows)>4
 assert len(complete)==8 and len(cappedrows)==8
 assert all(z['comparison'].get('complete_top5_equal')for z in complete),'EXHAUSTED_CASE_NOT_CERTIFIED'
 write(R/'SAVED_CONTROLS1080.json',dict(status='BESTFIRST_WEAK'if weak else'PASS',rows=rows,complete_agreement=sum(z['comparison'].get('complete_top5_equal',False)for z in complete),capped_certified=sum(z['active_call']['status']=='CERTIFIED_TOPK'for z in cappedrows),capped_unresolved=sum(z['active_call']['status']=='UNRESOLVED'for z in cappedrows)))
 write(R/'IMPLEMENTATION1080.json',dict(status='FROZEN_BEFORE_PLANTS',production_tight_bound=tight,source=pin(ROOT/'scripts/bf1080_search.cpp'),binary=pin(G/'search'),wrapper=pin(ROOT/'scripts/bf1080_solver.py'),K=TOP,cap_seconds=CAP,build=pin(R/'BUILD1080.json'),bound='Independent exact maxima of each ngram over relaxed local source domains; for Cartesian product>4096 retain exact maximum over unrestricted context and allowed output letter. All bounds upward rounded with conservative sequential-sum roundoff allowance.',tighter_bound='Per-body suffix-state max-product DP,200000transition fallback to initial bound; shared naming/clock/q constraints relaxed, never invented pruning.',canonical='Original1076 clock/MRV/value/q trace; equal scores kept until every competitive node exhausted.',parent_containment='Exact all-clock free-naming CSP with every source symbol fixed to parent text; no source-name transport assumption.',no_new_plants=True))
 clock('stage1_saved_complete',complete_agreement=8,capped_certified=sum(z['active_call']['status']=='CERTIFIED_TOPK'for z in cappedrows),weak=weak)
def known_controls():
 clock('parent_containment_controls_before');rows=[]
 for mi,m in enumerate(MODELS):
  rng=random.Random(1080120000+mi);k=sizes(m,7)[0];key=[rng.randrange(k),rng.randrange(k),rng.randrange(7)];pt=[[rng.randrange(3)for _ in range(n)]for n in [15,12]];naming=list(range(7));rng.shuffle(naming);rank,_=encode(m,key,pt,n=7,a=3);ct=[[naming[x]for x in r]for r in rank];packet='2\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in ct)+'\n';oracle=json.loads(subprocess.check_output([str(G/'tiny'),str(mi),'7','3'],input=packet,text=True));texts=set()
  for u,v,q,*iv in oracle:texts.add(canon(decode(m,ct,dict(key=[u,v,q],inverse=iv),3,7)))
  for ci in range(3):
   given=copy.deepcopy(pt)
   if ci:given[ci-1][-1]=(given[ci-1][-1]+1)%3
   exists=canon(given)in texts;o,c=solve(m,ct,f'known_{m}_{ci}',n=7,a=3,framing=False,tight=False,table=G/'tiny_selector.bin',order=5,given=given);assert(o['status']=='CERTIFIED_TOPK')==exists and o['status']!='UNRESOLVED';verify(m,ct,o,3,7)
   if exists:assert plaintext(o['classes'][0],list(map(len,ct)))==given
   rows.append(dict(model=m,case=ci,oracle_parent_exists=exists,exact_containment_equal=True,call=c))
 write(R/'PARENT_CONTAINMENT_CONTROLS1080.json',dict(status='PASS',rows=rows));clock('parent_containment_controls_complete')
def preservation():
 clock('readonly_preservation_before');rows=[]
 for row in read(OLD/'ENUM1076.json')['rows']:
  for k in ['input','output']:
   p=row['call'][k];assert sha(ROOT/p['path'])==p['sha256'];rows.append(p)
 for p in read(R/'PINS1080.json')['files']+read(R/'PINS1080.json')['selectors']:
  assert sha(ROOT/p['path'])==p['sha256'];rows.append(p)
 write(R/'READONLY_PRESERVATION1080.json',dict(status='PASS',files=rows,old_saved_inputs_outputs=32,old_sources_pins_unchanged=True));clock('readonly_preservation_complete',files=len(rows))
def replay():
 clock('stage1_historical_empty_before');rows=[]
 for a,base in [(27,OLD),(30,OLD/'finnish/cohorts/WEAVE3')]:
  refs=[read(base/'EYE_CLASS_SEAL1076.json')['rows'][0]['call']]+[z['call']for z in read(base/'NULLS1076.json')['rows']]
  for i,old in enumerate(refs):
   ct=ct_from_native(ROOT/old['input']['path']);out,call=solve('WEAVE3',ct,f'historical_{a}_{i}',a=a);assert out['status']=='EMPTY',('HISTORICAL_EMPTY_DISAGREEMENT',a,i)
   rows.append(dict(a=a,kind='parent'if i==0 else'null',case=i,prior_input=old['input'],prior_output=old['output'],call=call))
 write(R/'HISTORICAL_REPLAY1080.json',dict(status='PASS',rows=rows,parent_empty=2,null_empty=8,coverage='Replay only;no new chart/actual-input inference or recovery authorization.'))
 clock('stage1_complete',parent_empty=2,null_empty=8);checkpoint('exact saved rankings, reduced oracles, faults and historical empty replays')
if __name__=='__main__':globals()[sys.argv[1]]()
