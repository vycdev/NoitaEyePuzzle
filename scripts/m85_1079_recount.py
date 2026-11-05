from m85_1079_common import *
def sigma(w,n):return w['naming']if'naming'in w else[(w['affine'][0]*x+w['affine'][1])%n for x in range(n)]
def parse_input(p):
 it=iter(map(int,Path(p).read_text().split()));B=next(it);return [[next(it)for _ in range(next(it))]for _ in range(B)]
def emit_case(f,m,n,A,ct,ws):
 f.write(f'{m} {n} {A} {len(ws)} {len(ct)}\n')
 for r in ct:f.write(str(len(r))+' '+' '.join(map(str,r))+'\n')
 for w in ws:
  f.write(str(w['key'])+' '+' '.join(map(str,sigma(w,n)))+'\n')
  for r in w['text']:f.write(str(len(r))+' '+' '.join(map(str,r))+'\n')
def literal_conflict(m,pt,child,q):
 f={};iv={}
 for bi,(row,cy)in enumerate(zip(pt,child)):
  s=q
  for ti,(a,y)in enumerate(zip(row,cy)):
   h=1+((s//7)if m=='CYL7'else 3*(s%9)+(s//9)%3)%27;s=(s+(a+1)*pow(h,-1,83))%83
   if s in f and f[s]!=y:return dict(q=q,body=bi,offset=ti,physical=s,glyph=y,conflicting_glyph=f[s],kind='function')
   if y in iv and iv[y]!=s:return dict(q=q,body=bi,offset=ti,physical=s,glyph=y,conflicting_state=iv[y],kind='injectivity')
   f[s]=y;iv[y]=s
 return None

def main():
 clock('stage6_independent_recount_start');calls=[json.loads(l)for l in(G/'CALLS1079.jsonl').read_text().splitlines()];cases=[];counts=collections.Counter();saved=0
 for call in calls:
  obj=read(ROOT/call['output']['path']);assert pin(ROOT/call['output']['path'])==call['output'];counts[obj['status']]+=1;saved+=len(obj['witnesses'])
  if obj['witnesses']:cases.append((call['machine'],call['n'],call['A'],parse_input(ROOT/call['input']['path']),obj['witnesses']))
 # Independently replay supplied full-key engineering controls, too.
 for c in read(R/'CONTROLS1079.json')['full_roundtrips']:
  art=read(ROOT/c['artifact']['path']);cases.append((art['machine'],83,27,art['ciphertext'],[dict(key=art['key'],naming=art['naming'],text=art['text'])]))
 from m85_1079_readability import model
 lp=model()['lp'];grade_checks=[];nullcerts=0;residuals=0
 def score0(w):return math.fsum(float(lp[((a*27+b)*27+c)*27+d])for r in w['text']for a,b,c,d in zip(r,r[1:],r[2:],r[3:]))
 for gp in sorted(R.glob('*_GRADE1079.json')):
  grade=read(gp);ins=read(ROOT/grade['input_seal']['path']);outs=read(ROOT/grade['output_seal']['path']);good=0
  for row,old in zip(ins['cases'],grade['rows']):
   answer=read(ROOT/row['answer']['path']);ct=read(ROOT/row['plant']['path'])['ciphertext'];pc=next(x for x in outs['calls']if x['i']==row['i']and x['kind']=='plant');nc=next(x for x in outs['calls']if x['i']==row['i']and x['kind']=='null');obj=read(ROOT/pc['call']['output']['path']);nul=read(ROOT/nc['call']['output']['path']);sel=read(ROOT/pc['selection']['path'])['selected'];ws=obj['witnesses'];texts={tuple(map(tuple,w['text']))for w in ws};true=tuple(map(tuple,answer['plaintext']));scores={tuple(map(tuple,w['text'])):score0(w)for w in ws};rank=1+sum(s>scores[true]for s in scores.values())if obj['status']=='COMPLETE'and true in scores else None
   selected=min(ws,key=lambda w:(-score0(w),w['key'],sigma(w,83),w['text']))if ws else None;assert sel==selected
   cor=sum(a==b for r,s in zip(answer['plaintext'],sel['text'])for a,b in zip(r,s))if sel else 0;diff=[dict(body=i,offset=j,truth=a,selected=b)for i,(r,s)in enumerate(zip(answer['plaintext'],sel['text']))for j,(a,b)in enumerate(zip(r,s))if a!=b]if sel else[];success=obj['status']=='COMPLETE'and true in texts and cor>=.98*sum(L)and(len(texts)!=1 or cor==sum(L));good+=success
   assert old['success']==success and old['correct']==cor and old['true_class_rank']==rank and old['witnesses']==len(ws);assert old['null_silent']==(nul['status']=='COMPLETE'and not nul['witnesses']);assert old['residual_certificate']==(diff if old['residuals_certified']else[]);residuals+=len(diff)
   cases.append((grade['machine'],83,27,ct,[dict(key=answer['key'],naming=answer['naming'],text=answer['plaintext'])]))
   if grade['machine']!='FOLDMOB':
    cert=read(ROOT/row['null_certificate']['path']);child=read(ROOT/row['null']['path'])['ciphertext'];assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(ct,child));assert len(cert['parent_plaintext_exclusion'])==83
    for q,proof in enumerate(cert['parent_plaintext_exclusion']):assert literal_conflict(grade['machine'],answer['plaintext'],child,q)==proof
    nullcerts+=1
  assert good==grade['successes'];grade_checks.append(dict(machine=grade['machine'],mode=grade['mode'],cohort=grade['cohort'],successes=good,rows=4))
 ip=G/'replay_all.txt'
 with ip.open('w')as f:
  f.write(str(len(cases))+'\n')
  for case in cases:emit_case(f,*case)
 proc=subprocess.run([str(G/'replay')],input=ip.read_text(),capture_output=True,text=True,check=True);replay=json.loads(proc.stdout)
 eyechecks=[]
 for path in R.glob('*_EYE_ACCESS1079.json'):
  a=read(path);assert a['runs']in[0,1];m=path.name.split('_')[0];mode=path.name.split('_')[1];out=read(R/f'{m}_{mode}_EYE1079.json');nullseal=read(R/f'{m}_{mode}_EYE_NULL_SEAL1079.json');assert all(x['complete']and x['witnesses']==0 for x in nullseal['nulls']);eyechecks.append(dict(machine=m,mode=mode,runs=a['runs'],keys=out['eye_keys'],parent_nulls=4,all_empty=True))
 write(R/'RECOUNT1079.json',dict(primary_calls=len(calls),status_counts=dict(counts),saved_solver_witnesses=saved,literal_replay=replay,replay_binary=pin(G/'replay'),replay_source=pin(ROOT/'scripts/m85_1079_replay.cpp'),grades=grade_checks,residual_coordinates_rechecked=residuals,nonrename_nulls_independently_excluded=nullcerts,reset_conflicts_checked=83*nullcerts,eye_single_use_checks=eyechecks,empty_eye_inputs_not_reopened=True,scope='Literal full forward execution of every saved solver witness, all8full-key engineering controls and all planted answers. Full9body residual-equivalence certificates rechecked. No inverse solver, approximate graph score or language pruning in replay. No Eye fit/rerun during closeout.'))
 clock('stage6_independent_recount_complete',witnesses=replay['witnesses'],characters=replay['characters']);checkpoint('independent literal forward recount every witness and owner certificate')
if __name__=='__main__':main()
