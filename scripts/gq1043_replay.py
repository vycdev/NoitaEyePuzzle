"""Frozen Arm B score-only comparison, with answers read after the output seal."""
from gq1043_common import *
import numpy as np
def freeze():
 clock('stage2_freeze_start');assert read(R/'SCORE_CONTROLS1043.json')['status']=='PASS'
 plants=read(P40/'PLANTS1040.json');calls=[]
 def add(name,path,arm,source,case,variant):calls.append(dict(name=name,path=str(path),packet=pin(path),arm=arm,source=source,case=case,variant=variant))
 for i in range(4):add(f'natural_order5_{i}',plants['cases'][i]['input']['path'],'order5','1040',i,'plant')
 for i in range(2):add(f'natural_word_{i}',plants['cases'][i]['input']['path'],'P_WORD','1040',i,'plant')
 for i in range(2):add(f'old_word_{i}',oldpacket(i,'plant'),'P_WORD','1029',i,'plant')
 for i in range(2):add(f'natural_null_word_{i}',plants['cases'][i]['null']['path'],'P_WORD','1040',i,'null')
 for i in range(2,4):add(f'natural_word_{i}',plants['cases'][i]['input']['path'],'P_WORD','1040',i,'plant')
 write(R/'REPLAY_PROTOCOL1043.json',dict(status='FROZEN_BEFORE_CALLS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),calls=calls,call_count=12,max_calls=14,cap_seconds=240,width=8192,depth=32,arm='B',engine=check(read(P40/'ENGINE1040.json')['binary']),score_law='Order5 unchanged, or explicit P_WORD for both alphabets: 70% order9 and30% word-prefix. Sum per body, copied opening counted once per body.',priors=pin(P40/'PRIORS1040.json'),models=[check(z['model'])for z in read(P40/'PRIORS1040.json')['models']],ranking='All ENGINE1040 scheduling, legality, fixed8192frontier, score/code ranking unchanged.',rules=dict(JOINS_WERE_WALL='Order5 uniform true depth>=12 on at least3/4natural1040 plants.',PRIOR_HELPS_EN='P_WORD uniform true depth>=12 on both EN1040 plants, and strictly deeper than frozen order5 on each1029 EN plant.',DEPTH_PASS_EN='P_WORD uniform true depth>=20 on both EN1040 plants and both EN1040 nulls EMPTY no deeper than paired1029 EN nulls: case0<=16,case1<=19.',SAME_WALL='No diagnostic or pass rule met; report each rule separately, DEPTH_PASS_EN takes precedence over PRIOR_HELPS_EN over JOINS_WERE_WALL.'),finnish='Report-only: P_WORD Finnish prior gate failed; no Finnish admission or gate claim.',seal_policy='Seal all12 output streams before natural answer content; exposed one-executor replay, not OS-enforced blindness.',prefix_check='Independent physical origin-to-site replay of every distinct emitted prefix/keyword witness, with a complete legal naming and exact prefix re-encryption.',readable_rule='No complete message emitted by this depth replay. Short language prefixes alone earn no readable-text claim.',pilot='Only DEPTH_PASS_EN admits fresh two-EN plant/two-null pilot to32 with no join before32 and a fresh-book audit; freeze before calls. No owner gate or Eye run in1043.',gate_rule='Owner98%plus certified ciphertext-equivalent residuals, exact whole-message re-encryption and matched nulls no readable text.',eye_read=False,workers=1))
 clock('stage2_protocol_frozen')
def execute():
 clock('stage2_start');protocol=read(R/'REPLAY_PROTOCOL1043.json');assert read(R/'PROTOCOL_PUSHED1043.json')['protocol_sha256']==sha(R/'REPLAY_PROTOCOL1043.json')
 calls=[]
 for c in protocol['calls']:
  check(c['packet']);rec=run(c['name'],c['path'],c['arm'],cap=240);calls.append(dict(**c,call=rec));write(G/'REPLAY_PROGRESS1043.json',calls)
 write(R/'REPLAY_OUTPUT_SEAL1043.json',dict(status='SEALED_BEFORE_NATURAL_ANSWER_REVEAL',utc=dt.datetime.now(dt.timezone.utc).isoformat(),protocol=pin(R/'REPLAY_PROTOCOL1043.json'),calls=calls))
 clock('stage2_outputs_sealed')
def decode(code,ev,a):
 out=[''for _ in range(9)]
 for c,e in zip(code,ev):
  for j in e['bodies']:out[j]+=ABC[a][ord(c)-97]
 return out
DIST_CACHE={}
def distributions(a,contexts):
 missing=list(dict.fromkeys(s for s in contexts if(a,s)not in DIST_CACHE))
 if missing:
  number=sum(1 for _ in(G/'SCORE_CALLS1043.jsonl').open())if(G/'SCORE_CALLS1043.jsonl').exists()else 0
  inp=G/f'inputs/anatomy_score_{number:03}.txt';out=G/f'outputs/anatomy_score_{number:03}.jsonl';inp.write_text('\n'.join(missing)+'\n');began=time.monotonic()
  with inp.open()as f,out.open('w')as o:p=subprocess.run([str(P40/'generated/models/model_tool'),'dist',priorpath(a)],stdin=f,stdout=o,stderr=subprocess.PIPE,check=True)
  rows=[json.loads(s)for s in out.read_text().splitlines()];assert len(rows)==len(missing)
  for s,row in zip(missing,rows):DIST_CACHE[a,s]=row
  with(G/'SCORE_CALLS1043.jsonl').open('a')as f:f.write(json.dumps(dict(A=a,contexts=len(missing),input=pin(inp),output=pin(out),seconds=time.monotonic()-began))+'\n')
 return {s:DIST_CACHE[a,s]for s in contexts}
def increments(a,arm,codes,ev,step):
 e=ev[step];j=e['bodies'][0];indices=[k for k,z in enumerate(ev[:step])if j in z['bodies']]
 prefixes={code:''.join(code[k]for k in indices)for code in codes};out={}
 if arm=='order5':
  m=np.memmap(H13/f'generated/models/A{a}_order5.bin',dtype='<f4',mode='r');n=min(5,e['position']+1);offset=sum(a**k for k in range(1,n))
  for code,s in prefixes.items():
   idx=0
   for ch in s[-(n-1):]if n>1 else'':idx=idx*a+ord(ch)-97
   out[code]=[len(e['bodies'])*float(m[offset+idx*a+k])for k in range(a)]
 else:
  scores=distributions(a,list(prefixes.values()))
  for code,s in prefixes.items():out[code]=[len(e['bodies'])*math.log(v[1])for v in scores[s]]
 return out
def grade():
 clock('stage2_grading_start');seal=read(R/'REPLAY_OUTPUT_SEAL1043.json');grades=[];anatomy=[];reveal=[]
 for c in seal['calls']:
  rec=c['call'];check(rec['output']);d=read(c['path']);ev,ll=events(d['ct']);a=d['a']
  front=[z for z in map(json.loads,Path(rec['output']['path']).read_text().splitlines())if z['type']=='frontier'];ranks=[];last=0;loss=None;ans=None;checkpoints={}
  if c['variant']=='plant':
   desc=read(P40/'PLANTS1040.json')['cases'][c['case']]['answer']if c['source']=='1040'else pin(P25/f'generated/answers/pilot_{c["case"]}.json')
   check(desc);ans=read(desc['path']);reveal.append(desc)
   truth=''.join(chr(97+ans['text'][e['bodies'][0]][e['position']])for e in ev)
   if c['arm']=='P_WORD':distributions(a,[''.join(chr(97+x)for x in ans['text'][e['bodies'][0]][:e['position']])for e in ev if e['position']in[7,11,15,19]])
   for row in front:
    k=row['step']+1;rank=next((i+1 for i,p in enumerate(row['prefixes'])if p[0]==truth[:k]),None)
    if rank is not None:last=k
    elif loss is None:loss=k
    ranks.append(dict(events=k,position=row['position'],bodies=row['bodies'],body_depths=ll[k],uniform_depth=min(ll[k]),true_rank=rank,retained=row['retained']))
   for n in [8,12,16,20]:
    target=next(k for k in range(len(ll))if ll[k]==[n]*9);row=next((z for z in ranks if z['events']==target),None)
    letters=[]
    for step,e in enumerate(ev):
     if e['position']!=n-1:continue
     inc=increments(a,c['arm'],[truth[:step]],ev,step)[truth[:step]];letter=ord(truth[step])-97;rank=sorted(range(a),key=lambda z:(-inc[z],z)).index(letter)+1
     letters.append(dict(bodies=e['bodies'],true_letter=ABC[a][letter],local_prior_rank=rank,scope='Counterfactual true context, no recovery credit after first loss.'))
    checkpoints[str(n)]=dict(completed_wave=row,truth_retained=bool(row and row['true_rank']is not None),censored=row is None,true_letter_ranks=letters)
  grade=dict(name=c['name'],arm=c['arm'],source=c['source'],case=c['case'],variant=c['variant'],A=a,summary=rec['summary'],true_events=last if ans else None,true_body_depths=ll[last]if ans else None,true_uniform_depth=min(ll[last])if ans else None,last_true_rank=next((z['true_rank']for z in ranks if z['events']==last),None),first_loss_event=loss,at_depths=checkpoints,node_rate_extension_tests_per_second=rec['extension_tests_per_second'])
  write(G/f'{c["name"]}_ranks.json',ranks);grade['all_ranks']=pin(G/f'{c["name"]}_ranks.json');grades.append(grade)
  if ans and loss:
   step=loss-1;e=ev[step];parents=[['',0.,a*a,0]]if not step else front[step-1]['prefixes'];inc=increments(a,c['arm'],[p[0]for p in parents],ev,step)
   parent=next(p for p in parents if p[0]==truth[:step]);letter=ord(truth[step])-97;target=parent[1]+inc[parent[0]][letter];rank=1
   for p in parents:
    for z in range(a):
     value=p[1]+inc[p[0]][z];code=p[0]+chr(97+z)
     if value>target+1e-9 or abs(value-target)<=1e-9 and code<truth[:step+1]:rank+=1
   local=sorted(range(a),key=lambda z:(-inc[parent[0]][z],z)).index(letter)+1
   anatomy.append(dict(name=c['name'],source=c['source'],case=c['case'],arm=c['arm'],event=loss,position=e['position'],body_group=e['bodies'],true_letter=ABC[a][letter],true_letter_local_rank=local,true_child_language_rank_before_legality=rank,last_true_rank=grade['last_true_rank'],retained=front[step]['retained'],true_prefixes=decode(truth[:loss],ev,a),competing_prefixes=[dict(code=p[0],score=p[1],body_prefixes=decode(p[0],ev,a))for p in front[step]['prefixes'][:5]],loss_at_disclosed_join=[j for j in ans.get('source',{}).get('joins',[])if j['body']in e['bodies']and j['position']==e['position']],reason='Language-ranked fixed frontier loses the true child; rank before legality is descriptive, not exhaustive legal rank. Independent physical true-key/prefix checks reported separately.'))
 natural5=[g for g in grades if g['source']=='1040'and g['arm']=='order5'];enword=[g for g in grades if g['source']=='1040'and g['variant']=='plant'and g['arm']=='P_WORD'and g['A']==27];oldword=[g for g in grades if g['source']=='1029'];nulls=[g for g in grades if g['variant']=='null'];oldgrades=read(OLD/'ARM_SELECTION1029.json')['grades']
 joins=sum(g['true_uniform_depth']>=12 for g in natural5)>=3
 helps=all(g['true_uniform_depth']>=12 for g in enword)and all(g['true_uniform_depth']>next(z['true_uniform_depth']for z in oldgrades if z['arm']=='B'and z['case']==g['case'])for g in oldword)
 depth=all(g['true_uniform_depth']>=20 for g in enword)and all(g['summary']['status']=='EMPTY'and g['summary']['complete_depth']<=[16,19][g['case']]for g in nulls)
 verdict='DEPTH_PASS_EN'if depth else'PRIOR_HELPS_EN'if helps else'JOINS_WERE_WALL'if joins else'SAME_WALL'
 write(R/'GRADES1043.json',dict(status=verdict,rules=dict(JOINS_WERE_WALL=joins,PRIOR_HELPS_EN=helps,DEPTH_PASS_EN=depth),grades=grades,answer_reveal_utc=dt.datetime.now(dt.timezone.utc).isoformat(),answer_seals=reveal,all_outputs_sealed_first=True,readable_complete_messages=0,owner_gate_credit=0,eye_calls=0))
 write(R/'ANATOMY1043.json',dict(status='POST_SEAL_DESCRIPTIVE',rows=anatomy,finnish_claim=False,prior_or_search_change_needed='A source-aware initial-context score or wider early frontier must be tested on these exposed controls before fresh depth validation; existing joins cannot explain losses before20. No tuning in1043.'))
 write(R/'PILOT1043.json',dict(status='ADMITTED_PENDING_FREEZE'if depth else'NOT_ADMITTED',reason=verdict,new_books_used=False,gate_frozen=False,eye_calls=0))
 clock('stage2_complete',verdict=verdict)
if __name__=='__main__':{'freeze':freeze,'run':execute,'grade':grade}[sys.argv[1]]()
