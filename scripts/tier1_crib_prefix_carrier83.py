#!/usr/bin/env python3
"""Fixed83 canonical prefix code, Z82 periodic command mask and nonzero wire.
Exact deterministic crib derivation; stdlib only. Unknown/invalid grammar is
preserved, never repaired. prepare/run/show/mark/finalize are separate stages.
"""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import sys

SCRIPT='scripts/tier1_crib_prefix_carrier83.py'
OUT='results/tier1_crib_prefix_carrier83_20261011'
REG='results/plaintext_alphabets_20261011/ALPHABETS.json'
ADD='results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json'
SOC='results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json'
KOC='results/kalevala_opening_cribs_20261011/COMPACT_PREFIXES.json'
CASE='results/sentence_case_opening_cribs_20261011/GUESSES.json'
CASER='results/sentence_case_opening_cribs_20261011/RESULT.json'
OLD='results/tier1_crib_escape_wheel_20261011/RESULT.json'
GAP='results/tier1_periodic_mask_gap_20261011/RESULT.json'
EYE='data/derived/messages.json'
INPUT_NAMES=('AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','notes/PLAINTEXT_ALPHABETS.md',
 'notes/CRIB_ATTACK_PLAN.md','data/research-map.json',REG,ADD,SOC,KOC,CASE,CASER,OLD,GAP)
