"""Unchanged SELECTOR1076 table and native arithmetic on complete1091 sets."""
from ws1093_common import *
TABLE=ROOT/'generated/fs1076/selector27.bin'
def scores(texts,label):
 ip=G/f'outputs/{label}.score_input.txt';op=G/f'outputs/{label}.scores.txt'
 with ip.open('w') as f:
  f.write('9 '+' '.join(map(str,L))+'\n')
  for pt in texts:
   f.write(''.join(chr(97+a) for row in pt for a in row)+' '+''.join(chr(97+row[0]) for row in pt)+'\n')
 with ip.open() as f,op.open('w') as g:
  subprocess.run([str(G/'score'),str(TABLE),'27','5'],stdin=f,stdout=g,check=True)
 vals=[float(x) for x in op.read_text().splitlines()];assert len(vals)==len(texts);return vals
def ranked(obj,label):
 if obj['status']!='COMPLETE':return dict(status='UNRESOLVED',selected=None),[]
 ws=obj['witnesses']
 if not ws:return dict(status='EMPTY',selected=None),[]
 vals=scores([w['text'] for w in ws],label)
 order=sorted(range(len(ws)),key=lambda i:(-vals[i],ws[i]['text'],ws[i]['naming']))
 ranks=G/f'outputs/{label}.ranks.json';write(ranks,[dict(rank=k+1,index=i,score=vals[i]) for k,i in enumerate(order)])
 sp=G/f'outputs/{label}.selection.json';write(sp,dict(selected=ws[order[0]],index=order[0],score=vals[order[0]],top5=[ws[i] for i in order[:5]]))
 return dict(status='SELECTED',selected=pin(sp),classes=len(ws),ranks=pin(ranks),score=vals[order[0]],gap_runnerup=vals[order[0]]-vals[order[1]] if len(order)>1 else None),order
def retro():
 clock('stage1_before');pushed(R/'SELECT_FREEZE1093.json');rows=[]
 for name in ORDERED:
  seal=read(OLD/f'{name}_pilot_OUTPUT_SEAL1091.json');ins=read(OLD/f'{name}_pilot_INPUT_SEAL1091.json');oldgrade=read(OLD/f'{name}_pilot_GRADE1091.json')
  for case in ins['cases']:
   k=case['i'];call=next(c['call'] for c in seal['calls'] if c['i']==k and c['kind']=='plant');op=ROOT/call['output']['path'];assert sha(op)==call['output']['sha256'];obj=read(op);assert obj['status']=='COMPLETE'
   sel,order=ranked(obj,f'{name}_retro{k}');ans=read(ROOT/case['answer']['path']);truth=ans['plaintext'];ct=read(ROOT/case['plant']['path'])['ciphertext'];m=recipe(name);T=physical(m,ct)
   planted=[i for i,w in enumerate(obj['witnesses']) if w['text']==truth];assert len(planted)==1
   rr=read(ROOT/sel['ranks']['path']);true_row=next(r for r in rr if r['index']==planted[0]);w=read(ROOT/sel['selected']['path'])['selected']
   correct=sum(a==b for x,y in zip(truth,w['text']) for a,b in zip(x,y));replay_witness(m,ct,w,T);replay_witness(m,ct,dict(text=truth,naming=ans['naming']),T)
   nullcall=next(c['call'] for c in seal['calls'] if c['i']==k and c['kind']=='null');null=read(ROOT/nullcall['output']['path']);assert null['status']=='COMPLETE' and not null['witnesses']
   row=dict(recipe=name,case=k,book=case['book'],classes=len(order),plant_rank=true_row['rank'],correct=correct,total=1027,score_top=sel['score'],score_plant=true_row['score'],gap_top_minus_plant=sel['score']-true_row['score'],gap_top_minus_runnerup=sel['gap_runnerup'],residuals=1027-correct,residuals_certified=True,exact9body_reencryption=True,source_facts_pass=oldgrade['rows'][k]['source_facts_pass'],success=correct>=1007 and (len(order)!=1 or correct==1027),selection=sel,input=case['plant'],answer=case['answer'],output=call['output'])
   rows.append(row);print('RETRO',name,k,'rank',row['plant_rank'],'correct',correct,'gap',row['gap_top_minus_plant'],flush=True)
 write(R/'RETRO1093.json',dict(report_only=True,no_gate_credit=True,rows=rows))
 pairs=[]
 for case in read(OLD/'AMBIGUITY1091.json')['rows']:
  name=case['recipe'];k=case['case'];inp=read(OLD/f'{name}_pilot_INPUT_SEAL1091.json')['cases'][k];oldout=read(OLD/f'{name}_pilot_OUTPUT_SEAL1091.json');oldsel=next(c for c in oldout['calls'] if c['kind']=='plant' and c['i']==k)['selection'];alternate=read(ROOT/oldsel['path'])['selected'];ans=read(ROOT/inp['answer']['path']);ct=read(ROOT/inp['plant']['path'])['ciphertext'];truth=ans['plaintext'];vals=scores([truth,alternate['text']],f'ambiguity_{name}_{k}');T=physical(recipe(name),ct)
  replay_witness(recipe(name),ct,alternate,T);replay_witness(recipe(name),ct,dict(text=truth,naming=ans['naming']),T)
  pairs.append(dict(recipe=name,case=k,differences=case['differences'],score_plant=vals[0],score_alternative=vals[1],gap_plant_minus_alternative=vals[0]-vals[1],planted_pair_rank=1 if (-vals[0],truth,ans['naming'])<(-vals[1],alternate['text'],alternate['naming']) else 2,both_reencrypt=True,plant=inp['answer'],alternative=oldsel,ciphertext=inp['plant']))
 write(R/'AMBIGUITY_SCORES1093.json',dict(report_only=True,rows=pairs))
 counts={n:sum(r['success'] for r in rows if r['recipe']==n) for n in ORDERED};eligible=[n for n in ORDERED if counts[n]>=3][:2]
 write(R/'ADVANCE1093.json',dict(recipe_order=ORDERED,pilot_successes=counts,advancing=eligible,not_advancing=[n for n in ORDERED if n not in eligible],maximum=2,report_only=True,status='ADVANCE' if eligible else 'SELECT_WALL'))
 clock('stage1_complete',pilot_successes=counts,advancing=eligible,ambiguity_pairs=len(pairs));checkpoint('retro English selection ranks gaps and advancing recipes')
if __name__=='__main__':retro()
