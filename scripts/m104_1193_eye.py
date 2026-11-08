"""Frozen literal C12 menu and inherited LEGACY tail; single solver worker."""
from m104_1193_harness import *
from m104_1193_model import *
from m104_1193_power import fullcrib

def loadbank(p):return [json.loads(s)for s in Path(p).read_text().splitlines()]
def elapsed():return(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
def freeze():
 clock('FREEZE1193_before');assert pin(ROOT/'generated/cd1186/cd1186_solver')==read(ROOT/'results/m1gate_1189_20261108/PINS1189.json')['cached_binary'];assert config(6)==read(ROOT/'results/coldecay_1186_20261108/DECODER_FREEZE1186.json')['config'];assert read(ROOT/'results/coldecay_1186_20261108/OWNER_GATE1186.json')['status']=='PASS';power=read(R/'MENU_POWER1193.json');cap=power['cap'];entries=loadbank(R/'BANK1193.jsonl');dec=loadbank(R/'DECOYS1193.jsonl');assert len(entries)==len(dec)
 src=next(x for x in read(R/'SOURCES1193.json')['books']if x.get('role')=='ranking_training');txt=(ROOT/src['body']['path']).read_text().lower();txt=' '.join(re.sub('[^a-z]+',' ',txt).split())
 tri=collections.Counter(txt[i:i+3]for i in range(len(txt)-2));bi=collections.Counter(txt[i:i+2]for i in range(len(txt)-1))
 def score(e):return sum(math.log((tri[s[t:t+3]]+.5)/(bi[s[t:t+2]]+13.5))for s in e['letters']for t in range(10))/90
 order=sorted(range(len(entries)),key=lambda i:(-score(entries[i]),tuple(entries[i]['letters'])))
 real=[entries[i]for i in order];decoy=[dec[i]for i in order];write(G/'ranked_real.json',real);write(G/'ranked_decoy.json',decoy)
 old=ROOT/'results/m1gate_1189_20261108';oldmeta=read(old/'FREEZE1189M.json');banks={}
 for b in ('real','decoy'):
  p=ROOT/f'generated/mg1189/menu/{b}.json';expect=next(x for x in oldmeta['banks']if x['path']==str(p.relative_to(ROOT)));assert pin(p)==expect;banks[b]=pin(p)
 f=dict(before_Eye_bytes=True,bank=pin(R/'BANK1193.jsonl'),decoys=pin(R/'DECOYS1193.jsonl'),ranked_banks=[pin(G/f'ranked_{b}.json')for b in ('real','decoy')],rank='Descending add-half smoothed English TRAIN219 conditional trigram mean over90trigrams per entry; lexical body tuple tie. Same formula for every persona, paired decoy inherits its real rank.',ranking_training=src,power=pin(R/'MENU_POWER1193.json'),new_menu_authorized=power['status']=='PASS',new_cap=cap,legacy_cap=30,legacy_banks=banks,legacy_prior=pin(old/'MENU1189.json'),prefilter=pin(ROOT/'scripts/m104_1193_prefilter.py'),engine=pin(ROOT/'generated/cd1186/cd1186_solver'),owner_gate=pin(ROOT/'results/coldecay_1186_20261108/OWNER_GATE1186.json'),packet_sha=SHA,packet_path=read(ROOT/'results/coldecay_1186_20261108/FREEZE1186.json')['packet_path'],MENU_EXCESS='RealSAT>=decoySAT+4 and both banks complete over the same executed prefix, with no CAPPED or UNRUN within that prefix. Report full-bank incompleteness separately; finite menu label only.',pilot='8paired entries at equal full caps, sound prefilter rejects count exact UNSAT without solver. Preserve raw pilot wall times. Then select paired prefix from measured8pair rate, worst-case admission, and reserve time for131LEGACYpairs. Resume new-bank pairs only after all131LEGACYpairs.',tail='131survivingLEGACYreal entries in1189frozen order paired with next survivingLEGACYdecoy in1189frozen order; then further new-bank pairs if powered; then repeated single1800sRcalls on1189Finnishplant only if the preceding menu is complete or unpowered. Stop by195awake minutes.',SAT='EveryrealSAT reruns same entry on4certified959parentnulls and reruns paireddecoy at samecap; independent physical exact9body reencryption; frozen A27v3 plus reportonly unigramshuffle. No readability orLM fitting.',parent_nulls=list(range(1193300000,1193300004)),readability_rule=RULE,code=[pin(ROOT/'scripts'/s)for s in ('m104_1193_common.py','m104_1193_model.py','m104_1193_driver.py','m104_1193_harness.py','m104_1193_limit.py','m104_1193_prefilter.py','m104_1193_filter.py','m104_1193_eye.py','m104_1193_null.py','m104_1193_readability.py','m104_1193_review.py')],null_sources=[pin(ROOT/'scripts'/s)for s in('efrt959_nulls.py','m62_null_kernel.cpp','m62_null_detect.cpp')])
 write(R/'FREEZE1193.json',f);checkpoint('FREEZE1193 ranked bank cap equal decoys and LEGACY tail before Eye bytes')
 write(R/'FREEZE_PUSH1193.json',dict(commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),utc=dt.datetime.now(dt.timezone.utc).isoformat()))
 return f

