"""Fresh four-book owner gates for the prepared A4 form menus."""
from m74g_1014_common import *
from m74g_1014_forms import FAMILIES
from m74g_1014_plants import menu_plant,PAIRS
from m74g_1014_search import ladder
from m74g_1014_nulls import generate
from m74g_1014_physical import replay,decode

def entries(A):
 es=[]
 for f in FAMILIES:
  m=read(G/f'menu_{f["id"]}_A{A}.json')
  for kind in ['real','D1','D2']:
   for e in m[kind]:es.append(dict(e,family=f['id']))
 assert len(es)==408
 return es

def legal(h,A,model='M61_A4'):
 return sorted(h['q'])==list(range(83))and len(h['w'])==4 and all(type(a)is int and 0<=a<A for a in h['w'])and(model=='CL'or h['w'][2:]==[0,0])

def certify(selected,ans,ct,A,model='M61_A4'):
 if selected is None:return dict(correct=0,total=1027,certified=False,exact=False,residual=[])
 assert legal(selected,A,model)and legal(ans,A,model)
 assert list(map(len,selected['text']))==L and list(map(len,ans['text']))==L
 for h in [selected,ans]:
  assert all(0<=a<A for b in h['text']for a in b)
  assert replay(model,h['w'],h['q'],h['text'],ct,A)==1027
  assert decode(model,h['w'],h['q'],ct,A)==h['text']
 residual=[[b,t,x,y]for b,(u,v)in enumerate(zip(ans['text'],selected['text']))for t,(x,y)in enumerate(zip(u,v))if x!=y]
 return dict(correct=1027-len(residual),total=1027,certified=True,exact=not residual,residual=residual,selected_key=dict(w=selected['w'],q=selected['q']),planted_key_sha256=digest([ans['w'],ans['q']]),ciphertext_sha256=digest(ct),proof='Two complete legal keys independently decode and reencrypt all nine bodies to identical ciphertext; selected key is a full alternative-key certificate for every listed residual.')

def main():
 clock('stage1_gate_before');assert read(R/'GATE_PUSHED1014.json')['pushed_before_plants'];result=[]
 for A in [27,30]:
  clock('stage1_alphabet_before',A=A)
  books=[b for b in read(R/'RESERVATIONS1014.json')['books']if b['A']==A]
  if len(books)<4:result.append(dict(A=A,passed=False,status='NO_FOUR_FRESH_BOOKS'));continue
  es=entries(A);real=[e for e in es if e['kind']=='real'];contexts=[];certs=[]
  for i,b in enumerate(books):
   hidden=random.Random(1012300000+10000*A+i).randrange(len(real))
   ans,ct=menu_plant(real[hidden],(ROOT/b['path']).read_text(),A,1012310000+10000*A+i)
   ans.update(book=b['book'],truth_entry=real[hidden]['id']);name=f'GATE_A{A}_p{i}'
   write(G/'answers'/(name+'.json'),ans);write(G/'inputs'/(name+'.json'),dict(ct=ct))
   contexts.append(dict(name=name,ct=ct,role='plant',calls=[]))
   null,cert=generate(ct,1012500000+10000*A+i,extra_pairs=PAIRS);assert cert['label']=='NULL_CERTIFIED',cert
   nn=f'GATE_A{A}_n{i}';write(G/'inputs'/(nn+'.json'),dict(ct=null));cert.update(name=nn);certs.append(cert)
   contexts.append(dict(name=nn,ct=null,role='null',calls=[]))
  write(R/f'GATE_NULL_CERTIFICATES_A{A}_1014.json',certs)
  write(R/f'GATE_INPUT_SEAL_A{A}_1014.json',dict(inputs={c['name']:sha(G/'inputs'/(c['name']+'.json'))for c in contexts},answers={c['name']:sha(G/'answers'/(c['name']+'.json'))for c in contexts if c['role']=='plant'},menu_sha256=digest(es),answers_not_graded=True))
  # Solver gets no evaluator answer, planted key or hidden index. Every output
  # grid seals before evaluator reads any answer for this alphabet.
  for c in contexts:
   for k,e in enumerate(es):
    if elapsed()+660+120>4800:
     c['incomplete_reason']='Stage1 hard deadline; remaining call ladder does not fit';break
    s,hs,ss=ladder(f'{c["name"]}_{k:03}',c['ct'],e,A)
    c['calls'].append(dict(rank=k,entry=e['id'],kind=e['kind'],summary=s,physical=[z['name']for z in ss],witnesses=len(hs)))
   print(c['name'],len(c['calls']),flush=True)
  seals=[dict(name=n,sha256=sha(G/'outputs'/(n+'.jsonl')))for c in contexts for q in c['calls']for n in q['physical']]
  write(R/f'GATE_OUTPUT_SEAL_A{A}_1014.json',dict(outputs=seals,digest=digest(seals),sealed_before_answers=True))
  grades=[];negative_keys=0;negative_caps=0;wrongkeys=0
  for c in contexts:
   allhits=[]
   for q in c['calls']:
    hs=[]
    for n in q['physical']:hs +=[json.loads(s)for s in(G/'outputs'/(n+'.jsonl')).read_text().splitlines()][:-1]
    allhits +=[(q,h)for h in hs]
   if c['role']=='plant':
    ans=read(G/'answers'/(c['name']+'.json'));selected=allhits[0][1]if allhits else None
    grade=certify(selected,ans,c['ct'],A)
    for q in c['calls']:
     if q['entry']==ans['truth_entry']and not q['witnesses']and not q['summary']['exhaustive']:negative_caps+=1
     if q['entry']!=ans['truth_entry']:
      negative_keys+=q['witnesses'];wrongkeys+=q['witnesses'];negative_caps+=not q['summary']['exhaustive']
    grade.update(name=c['name'],book=ans['book'],truth_entry=ans['truth_entry'],selected_entry=allhits[0][0]['entry']if allhits else None,success=grade['certified']and grade['correct']>=1007,logical_calls=len(c['calls']))
    grades.append(grade)
   else:
    negative_keys+=sum(q['witnesses']for q in c['calls']);negative_caps+=sum(not q['summary']['exhaustive']for q in c['calls'])
  nullcalls=[q for c in contexts if c['role']=='null'for q in c['calls']]
  out=dict(A=A,passed=sum(g['success']for g in grades)>=3 and not negative_keys and not negative_caps and all(len(c['calls'])==408 for c in contexts),plants=grades,recoveries=sum(g['success']for g in grades),exact=sum(g['exact']for g in grades),negative_keys=negative_keys,wrong_keys=wrongkeys,negative_caps=negative_caps,null_calls=len(nullcalls),null_keys=sum(q['witnesses']for q in nullcalls),null_caps=sum(not q['summary']['exhaustive']for q in nullcalls),logical_calls=sum(len(c['calls'])for c in contexts),physical_calls=sum(len(q['physical'])for c in contexts for q in c['calls']),full_grid=all(len(c['calls'])==408 for c in contexts),null_readable=False if not any(q['witnesses']for q in nullcalls)else'REQUIRES_REVIEW')
  write(G/f'GATE_CONTEXTS_A{A}_1014.json',contexts);result.append(out);write(R/'GATE_RESULT1014.json',dict(arms=result));print(canon(out),flush=True)
  clock('stage1_alphabet_done',A=A,passed=out['passed'],recoveries=out['recoveries'])
 clock('stage1_complete')
if __name__=='__main__':main()
