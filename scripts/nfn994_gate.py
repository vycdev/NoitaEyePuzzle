"""Freeze first; fresh numeric puzzle owner gates, then conditional Eye census."""
from nfn994_common import *
from nfn994_models import *
from nfn994_physical import replay
from nfn994_campaign import gen,nulls
from nfn994_search import call,hits,seal,selected
from nfn994_nulls import null904

def freeze():
 clock('stage3_freeze_before');stage2_path=R/'STAGE2_994.json'
 if not stage2_path.exists():
  stage2_path=R/'STAGE2_CHECKPOINT994.json';completed=read(stage2_path)['cells'];assert {x['j']for x in completed}>=set(range(6))
  assert all(x['label']!='N_0X'for x in completed),'A live eligible cell requires the final Stage2packet'
  for j in range(6):
   assert(R/f'LADDER_SEAL_{j}.json').exists()
   short=read(R/f'LADDER_{j}.json');assert short['rows'][0]['exact']==0
 cells=[x for x in read(stage2_path)['cells']if x['label']=='N_0X']
 f=dict(cells=[dict(model=x['model'],alpha=x['alpha'],j=x['j'])for x in cells],framing='933 nine reset bodies; packet92163ee3; c0dropped',scripts={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('nfn994_*'))if p.is_file()and p.suffix!='.pyc'},port_sha256=sha(R/'NUMPORT994.md'),sources_sha256=sha(R/'SOURCES994.json'),stage2_sha256=sha(stage2_path),stage2_evidence=str(stage2_path.relative_to(ROOT)),stage2_timing='All mandatory60sgrids complete/sealed. If300sdiagnostic is stillrunning, it cannot grantN_0Xeligibility or authorize anEye run; complete it before closeout.',selection='Lexicographically smallest complete(w,q)witness emitted within cap; positive cap does not negate recovered witness;991 corrected rule',owner_rule='At least3/4fresh selected witnesses recover>=1007/1027characters; planted and recovered legal keys re-encrypt all1027values with separate encrypter. Residuals are certified ciphertext equivalent by the recovered legal-key replay. If exhaustive complete census proves plaintext unique require exacttext. All8nullsamples must exhaust0keys; caps unresolved. No retry.',gate_cap_seconds=1800,eye_cap_seconds=1800,gate_seeds='994500000+10000j+i; sourcekey+1000',gate_null_seeds='994700000+10000j+4i+k;k0,1',eye_null_seeds='994900000+4j+i;i0..3',null_law='Unchanged904/759 block-preserving kernel/detector; synthetic18pairs additionally protected; Eye only detector spans; no seed retry',same_solver_budget=True,eye_rule='For each gated cell, four certified Eye-parent nulls must finish empty before one crib-free parent census. Exhaustive0keys EYE_EMPTY; cap EYE_UNRESOLVED with completed keyword lowerfraction, no global search-space fraction claim. Any key: independent physical replay and exact unmodified engine with keyfixed; full numeric text reported. Stop for Tier2 only if frozen meaningfulcheck passes.',meaningful_check='At least3bodies each contain either3consecutive calendar dates YYYYMMDD, years1900..2099, month01..12, day01..28 (D11 permits one or more separators between fields), OR an identical post-opening run of>=24digits shared by3bodies at positions beyond each OPEN and outside the18calibration passages. Numeric formatting alone or opening/copy geometry never qualifies. This is a frozen alert trigger, not proof of solution.',prior_all_nine_information='Body lengths,83labels,no doubles,36openingforks,18copygeometry are prior calibration, not heldout predictions.',alert='Requested ~/eyeloop/ALERT.md is outside permitted write roots; if trigger fires preserve task-local ALERT994.md and report exact filesystem restriction. Never ask for permission.',time_policy='One worker. Calls start only with remaining awake/machine allowance and300scloseout reserve. 1800s is a maximum percall for both freshgate andEye, no retry. Latercells may remain unrun solely on the hard timebudget. No unauthorized Eye values are read ifcells empty.')
 write(R/'FREEZE994.json',f)
 for name,title in [('GATE994.md','Fresh numeric owner gate994'),('EYE_RUN994.md','Conditional single crib-free numeric Eye census994')]:
  (R/name).write_text('# '+title+'\n\n'+json.dumps(f,indent=2)+'\n')
 clock('stage3_freeze_checkpoint',eligible=len(cells));return f