def packet(f):
 clock('stage3_Eye_import_before');head=read(R/'FREEZE_PUSH1193.json')['commit'];subprocess.run(['git','fetch','origin','main'],check=True);assert subprocess.run(['git','merge-base','--is-ancestor',head,'origin/main']).returncode==0
 for x in f['code']+f['null_sources']+[f['engine']]:assert pin(ROOT/x['path'])==x,('FROZEN_DRIFT',x['path'])
 raw=(ROOT/f['packet_path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA;p=G/'inputs/eye_once.json';p.write_bytes(raw);x=read(p);ct=x.get('ct',x.get('ciphertext'));assert list(map(len,ct))==L
 write(R/'EYE_ACCESS1193.json',dict(freeze_commit=head,utc=dt.datetime.now(dt.timezone.utc).isoformat(),packet=pin(p),one_import=True));return ct

def review(o,ct,cfg,tag):
 check(o,cfg,ct);ip=G/f'inputs/review_{tag}.json';op=G/f'outputs/review_{tag}.json';write(ip,dict(output=o['output'],config=cfg,ct=ct,seed=1193605000+sum(map(ord,tag))))
 m=child(['scripts/m104_1193_review.py',ip,op],120,'review_'+tag);assert m['reason']=='EXIT';z=read(op)
 write(R/f'REVIEW_{tag}.json',dict(actual=z['actual'],unigram_shuffle=z['unigram_shuffle'],exact_reencryption=True,rule=RULE,text=pin(op)))
 if z['actual']['accepted_v3']:
  commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();alert=dict(tag=tag,text=z['plaintext'],rule=RULE,commit=commit,review=pin(op));write(R/'ALERT1193.json',alert)
  note=ROOT/'notes/MARATHON104_20261108.md';note.write_text('ALERT: A27v3-readable exact-reencrypting Eye candidate.\n\n'+json.dumps(alert,indent=2)+'\n\n'+note.read_text());checkpoint('ALERT exact candidate evidence')
 return dict(actual=z['actual'],text=pin(op),exact_reencryption=True)

def parents(ct):
 op=G/'inputs/parents.json'
 if op.exists():return read(op)
 m=child(['clang++','-O3','-std=c++17','-dynamiclib','scripts/m62_null_kernel.cpp','scripts/m62_null_detect.cpp','-o',G/'null_938_943.dylib'],120,'null_build',True);assert m['reason']=='EXIT'
 ip=G/'inputs/null_parent.json';write(ip,dict(ct=ct));m=child(['scripts/m104_1193_null.py',ip,op],180,'parent_nulls');assert m['reason']=='EXIT'
 z=read(op);write(R/'PARENTS1193.json',dict(status='PASS',packets=pin(op),certificates=[x['certificate']for x in z]));return z

def summarize(which,banks,filters,rows,prefix):
 counts={};pc={}
 for b in ('real','decoy'):
  got={x['index']:x for x in rows if x['bank']==b};c=collections.Counter();d=collections.Counter()
  for i in range(len(banks[b])):
   status=got[i]['status']if i in got else'UNSAT'if filters[b][i]['status']=='UNSAT'else'UNRUN';c[status]+=1
   if i<prefix:d[status]+=1
  counts[b]={s:c[s]for s in('SAT','UNSAT','CAPPED','UNRUN')};pc[b]={s:d[s]for s in('SAT','UNSAT','CAPPED','UNRUN')}
 complete=all(not x['CAPPED']and not x['UNRUN']for x in pc.values());label=('MENU_EXCESS'if pc['real']['SAT']>=pc['decoy']['SAT']+4 else'NO_MENU_EXCESS')if complete else'UNRESOLVED'
 write(G/f'outputs/{which}_rows.json',rows);write(R/f'{which.upper()}1193.json',dict(counts=counts,executed_prefix=prefix,prefix_counts=pc,prefix_complete=complete,MENU_EXCESS=label,equal_exposure=True,rows=pin(G/f'outputs/{which}_rows.json'),full_bank_complete=all(not c['CAPPED']and not c['UNRUN']for c in counts.values())))

def pair(which,i,banks,filters,ct,cap,rows,boundary=11700):
 # Leave room for both full calls and a realSAT's5matched follow-up calls.
 if elapsed()+7*(cap+5)+180>boundary:return False
 tick=time.monotonic();cfg=config(6)
 for b in('real','decoy'):
  e=banks[b][i];f=filters[b][i];row=dict(bank=b,index=i,id=e['id'],filter=f)
  if f['status']=='UNSAT':row.update(status='UNSAT',source='sound_prefilter',seconds=0.)
  else:
   text=e.get('letters',e.get('prefixes'));o=call(dict(config=cfg,ct=ct,crib=fullcrib([s[:12]for s in text])),cap,f'{which}_{b}_{i:04d}');check(o,cfg,ct);row.update(status=o['status'],source='full_engine',seconds=o.get('seconds'),output=o.get('output'))
   if o['status']=='SAT':
    if b=='real':
     follow=[]
     for j,p in enumerate(parents(ct)):
      q=call(dict(config=cfg,ct=p['ct'],crib=fullcrib([s[:12]for s in text])),cap,f'{which}_parent_{i:04d}_{j}');check(q,cfg,p['ct']);follow.append(dict(status=q['status'],output=q.get('output')))
     de=banks['decoy'][i];q=call(dict(config=cfg,ct=ct,crib=fullcrib([s[:12]for s in de.get('letters',de.get('prefixes'))])),cap,f'{which}_paired_repeat_{i:04d}');check(q,cfg,ct);row['matched_followup']=dict(parents=follow,paired_decoy=dict(status=q['status'],output=q.get('output')))
    row['review']=review(o,ct,cfg,f'{which}_{b}_{i:04d}')
  rows.append(row)
 summarize(which,banks,filters,rows,i+1);clock('pair_complete',which=which,index=i,seconds=time.monotonic()-tick);return True

def main():
 f=freeze();ct=packet(f);powered=f['new_menu_authorized'];newbanks={b:read(G/f'ranked_{b}.json')for b in('real','decoy')};oldbanks={b:read(ROOT/f['legacy_banks'][b]['path'])for b in('real','decoy')}
 allbanks={('new_'+b):e for b,e in newbanks.items()}|{('old_'+b):e for b,e in oldbanks.items()}
 # Unpowered branch never applies the new menu to Eye bytes.
 if not powered:allbanks={k:v for k,v in allbanks.items()if k.startswith('old_')}
 ip=G/'inputs/filters.json';op=G/'outputs/filters.json';write(ip,dict(ct=ct,banks=allbanks));m=child(['scripts/m104_1193_filter.py',ip,op],600,'filters');assert m['reason']=='EXIT';fs=read(op)
 oldfs={b:fs['old_'+b]for b in('real','decoy')};indices={b:[i for i,e in enumerate(oldbanks[b])if i>=1024 and oldfs[b][i]['status']=='SURVIVES']for b in('real','decoy')};assert len(indices['real'])==131
 legbanks={b:[oldbanks[b][i]for i in indices[b][:131]]for b in('real','decoy')};legfilters={b:[oldfs[b][i]for i in indices[b][:131]]for b in('real','decoy')};assert all(len(v)==131 for v in legbanks.values())
 write(R/'LEGACY_PAIRING1193.json',dict(real_indices=indices['real'],decoy_indices=indices['decoy'][:131],law='Each surviving real in1189order paired with next survivingLEGACYdecoy; both frozen30second caps.',original_menu=pin(ROOT/'results/m1gate_1189_20261108/MENU1189.json')))
 write(R/'PREFILTER1193.json',dict(counts={k:dict(collections.Counter(e['status']for e in v))for k,v in fs.items()},bulk=pin(op)))
 parents(ct) # Prebuild and independently certify follow-up controls before any menu call.
 nr=[];lr=[];next_new=0
 if powered:
  nf={b:fs['new_'+b]for b in('real','decoy')};times=[]
  for i in range(8):
   t=time.monotonic()
   if not pair('new',i,newbanks,nf,ct,f['new_cap'],nr,9900):break
   times.append(time.monotonic()-t);next_new=i+1
  rate=max(2.,statistics.mean(times))if times else 2*(f['new_cap']+5)
  # Preserve the primary131pair completion; actual tail rate is measured later.
  legacy_reserve=131*62.5+360
  available=min(9900-elapsed(),11700-elapsed()-legacy_reserve)
  target=min(len(newbanks['real']),next_new+max(0,int(available/max(rate,2*(f['new_cap']+1)))))
  write(R/'MENU_RATE1193.json',dict(pilot_pairs=len(times),pair_seconds=times,measured_mean=rate,legacy_reserve=legacy_reserve,target_prefix=target,calculation_before_scale=True))
  for i in range(next_new,target):
   if elapsed()+2*(f['new_cap']+5)+legacy_reserve>11700:break
   if not pair('new',i,newbanks,nf,ct,f['new_cap'],nr,9900):break
   next_new=i+1
 else:
  write(R/'NEW1193.json',dict(status='MENU_UNPOWERED_NOT_RUN',counts={b:dict(SAT=0,UNSAT=0,CAPPED=0,UNRUN=len(newbanks[b]))for b in('real','decoy')},executed_prefix=0,MENU_EXCESS='NOT_RUN'))
 clock('stage3_complete');checkpoint('stage3 frozen new-menu paired prefix or power wall')
 clock('tail_legacy_before')
 for i in range(131):
  if not pair('legacy',i,legbanks,legfilters,ct,30,lr):break
 write(R/'LEGACY_COMPLETION1193.json',dict(pairs=len(lr)//2,required=131,complete=len(lr)==262))
 checkpoint('tail inherited131LEGACYpaired results')
 if powered and len(lr)==262:
  for i in range(next_new,len(newbanks['real'])):
   if not pair('new',i,newbanks,nf,ct,f['new_cap'],nr):break
   next_new=i+1
 # The absorbing tail never substitutes a repeatedRcall for admissible bank work.
 rrows=[]
 if (not powered or next_new==len(newbanks['real']))and len(lr)==262:
  old=read(ROOT/'results/m1gate_1189_20261108/LADDER_INPUT_SEAL1189.json')['packets'][1];a=read(ROOT/old['answer']['path']);assert a['language']=='FI';cfg=config(3)
  while elapsed()+1810<11700:
   k=len(rrows);o=call(dict(config=cfg,ct=a['ciphertext']),1800,f'Finnish_R_{k}');check(o,cfg,a['ciphertext']);correct=sum(x==y for row,rr in zip(o['plaintext'],a['plaintext'])for x,y in zip(row,rr))if o['status']=='SAT'else None;rrows.append(dict(status=o['status'],correct=correct,output=o.get('output'),seconds=o.get('seconds')));write(R/'FINNISH_R1193.json',dict(rows=rrows,exposed=True,gate_credit=False))
 clock('tail_complete');checkpoint('absorbing tail complete')
if __name__=='__main__':main()