PINS={REG:'1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0',
 ADD:'ba593168eba45ac01b1f237abdf127a46142bd63d3d393ffa1416f83c382f027',
 SOC:'ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298',
 KOC:'2f71b698ca92f38da6f5b78d8241a3a7b5331dce160fd9ee6fd23a994a70ab34',
 CASE:'1258e6a528797aba9629163e95d14141d1c76363d71c966170efd85151804d10',
 CASER:'1dee68b5379882d25145123b9c89d1f5b6fd967bd45f36e84b7732b4e856002d',
 OLD:'02f53258500a325b71a9353c0346b51479c365a5a1d7aaf0ff3fea883c58f63a',
 EYE:'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
NAMES=('east1','west1','east2','west2','east3','west3','east4','west4','east5')
IDS=('E1','W1','E2','W2','E3','W3','E4','W4','E5')
LENGTHS=(99,103,118,102,137,124,119,120,114)
GROUPS={'G24':{'capacity':24,'members':['E1','W1','E2']},'G20':{'capacity':20,'members':['E4','W4','E5']}}
FRAME='c0_metadata_virtual_previous0_c1_command_event0_header15_commands_body_phase15_carried_common_reset'
RULE={
 'prefix':'P indices0..80->[p];81->[81,0];82->[81,1]. Ordinary0/1 outside an escape stay ordinary. Command81 escape follower must0/1. No alternative code.',
 'mask':'K in Z82,periodL1..10 on COMMAND clock. q=(u+K[t modL])%82.',
 'wire':'y[t]=(previous_y+1+q)%83,virtual previous0,c0 ignored,c1 first commandt0.',
 'inverse':'delta=(y-prev)%83 must1..82 even first; q=delta-1;u=(q-K)%82. Strict escape parse; invalid suffix/zero gap/dangling escape HALT visibly; no repaired or missing character counted.',
 'key':'Known crib expands completely to commands; firstL residues(q-u)%82 identify every K entry. Whole remaining/member equations checked; holes UNIDENTIFIED,never guessed.',
 'capacity':'Exact plaintext membership first; unsupported remains ineligible. Then full expanded nwire must<=24/20. No trim,case transform,separator/diacritic repair.',
 'framing':FRAME,
 'body':'c1..c15=15 command events,not necessarily15 chars. Body startsc16/wire phase15. Carry pending escape,previous raw label and key phase. A bridge char starting event14 and ending15 belongs to body; replay it by dropping ONLY its already emitted81 prefix when parser is pending.',
 'ending':'Full plaintext character spans retained. Terminal escaped char uses2 events; trailing81 invalid. No padding/drop/body parser reset.',
 'aliases':'Only exact full-rule/P/primitive DIVISOR period K/frame key aliases; finite repeating prefixes do not imply infinite equality. Different cribs always get separate full checks.',
 'K0_prior':'ONLY all-zero infinite command mask reused. Given newc1=66 fromvirtual0,first command65 is singleton,parser no pending. Atc2 numeric/parser state equals olda1 prefix wheel; its complete grammar failure cannot be fixed by adding that valid first char. This precludes a common full9 valid decoder,not local crib agreement; when reused local crib consistency is NOT_EVALUATED. Nonzero constants differ from old plaintext-index b rotation.',
 'prior_P82_scope':'Old8 literalP82 keyword-gap uses different grammar,alphabet,label-coordinate R,observedc0 and framing. No blanket alias from an escape-free crib.',
 'guarantees':'Every wire increment1..82 so no adjacent wire labels,including virtualprev. Equal command sequence/key phase/parser state implies translated wires conditional on starting label; not actual Eye equality ormod101/authorship evidence.',
 'success':'Complete crib hit is compatibility only. Decode all9 under unchanged complete key; grammar errors visible. Actually read all valid full outputs even if another message invalid. Only coherent uncribbed FI/EN and ordinary replay can supply SIGNAL.',
 'limits':'Fixed30 catalog,SOC38,GEN8,KOC288 and16 case guesses only; all9 exposed,no blindness. No scorer,null,pvalue,optimizer,fitted solver,old script import/execution,network,new alphabet/frame/word,review/freeze/map/private/run_all.',
 'counts':'412 group-specific hypotheses*30 alphabets*10 periods=123600 nominal. Unique whole-crib checks,key identities,key derivations and zero-key prior reuse separate; three shared-prefix member checks duplicate constraints.'}

def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':sha(b)}
def save(p,x):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def primitive(k):
 for d in range(1,len(k)+1):
  if len(k)%d==0 and all(v==k[i%d] for i,v in enumerate(k)):return list(k[:d])
 raise AssertionError('nonempty complete mask')
def expand(P,text):
 u=[];spans=[]
 for i,ch in enumerate(text):
  p=P.index(ch);start=len(u);u.extend([p] if p<81 else [81,p-81]);spans.append({'plain_index':i,'character':ch,'Pindex':p,'command_start':start,'command_end':len(u)-1})
 return u,spans
def emit(u,k,offset=0,prev=0):
 y=[]
 for i,x in enumerate(u):prev=(prev+1+(x+k[(offset+i)%len(k)])%82)%83;y.append(prev)
 return y
def wire_commands(y,k,offset=0,prev=0):
 u=[];q=[];errors=[]
 for i,c in enumerate(y):
  delta=(c-prev)%83;prev=c
  if delta==0:u.append(None);q.append(None);errors.append({'event':offset+i,'cipher_index':offset+i+1,'kind':'ZERO_INCREMENT'})
  else:q.append(delta-1);u.append((delta-1-k[(offset+i)%len(k)])%82)
 return u,q,errors
def parse(u,terminal=True):
 spans=[];pending=None;error=None
 for i,x in enumerate(u):
  if x is None:error={'event':i,'kind':'ZERO_INCREMENT'};break
  if pending is None:
   if x==81:pending=i
   else:spans.append({'Pindex':x,'command_start':i,'command_end':i})
  elif x in (0,1):spans.append({'Pindex':81+x,'command_start':pending,'command_end':i});pending=None
  else:error={'event':i,'kind':'INVALID_ESCAPE_SUFFIX','suffix':x,'escape_start':pending};break
 if error is None and pending is not None and terminal:error={'event':pending,'kind':'DANGLING_ESCAPE','escape_start':pending}
 return {'valid':error is None and (pending is None or not terminal),'spans':spans,'pending_escape_start':pending,'error':error,
         'unparsed_command_start':error['event'] if error else len(u),'unparsed_commands':u[error['event']:] if error else []}
def decode(P,y,k):
 u,q,errors=wire_commands(y,k);parsed=parse(u);text=''.join(P[s['Pindex']] for s in parsed['spans'])
 parsed.update(commands=u,q=q,wire_errors=errors,decoded_prefix=text,full_text=text if parsed['valid'] else None)
 parsed['visible_text']=text if parsed['valid'] else text+'[UNKNOWN_'+parsed['error']['kind']+'_EVENT_'+str(parsed['error']['event'])+'][HALT:'+str(len(parsed['unparsed_commands']))+' retained command events]'
 parsed['header_text']=''.join(P[s['Pindex']] for s in parsed['spans'] if s['command_end']<15)
 parsed['body_text']=''.join(P[s['Pindex']] for s in parsed['spans'] if s['command_end']>=15)
 parsed['parser_at_command15']=parse(u[:15],terminal=False)
 return parsed
def body_replay(P,decoded,y,k):
 assert decoded['valid'] and len(y)>=15
 body=decoded['body_text'];u,_=expand(P,body);pending=decoded['parser_at_command15']['pending_escape_start'] is not None
 if pending:assert u and u[0]==81;u=u[1:]
 assert emit(u,k,15,y[14])==y[15:]
 return {'pending_escape_carried':pending,'bridge_character':body[0] if pending else None,'emitted_body_commands':u,'offset':15,'previous_y':y[14]}
def residual(u,q):return [(b-a)%82 for a,b in zip(u,q)]
def check(r,L):
 k=r[:L]+[None]*max(0,L-len(r));bad=[]
 if None not in k:
  bad=[{'event':t,'cipher_index':t+1,'observed':r[t],'expected':k[t%L]} for t in range(L,len(r)) if r[t]!=k[t%L]]
 return {'class':'CONTRADICTION' if bad else 'UNIDENTIFIED' if None in k else 'CRIB_HIT','K':k,'primitive_K':primitive(k) if None not in k else None,
         'identifying_commands':min(L,len(r)),'available_remaining_equations':max(0,len(r)-L),'evaluated_remaining_equations':max(0,len(r)-L),
         'all_contradictions':bad,'first_witness':bad[0] if bad else None}
def oracle_text(P,text,k):
 y=[];prev=0;t=0
 for ch in text:
  p=P.index(ch);code=(p,) if p<=80 else (81,0) if p==81 else (81,1)
  for u in code:prev=(prev+((u+k[t%len(k)])%82)+1)%83;y.append(prev);t+=1
 return y
def controls(alphas):
 byid={a['id']:a['characters'] for a in alphas}
 cases=(('P83-015',[81],'CHECK LETTER: åö. KEEP BOTH.'),('P83-016',[0,81,9],'HYVÄÄ PÄIVÄÄ, ETSIJÄ. MERKIT _ JA \\ SÄILYVÄT.'),
 ('P83-025',[4,17,0,81,8,3,29],'WELCOME TO THE WORLD. Show 0123456789, å, ö.'),('P83-011',[0,2,81,7,19,3,45,11,80,6],'WELCOME TO THE WORLD. Ž and ž remain distinct.'))
 rows=[]
 for i,(aid,k,text) in enumerate(cases,1):
  P=byid[aid];assert set(text)<=set(P);u,spans=expand(P,text);y=emit(u,k);assert y==oracle_text(P,text,k)
  d=decode(P,y,k);assert d['valid'] and d['full_text']==text and expand(P,d['full_text'])[0]==u
  assert emit(expand(P,d['full_text'])[0],k)==y;replay=body_replay(P,d,y,k)
  r=residual(u[:24],wire_commands(y[:24],k)[1]);got=check(r,len(k));assert got['class']=='CRIB_HIT' and got['K']==k
  assert decode(P,y,got['K'])['full_text']==text
  if i==1:assert spans[14]['command_start']==14 and spans[14]['command_end']==15 and replay['pending_escape_carried']
  for n in (0,1,2,14,15,16,len(text)):
   tx=text[:n];uu,_=expand(P,tx);yy=emit(uu,k);dd=decode(P,yy,k);assert dd['valid'] and dd['full_text']==tx
   if len(yy)>=15:body_replay(P,dd,yy,k)
  for ch in P:
   uu,_=expand(P,ch);dd=decode(P,emit(uu,k),k);assert dd['valid'] and dd['full_text']==ch
  assert parse([0,1])['spans']==[{'Pindex':0,'command_start':0,'command_end':0},{'Pindex':1,'command_start':1,'command_end':1}]
  assert parse([81])['error']['kind']=='DANGLING_ESCAPE'
  for suffix in range(2,82):assert parse([81,suffix])['error']['kind']=='INVALID_ESCAPE_SUFFIX'
  assert decode(P,[0],k)['error']['kind']=='ZERO_INCREMENT'
  assert decode(P,[y[0],y[0]],k)['error']['kind']=='ZERO_INCREMENT'
  assert all(a!=b for a,b in zip([0]+y,y))
  for delta in range(83):assert emit(u,k,prev=delta)==[(x+delta)%83 for x in y]
  assert emit(u,k)==emit(u,k) # Common reset deterministic.
  assert primitive(k)==k and primitive(k*2)==k
  assert primitive([0,1,0])==[0,1,0] # A shorter finite prefix is not a divisor alias.
  broken=r[:];broken[len(k)]=(broken[len(k)]+1)%82;assert check(broken,len(k))['class']=='CONTRADICTION'
  assert check(r[:len(k)-1],len(k))['class']=='UNIDENTIFIED' if len(k)>1 else True
  assert emit([0,0,81,0],[0])[:3]==[1,2,1] # Valid codeword continuation gives ABA.
  rows.append({'id':i,'alphabet_id':aid,'P':P,'K':k,'text':text,'nplain':len(text),'nwire':len(u),'commands':u,'spans':spans,'wire':y,'derived':got,'body_replay':replay,'exact_key_fulltext':True})
 return {'status':'PASS_BEFORE_CANONICAL','fresh_exact_keys_fulltexts':4,'fixtures':rows,'all83_characters':332,'invalid_suffix_checks':320,
         'translation_cases':332,'boundary_cases':28,'ending':'Empty/singleton/both terminal escaped chars/incomplete escape checked','ordinary01':True,
         'zero_increment_first_and_repeat':True,'ABA':True,'wire15_escape_bridge':True,'seeds':'Exact recorded fixed keys/texts;no PRNG','actual_input':False}
def load_inputs(root):
 raw={n:(root/n).read_bytes() for n in INPUT_NAMES}
 for n in PINS:
  if n!=EYE:assert sha(raw[n])==PINS[n],n
 a=json.loads(raw[REG])['alphabets']+json.loads(raw[ADD])['alphabets'];assert len(a)==30
 for x in a:assert len(x['characters'])==len(set(x['characters']))==83 and x['UTF8_sha256']==sha(x['characters'].encode())
 cribs=[]
 for family,path in (('SOC',SOC),('KOC',KOC),('CASE',CASE)):
  d=json.loads(raw[path]);records=d['guesses'] if family=='CASE' else d['cribs'];assert len(records)=={'SOC':38,'KOC':288,'CASE':16}[family]
  for x in records:
   assert len(x['text'])==x['length_codepoints'] and sha(x['text'].encode())==x['UTF8_sha256']
   for group in ([x['group']] if family=='KOC' else GROUPS):cribs.append({'id':x['id'],'family':family,'group':group,'text':x['text'],'source':x})
 matches=re.findall(r'^\| (G0[1-8]) \| [^|]* \| (.*?) \| (\d+) \| GENERATED GUESS \|\s*$',raw['notes/CRIB_ATTACK_PLAN.md'].decode(),re.M);assert len(matches)==8
 for cid,text,n in matches:
  assert len(text)==int(n)
  for group in GROUPS:cribs.append({'id':cid,'family':'GEN','group':group,'text':text,'source':{'id':cid,'text':text,'status':'unchanged generated guess'}})
 assert len(cribs)==412
 old=json.loads(raw[OLD]);assert 'All82 nonzero a values fail complete grammar' in old['grammar_necessary_conclusion']
 assert old['candidate_keys']==[] and old['assumptions']['plaintext_start']=='First code event is raw c2; no virtual prior plaintext/state'
 assert json.loads(raw[CASER])['cipher_trials']==0
 return raw,a,cribs
def manifest(out):
 save(out/'MANIFEST.json',{'artifacts':[{'path':p.relative_to(out).as_posix(),**pin(p)} for p in sorted((out/'generated').rglob('*')) if p.is_file()],
                         'dependencies':'Python3.11+ standard library only','seeds':'None'})
def prepare(root,work,out):
 assert not (out/'INPUTS.json').exists();raw,alphas,cribs=load_inputs(root);c=controls(alphas);g=out/'generated';g.mkdir(parents=True,exist_ok=True)
 source=(work/SCRIPT).read_bytes();(g/'EXECUTED_SOURCE.py').write_bytes(source);pins=[]
 for n,b in raw.items():
  p=g/'inputs'/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);pins.append({'path':n,'snapshot':p.relative_to(out).as_posix(),'bytes':len(b),'sha256':sha(b)})
 save(g/'ALPHABETS.json',alphas);save(g/'CRIBS.json',cribs);save(g/'RULE.json',RULE);save(out/'CONTROLS.json',c)
 save(out/'INPUTS.json',{'source':{'path':SCRIPT,'bytes':len(source),'sha256':sha(source)},'inputs':pins,'controls':pin(out/'CONTROLS.json'),'rule':RULE,
  'nominal':123600,'groups':GROUPS,'canonical_expected':{'path':EYE,'sha256':PINS[EYE],'schema':"messages[name]['values']",'names':NAMES,'lengths':LENGTHS},'preparation_incidents':[],
  'prior_pre_eye_preparation':load(g/'PRE_OUT_OPTION_RECEIPT.json') if (g/'PRE_OUT_OPTION_RECEIPT.json').exists() else None})
 save(out/'RESULT.json',{'status':'READY_BEFORE_CANONICAL','actual_runs':0});(out/'.gitignore').write_text('generated/\n',encoding='utf-8',newline='\n')
 (out/'FRESH_REGEN.md').write_text('Python3.11+ stdlib;no PRNG,downloads,old module imports or executions. Choose a NEW empty output package so historical receipts remain untouched.\n\n```powershell\npython -X utf8 scripts/tier1_crib_prefix_carrier83.py prepare --input-root <INPUT_REPOSITORY> --out <NEW_OUTPUT_PACKAGE>\npython -X utf8 scripts/tier1_crib_prefix_carrier83.py run --input-root <INPUT_REPOSITORY> --out <NEW_OUTPUT_PACKAGE>\n```\n\nNotify four-control/source readiness before run. Complete candidate output starts unread. Use show --out <NEW_OUTPUT_PACKAGE> --key <ID>, then mark --out <NEW_OUTPUT_PACKAGE> --key <ID> --confirmation <ACTUAL_READING_RECEIPT> only after actually reading every displayed valid full message and invalid prefix/error. Finalize with the same --out updates separate reading/result metadata; computed plaintext flags remain untouched. No source changes after canonical access.\n',encoding='utf-8',newline='\n');manifest(out)
 print(json.dumps({'milestone':'FOUR_CONTROLS_PASS_BEFORE_CANONICAL','source':pin(work/SCRIPT),'controls':c['status'],'nominal':123600},ensure_ascii=False))