def gates():
 clock('stage3_gates_before');f=read(R/'FREEZE994.json');out=[]
 # Require frozen documents/scripts to have been pushed before fresh gate plants.
 proof=read(R/'FREEZE_PUSHED994.json');assert proof['freeze_sha256']==sha(R/'FREEZE994.json')
 for spec in f['cells']:
  m,alpha,j=spec['model'],spec['alpha'],spec['j'];n=len(ALPH[alpha]);packets=gen('gate',m,alpha,j,4);names=[];stats=[];certs=[]
  for i,(ct,_)in enumerate(packets):
   nu,ce=nulls('gate',j,i,ct);certs+=ce
   for kind,body in [('truth',ct)]+[(f'null{k}',body)for k,body in enumerate(nu)]:
    if body is None:continue
    name=f'gate_{j}_{i}_{kind}';s,h=call(name,m,n,body,[[]for _ in range(9)],f['gate_cap_seconds']);stats.append(s);names.append(name)
  seal(names,R/f'GATE_SEAL_{j}.json');grades=[]
  for i,(ct,_)in enumerate(packets):
   hs=hits(f'gate_{j}_{i}_truth');h=selected(hs);ans=read(G/'answers'/f'gate_{j}_{i}.json');correct=0 if h is None else sum(a==b for a,b in zip(flatten(h['text']),flatten(ans['text'])));cert=False
   if h:
    replay(m,ans['w'],ans['q'],ans['text'],ct,n);replay(m,h['w'],h['q'],h['text'],ct,n);cert=True
   neg=[s for s in stats if s['name'].startswith(f'gate_{j}_{i}_null')];nullok=len(neg)==2 and all(s['exhaustive']and s['hits']==0 for s in neg)
   s=next(s for s in stats if s['name']==f'gate_{j}_{i}_truth');unique=s['exhaustive']and len({digest(hh['text'])for hh in hs})==1
   grades.append(dict(plant=i,correct=correct,residual_count=1027-correct,equivalence_certified=cert,exact_reencryption=cert,unique_plaintext=unique,nulls_empty=nullok,recovery=correct>=1007 and cert and(nullok)and(not unique or correct==1027),positive_status=s['status']))
  passed=sum(x['recovery']for x in grades)>=3 and all(x['nulls_empty']for x in grades);res=dict(**spec,label='GATE_PASS'if passed else'GATE_FAIL',rows=grades,recoveries=sum(x['recovery']for x in grades),passed=passed,calls=stats,null_certificates=certs);write(R/f'GATE_{j}.json',res);out.append({k:v for k,v in res.items()if k not in ['calls','null_certificates']});clock('stage3_gate_cell_checkpoint',j=j,passed=passed)
 write(R/'GATE_RESULTS994.json',dict(rows=out));clock('stage3_gates_checkpoint',passed=sum(x['passed']for x in out));return out

def meaningful(pt,alpha):
 abc=ALPH[alpha];strings=[''.join(abc[a]for a in b)for b in pt];protected=set()
 for b,s,c,t,le in PAIRS:
  for body,offset in [(b,s),(c,t)]:protected.update((body,k)for k in range(offset,offset+le))
 year=r'(?:19|20)\d{2}';month=r'(?:0[1-9]|1[0-2])';day=r'(?:0[1-9]|1\d|2[0-8])';sep=''if alpha=='D10'else r'\|*';date=year+sep+month+sep+day;three=date+sep+date+sep+date;date_bodies=[]
 seen=collections.defaultdict(set)
 for b,s in enumerate(strings):
  chunks=[];chunk=''
  for k,c in enumerate(s):
   if k>OPEN[b]and(b,k)not in protected:chunk+=c
   else:
    if chunk:chunks.append(chunk)
    chunk=''
  if chunk:chunks.append(chunk)
  if any(re.search(three,part)for part in chunks):date_bodies.append(b)
  for part in chunks:
   for t in range(len(part)-23):
    block=part[t:t+24]
    if block.isdigit():seen[block].add(b)
 if len(date_bodies)>=3:return dict(trigger=True,criterion='three consecutive calendar dates outside calibration in>=3bodies')
 match=next((x for x,bs in seen.items()if len(bs)>=3),None)
 return dict(trigger=match is not None,criterion='shared24digits outside calibration'if match else'none',block=match)

