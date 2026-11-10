"""Frozen ACTDEC opening menu; actual packet access requires the held-back gate."""
from ot1240_run import *

def prefix_filter(ct,letters):
 # The read card is deterministic under a supplied action word. The unknown
 # initial naming must extend the same injective partial map in every body.
 aa=actions();card={};glyph={};grid,_=schema();vals={}
 for b,row in enumerate(letters):
  h=list(range(83))
  for t,ch in enumerate(row):
   v=ABC.index(ch);cl=grid[b][t]
   if cl in vals and vals[cl]!=v:return dict(status='UNSAT',proof='S3_PREFIX_CLASS',body=b,position=t)
   vals[cl]=v;x=h[aa[v][0]];g=ct[b][t]
   if x in card and card[x][0]!=g:return dict(status='UNSAT',proof='CARD_TWO_GLYPHS',body=b,position=t,card=x,glyph=g,previous=card[x])
   if g in glyph and glyph[g][0]!=x:return dict(status='UNSAT',proof='GLYPH_TWO_CARDS',body=b,position=t,card=x,glyph=g,previous=glyph[g])
   card[x]=(g,b,t);glyph[g]=(x,b,t);h=[h[aa[v][1][j]]for j in range(83)]
 return dict(status='SURVIVES',bound_cards=len(card),necessary_only=True)

def freeze():
 clock('stage4_freeze');assert read(R/'GATE1240.json')['summary'][0]['powered'];gate=read(R/'GATE_FREEZE1240.json');solver=gate['binary']['path'].split('/')[-1]
 layout=read(ROOT/'results/marathon111_1233_20261109/CORRECTED_LAYOUT1233.json');inputs=layout['rows'][:5]
 dump('MENU_FREEZE1240',dict(utc=utc(),gate=pin(R/'GATE1240.json'),bank=pin(G/'pins/BANK1236_SP.json'),decoys=pin(G/'pins/DECOYS1236_SP.json'),bank_freeze=pin(G/'pins/FREEZE_BANK1236_SP.json'),solver=solver,binary=pin(G/solver),code=pin(Path(__file__)),call_cap=gate['cap'],workers=2,inputs=inputs,parents='Exact corrected1230parents0..3 under55d68d544 provenance;4parents on realfirst8entries and anySATreal/decoy; samepoweredcap.',order='BANK1236_SP immutable rank order,real then paireddecoy;after completepair required4parents. Then BANK1193 plus paireddecoys in original file order, subject to complete same-cell/model prefix filter on every108knowncell. No cap escalation or repeats.',BANK1193=[pin(ROOT/'results/marathon104_1193_20261108'/n)for n in('BANK1193.jsonl','DECOYS1193.jsonl')],outputs_rule='EverySAT must independently re-encrypt1027cells and satisfy exact model/source/prefix constraints; unchangedA27v3. Any readable exact EyeSAT stops immediately withTier2ALERTincludingtext,key,rule,commit. CAPPEDandBEAM_EXHAUSTEDareUNKNOWN. Report real/decoy/parent status counts and completeequalprefix; no significance claim selected from menu.',cutoff=(END-dt.timedelta(minutes=25)).isoformat(),budget_sizing='Reserve actual measured pair time plus10seconds before each entry; use maximum observed pairtime for conservative sizing; parents included for first8andSAT. Everychild separatelyhardcapped. Paired real/decoy calls may execute together; order in receipt remains real then decoy.',actual_prior='Allnineopening/S3/entry relationships already exposed in prior design work. Only frozen literal opening guesses are unexamined. No newholdoutEyeclaim.',A27_rule='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69',no_submission=True))
 checkpoint('stage4 frozen ordered opening menu before Eye packet access')