def guard(work,out):
 i=load(out/'INPUTS.json');assert pin(work/SCRIPT)=={k:i['source'][k] for k in ('bytes','sha256')};assert (work/SCRIPT).read_bytes()==(out/'generated/EXECUTED_SOURCE.py').read_bytes();assert pin(out/'CONTROLS.json')==i['controls'];return i
def run(root,work,out):
 i=guard(work,out);assert load(out/'RESULT.json')['actual_runs']==0
 for n in (REG,ADD,SOC,KOC,CASE,CASER,OLD,GAP,'notes/CRIB_ATTACK_PLAN.md'):
  p=next(p for p in i['inputs'] if p['path']==n);assert pin(root/n)=={k:p[k] for k in ('bytes','sha256')}
 data=(root/EYE).read_bytes();assert sha(data)==PINS[EYE];records=json.loads(data)['messages'];assert list(records)==list(NAMES);messages={}
 for name,mid,n in zip(NAMES,IDS,LENGTHS):
  c=records[name]['values'];assert type(c) is list and len(c)==n and all(type(x) is int and 0<=x<83 for x in c);messages[mid]=c
 assert all(c[1]==66 for c in messages.values()),'K0 preclusion supplied first-event guard'
 p=out/'generated/inputs'/EYE;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
 for group in GROUPS.values():
  v=[messages[mid][1:1+group['capacity']] for mid in group['members']];assert all(x==v[0] for x in v)
 alphas=load(out/'generated/ALPHABETS.json');cribs=load(out/'generated/CRIBS.json');count=Counter();summary=defaultdict(Counter);keys={};identities=set()
 f=(out/'generated/TRIAL_ROWS.jsonl.gz').open('wb');z=gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0);stream=io.TextIOWrapper(z,encoding='utf-8',newline='\n')
 try:
  for a in alphas:
   P,aid=a['characters'],a['id']
   for crib in cribs:
    text,group,family=crib['text'],crib['group'],crib['family'];s=summary[(aid,family)];missing=[[t,ch] for t,ch in enumerate(text) if ch not in P]
    u,spans=expand(P,text) if not missing else (None,None)
    for L in range(1,11):
     row={'alphabet_id':aid,'family':family,'crib_id':crib['id'],'group':group,'L':L,'nplain':len(text),'nwire':len(u) if u is not None else None,'commands':u,'character_wire_spans':spans,'missing_positions':missing,'source_locator':'generated/CRIBS.json','evaluated_member_equations':0}
     for cc in (count,s):cc['nominal']+=1
     if missing:row['class']='UNSUPPORTED_CHARACTERS'
     elif len(u)>GROUPS[group]['capacity']:row['class']='ENCODED_CAPACITY_SKIP'
     else:
      rawwire=messages[GROUPS[group]['members'][0]][1:1+len(u)];_,q,errors=wire_commands(rawwire,[0]);row['wire_increment_errors']=errors
      if errors:row['class']='INVALID_INCREMENT'
      else:
       r=residual(u,q);row['residuals']=r;derived=r[:L]
       if len(derived)==L and not any(derived):
        row.update({'class':'PRIOR_GLOBAL_K0_GRAMMAR_PRECLUSION','K':derived,'primitive_K':[0],'new_hypothesis_credit':0,'new_full_decoder_credit':0,'local_crib_consistency':'NOT_EVALUATED','prior_scope':'No common all9 grammar-valid decoder; no claim this local crib contradicts','evaluated_remaining_equations':0,
                    'prior_receipt':OLD,'alias_alignment':{'c1':66,'first_command':65,'pending_after_first':False,'suffix_start_c2':True}})
       else:
        checked=check(r,L);row.update(checked);row['new_hypothesis_credit']=1
        if None not in checked['K']:identities.add((P,tuple(checked['primitive_K']),FRAME))
        for mid in GROUPS[group]['members']:
         _,mq,errs=wire_commands(messages[mid][1:1+len(u)],[0]);assert not errs;mr=residual(u,mq);assert mr==r;assert check(mr,L)==checked
         row['evaluated_member_equations']+=max(0,len(u)-L)
        for cc in (count,s):cc['new_whole_crib_hypothesis_checks']+=1;cc['available_post_key_equations']+=checked['available_remaining_equations'];cc['evaluated_post_key_equations']+=checked['evaluated_remaining_equations'];cc['evaluated_member_equations']+=row['evaluated_member_equations']
        if checked['class']=='CRIB_HIT':
         identity=(P,tuple(checked['primitive_K']),FRAME)
         if identity not in keys:
          key={'id':'PREFIX83-%04d'%(len(keys)+1),'alphabet_id':aid,'P':P,'K':checked['primitive_K'],'frame':FRAME,'origins':[]};keys[identity]=key
          print(json.dumps({'ALERT_COMPLETE_CRIB_HIT':key,'crib':crib['id'],'group':group},ensure_ascii=False),flush=True)
         keys[identity]['origins'].append({'family':family,'crib_id':crib['id'],'group':group,'L':L,'actual_K':checked['K']})
     for cc in (count,s):cc[row['class']]+=1
     stream.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n')
   print(json.dumps({'progress':aid,'nominal':count['nominal'],'unique_crib_hit_keys':len(keys)}),flush=True)
 finally:stream.close();f.close()
 assert count['nominal']==123600;assert count['available_post_key_equations']==count['evaluated_post_key_equations']
 outputs=[];valid=0;invalid=0;replay=0
 for key in keys.values():
  msgs=[]
  for mid in IDS:
   y=messages[mid][1:];decoded=decode(key['P'],y,key['K']);decoded.update(message_id=mid,metadata_c0=messages[mid][0],computed_unread=True)
   if decoded['valid']:
    assert emit(expand(key['P'],decoded['full_text'])[0],key['K'])==y;decoded['ordinary_full_reencoding']=True;decoded['ordinary_context_body_reencoding']=body_replay(key['P'],decoded,y,key['K']);valid+=1;replay+=2
   else:invalid+=1;decoded['ordinary_full_reencoding']=False;decoded['remaining_wire_labels_retained']=y[decoded['unparsed_command_start']:]
   msgs.append(decoded)
  outputs.append({'key':key,'messages':msgs})
 save(out/'generated/COMPLETE_KEYS.json',list(keys.values()));save(out/'generated/PLAINTEXT_PACKET.json',{'status':'COMPUTED_UNREAD','keys':outputs,'computed_unread_flags_preserved':True})
 reading={'status':'AWAITING_ACTUAL_READING' if outputs else 'NO_OUTPUTS_TO_READ','read_key_ids':[],'actually_read_valid_full_outputs':0,'actually_read_invalid_prefixes':0,'unread_keys':len(keys),'coherent_outputs':0,'confirmations':[]};save(out/'READING.json',reading)
 rows=[{'alphabet_id':a,'family':f,**dict(c)} for (a,f),c in sorted(summary.items())];save(out/'SUMMARY.json',rows)
 result={'status':'UNCLEAR_UNREAD_CRIB_HITS' if outputs else 'UNCLEAR_IDENTIFICATION_GAPS' if count['UNIDENTIFIED'] else 'NOTHING','actual_runs':1,'source':i['source'],'source_changes_after_canonical':'none','canonical':{'path':EYE,'bytes':len(data),'sha256':sha(data),'schema':"messages[name]['values']",'schema_incidents':[]},'counts':dict(count),'unique_derived_primitive_keys':len(identities),'unique_complete_crib_hit_keys':len(keys),'valid_full_outputs':valid,'invalid_grammar_outputs':invalid,'ordinary_full_context_body_reencoding_checks':replay,'reading':reading,'rule':RULE,'new_supplied_words':0,'all_nine_exposed':True,'controls':'PASS_BEFORE_CANONICAL','by_family':{fam:dict(sum((c for (a,f),c in summary.items() if f==fam),Counter())) for fam in ('SOC','GEN','KOC','CASE')}}
 save(out/'RESULT.json',result)
 lines=['# Prefix83 periodic-command mask crib checks','','| Alphabet | Source | Nominal | Unsupported | Encoded capacity | New checks | Contradiction | K0 prior | Crib hit | Equations |','| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
 for s in rows:lines.append('| %s | %s | %d | %d | %d | %d | %d | %d | %d | %d |'%(s['alphabet_id'],s['family'],s['nominal'],s.get('UNSUPPORTED_CHARACTERS',0),s.get('ENCODED_CAPACITY_SKIP',0),s.get('new_whole_crib_hypothesis_checks',0),s.get('CONTRADICTION',0),s.get('PRIOR_GLOBAL_K0_GRAMMAR_PRECLUSION',0),s.get('CRIB_HIT',0),s.get('evaluated_post_key_equations',0)))
 (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n');manifest(out)
 print(json.dumps({'milestone':'COMPUTATION_COMPLETE','status':result['status'],'counts':dict(count),'by_family':result['by_family'],'keys':len(keys),'valid_full_outputs':valid,'invalid_grammar_outputs':invalid},ensure_ascii=False),flush=True)
def show(work,out,keyid):
 guard(work,out);packet=load(out/'generated/PLAINTEXT_PACKET.json');key=next(x for x in packet['keys'] if x['key']['id']==keyid)
 for m in key['messages']:
  print(keyid,m['message_id'],'VALID' if m['valid'] else 'INVALIDGRAMMAR',json.dumps(m['visible_text'],ensure_ascii=False),'ERROR',json.dumps(m['error'],ensure_ascii=False))
  if not m['valid']:print('RETAINED_UNPARSED_COMMANDS',json.dumps(m['unparsed_commands']),'RETAINED_WIRE_LABELS',json.dumps(m['remaining_wire_labels_retained']))
 print('END_ALL9_FULL_OR_VISIBLE_INVALID_OUTPUTS',keyid)
def mark(work,out,keyid,confirmation):
 guard(work,out);assert confirmation;r=load(out/'READING.json');assert keyid not in r['read_key_ids'];key=next(x for x in load(out/'generated/PLAINTEXT_PACKET.json')['keys'] if x['key']['id']==keyid)
 r['read_key_ids'].append(keyid);r['actually_read_valid_full_outputs']+=sum(m['valid'] for m in key['messages']);r['actually_read_invalid_prefixes']+=sum(not m['valid'] for m in key['messages']);r['unread_keys']-=1;r['confirmations'].append({'key_id':keyid,'text':confirmation,'packet':pin(out/'generated/PLAINTEXT_PACKET.json')});r['status']='ALL_READ' if not r['unread_keys'] else 'PARTLY_READ';save(out/'READING.json',r)
def finalize(work,out):
 guard(work,out);r=load(out/'RESULT.json');reading=load(out/'READING.json');assert not reading['unread_keys'];r['reading']=reading;r['status']='NOTHING_ALL_VALID_FULL_OUTPUTS_READ';save(out/'RESULT.json',r);manifest(out)
def main():
 sys.stdout.reconfigure(encoding='utf-8');p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('prepare','run','show','mark','finalize'));p.add_argument('--input-root');p.add_argument('--out',help='Explicit NEW output package for portable fresh regeneration');p.add_argument('--key');p.add_argument('--confirmation');a=p.parse_args();work=Path(__file__).resolve().parent.parent;out=Path(a.out).resolve() if a.out else work/OUT
 if a.mode=='prepare':prepare(Path(a.input_root).resolve(),work,out)
 elif a.mode=='run':run(Path(a.input_root).resolve(),work,out)
 elif a.mode=='show':show(work,out,a.key)
 elif a.mode=='mark':mark(work,out,a.key,a.confirmation)
 else:finalize(work,out)
if __name__=='__main__':main()