def eye():
 clock('stage4_before');f=read(R/'FREEZE994.json');authorized=[x for x in read(R/'GATE_RESULTS994.json')['rows']if x['passed']]
 if not authorized:
  write(R/'EYE_RESULTS994.json',dict(rows=[],label='NOT_AUTHORIZED_NO_N_0X_GATE_PASS',eye_values_read=False));clock('stage4_checkpoint',eye_values_read=False);return
 receipt=read(ROOT/'results/c1k1_eye_run_20261102/INPUT_RECEIPT.json');packet=ROOT/'results/c1k1_eye_run_20261102/generated/EYE_INPUT.json'
 assert sha(packet)==receipt['packet_sha256']and sha(packet).startswith('92163ee3');ct=read(packet)['ciphertext'];validate_framing(ct)
 write(R/'EYE_ACCESS994.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),packet_sha256=sha(packet),freeze_sha256=sha(R/'FREEZE994.json'),pushed=read(R/'FREEZE_PUSHED994.json')['commit']))
 out=[]
 for spec in authorized:
  m,alpha,j=spec['model'],spec['alpha'],spec['j'];n=len(ALPH[alpha]);neg=[];cert=[];names=[]
  for i in range(4):
   nu,ce=null904(ct,994900000+4*j+i);cert.append(ce)
   if nu is None:break
   name=f'eye_{j}_null{i}';s,h=call(name,m,n,nu,[[]for _ in range(9)],f['eye_cap_seconds']);neg.append(s);names.append(name)
  seal(names,R/f'EYE_NULL_SEAL_{j}.json');ok=len(neg)==4 and all(s['exhaustive']and not s['hits']for s in neg)
  if not ok:res=dict(**{k:spec[k]for k in ['model','alpha','j']},label='EYE_NULL_UNRESOLVED_OR_NONEMPTY',null_calls=neg,certificates=cert)
  else:
   name=f'eye_{j}_parent';s,hs=call(name,m,n,ct,[[]for _ in range(9)],f['eye_cap_seconds']);seal([name],R/f'EYE_SEAL_{j}.json');witnesses=[]
   for hi,h in enumerate(hs):
    replay(m,h['w'],h['q'],h['text'],ct,n);fixed,hfixed=call(f'eye_{j}_fixed_{hi}',m,n,ct,[[]for _ in range(9)],f['eye_cap_seconds'],h['q'],[[a]for a in h['w']]);assert any(x['text']==h['text']for x in hfixed)
    strings=[''.join(ALPH[alpha][a]for a in b)for b in h['text']];check=meaningful(h['text'],alpha);witnesses.append(dict(text=strings,w=h['w'],q=h['q'],meaningful=check))
    if check['trigger']:
     (R/'ALERT994.md').write_text('# Numeric Eye witness meeting frozen alert trigger\n\n'+json.dumps(witnesses[-1],indent=2)+'\n');break
   res=dict(**{k:spec[k]for k in ['model','alpha','j']},label='EYE_WITNESS'if hs else'EYE_EMPTY'if s['exhaustive']else'EYE_UNRESOLVED',call=s,null_calls=neg,certificates=cert,witnesses=witnesses)
  out.append(res);write(R/f'EYE_{j}.json',res);clock('stage4_cell_checkpoint',j=j,label=res['label'])
  if res.get('witnesses'):break  # Any verified parent key stops for Tier2 inspection.
 write(R/'EYE_RESULTS994.json',dict(rows=out,eye_values_read=True));clock('stage4_checkpoint')
if __name__=='__main__':
 if '--freeze'in sys.argv:freeze()
 elif '--eye'in sys.argv:eye()
 else:gates()