def menu():
 pushed('MENU_FREEZE1240');clock('stage4_start');readability_prepare();f=read(R/'MENU_FREEZE1240.json');assert pin(G/f['solver'])==f['binary'];cap=f['call_cap'];cutoff=dt.datetime.fromisoformat(f['cutoff']);inputs=[]
 for row in f['inputs']:
  p=ROOT/row['local']['path'];assert pin(p)==row['local'];x=read(p);assert list(map(len,x['ct']))==L;inputs.append(x['ct']);event('ACTUAL_ACCESS1240',dict(stage='FROZEN_MENU',label=row['packet'],input=row['local']))
 banks=[('BANK1236_SP',read(G/'pins/BANK1236_SP.json')['entries'],read(G/'pins/DECOYS1236_SP.json')['entries'])]
 banks.append(('BANK1193',[json.loads(s)for s in(ROOT/f['BANK1193'][0]['path']).read_text().splitlines()],[json.loads(s)for s in(ROOT/f['BANK1193'][1]['path']).read_text().splitlines()]))
 rows=[];times=[];stopped=False;complete={};alert=None
 def calls(jobs):
  result=[];native=[];order=[]
  for j in jobs:
   pf=prefix_filter(j['ct'],j['letters']);j['prefilter']=pf
   if pf['status']=='UNSAT':order.append((j,dict(status='UNSAT',source='exact_known_action_prefix_bijection',native_seconds=0)))
   else:
    native.append(dict(ct=j['ct'],language=j['language'],prefix=[[ABC.index(c)for c in s]for s in j['letters']],solver=f['solver'],label=j['id']));order.append((j,None))
  rr=iter(batch(native,cap)if native else[])
  for j,r in order:
   if r is None:r=next(rr)
   op=G/'outputs'/(j['id']+'.json');write(op,r);o={k:v for k,v in j.items()if k not in('ct','letters')};o.update(status=r['status'],output=pin(op),native_seconds=r['native_seconds'])
   if r['status']=='SAT':
    assert replay(r['sigma'],r['plaintext'])==j['ct']and legal(r['latent']);assert all(row[:12]==[ABC.index(c)for c in s]for row,s in zip(r['plaintext'],j['letters']));sf=features(r['plaintext']);o.update(exact_reencryption_cells=1027,A27_v3=sf,readable=sf['accepted_v3'])
    if sf['accepted_v3']and j['kind']in('real','decoy'):
     dump('ALERT1240',dict(utc=utc(),row=o,plaintext=[''.join(ABC[x]for x in row)for row in r['plaintext']],sigma=r['sigma'],model='LATE_S3_KLEIN0_ENDING1',rule=f['A27_rule'],commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()));result.append(o);return result,True
   result.append(o)
  return result,False
 for bank,real,decoy in banks:
  complete[bank]=0
  for i,(a,d)in enumerate(zip(real,decoy)):
   remaining=(cutoff-dt.datetime.now(dt.timezone.utc)).total_seconds();estimate=max(times[-20:],default=cap*(3 if i<8 else 1))+10
   if remaining<estimate:stopped=True;break
   clock('stage4_pair');disk('stage4_pair');begin=time.monotonic();lang=a.get('language','FI'if a['id'].startswith('LETTER')else'EN');jobs=[dict(id=f'menu_{bank}_{i}_{k}',kind=k,bank=bank,index=i,entry=e['id'],language=lang,letters=e['letters'],ct=inputs[0])for k,e in(('real',a),('decoy',d))];pair,alert=calls(jobs);rows+=pair
   if alert:stopped=True;break
   required=[a]if i<8 else[]
   for r,e in zip(pair,(a,d)):
    if r['status']=='SAT'and e not in required:required.append(e)
   unfinished=False
   for e in required:
    paired='decoy'if e is d else'real'
    for p in range(0,4,2):
     if(cutoff-dt.datetime.now(dt.timezone.utc)).total_seconds()<cap+5:unfinished=True;break
     jj=[dict(id=f'menu_{bank}_{i}_{paired}_parent{q}',kind='parent',bank=bank,index=i,parent=q,paired_kind=paired,entry=e['id'],language=lang,letters=e['letters'],ct=inputs[q+1])for q in range(p,p+2)];pr,_=calls(jj);rows+=pr
    if unfinished:break
   if unfinished:stopped=True;break
   complete[bank]=i+1;times.append(time.monotonic()-begin);write(G/'menu_progress.json',dict(rows=rows,complete_prefix=complete,pair_seconds=times));print('MENU',bank,i,[(x['kind'],x['status'])for x in rows if x['bank']==bank and x['index']==i],flush=True)
   if i%8==7:dump('MENU_PROGRESS1240',dict(utc=utc(),complete_prefix=complete,rows=rows));checkpoint('stage4 menu complete pair checkpoint '+bank+' '+str(i+1))
  if stopped:break
 counts={k:dict(collections.Counter(r['status']for r in rows if r['kind']==k))for k in('real','decoy','parent')};dump('EYE_MENU1240',dict(utc=utc(),rows=rows,counts=counts,complete_prefix=complete,measured_pair_seconds=times,readable_Eye=bool(alert),stopped_for_time=stopped and not alert,caps_UNKNOWN=True));unrun=[]
 for bank,real,decoy in banks:
  for i in range(complete.get(bank,0),len(real)):unrun.append(dict(bank=bank,index=i,entry=real[i]['id'],decoy=decoy[i]['id'],cap=cap))
 dump('REQUEST_DRAFT_1240',dict(utc=utc(),status='UNSUBMITTED',calls=unrun,submitted=False,reason='Uncalled frozen menu entries; anyfutureexecution needs explicitdirection and retainedgateconditions.'))
 clock('stage4_complete');checkpoint('stage4 menu counts exact SAT replay and unsubmitted draft')

if __name__=='__main__':globals()[sys.argv[1]]()
