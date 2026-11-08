"""M1-6 C12 fallback: inherited form bank, paired decoys and frozen caps."""
from mg1189_post import *
from mg1189_prefilter import prefilter,validate

UNIGRAM=[.065,.012,.022,.034,.102,.018,.016,.049,.056,.001,.006,.033,.020,.057,.061,.015,.001,.049,.053,.075,.023,.008,.017,.001,.014,.001,.181]
def tree_check(rows,h=12):
 return all(next((t for t,(a,b)in enumerate(zip(rows[i][:h],rows[j][:h]))if a!=b),h)==min(k,h)for i,j,k in TREE)
defs(ROOT/'scripts/fg1179_geometry.py',{'decoy_entry'},globals())

def prepare():
 clock('fallback_menu_prepare_before');assert(R/'WALL1189.json').exists()
 validate();old=ROOT/'results/formgate_1179_20261107'
 meta=read(old/'MENU1179.json');banks={};pins=[]
 for name in ('real','decoy','legacy'):
  p=ROOT/meta['banks'][name]['path'];assert pin(p)==meta['banks'][name]
  banks[name]=read(p);pins.append(pin(p))
 assert len(banks['real'])==1024 and len(banks['legacy'])==1240
 real=[dict(id=e['id'],kind=kind,prefixes=e['prefixes'])for kind in ('real','legacy')for e in banks[kind]]
 decoy=[dict(id=e['id'],kind='decoy',prefixes=e['prefixes'])for e in banks['decoy']]
 rng=random.Random(1189603000);seen={tuple(e['prefixes'])for e in decoy}
 while len(decoy)<len(real):
  p=decoy_entry(rng)
  if tuple(p)in seen:continue
  seen.add(tuple(p));decoy.append(dict(id=f'DL{len(decoy)-1024:04d}',kind='legacy_decoy',prefixes=p))
 for bank,entries in [('real',real),('decoy',decoy)]:
  assert all(len(e['prefixes'])==9 and all(len(s)>=12 for s in e['prefixes'])for e in entries)
  write(G/f'menu/{bank}.json',entries)
 gate=read(OLD/'OWNER_GATE1186.json');assert gate['status']=='PASS'and gate['Lstar']=='C12'
 write(R/'FREEZE1189M.json',dict(before_any_Eye_byte=True,model='M1-6',config=config(6),paid_bits=read(OLD/'MODEL1186.json')['bits']['6'],owner_gate=pin(OLD/'OWNER_GATE1186.json'),bank_sources=pins,real_count=len(real),decoy_count=len(decoy),banks=[pin(G/f'menu/{bank}.json')for bank in ('real','decoy')],code=pin(ROOT/'scripts/mg1189_menu.py'),prefilter=pin(ROOT/'scripts/mg1189_prefilter.py'),validation=pin(R/'PREFILTER_VALIDATION1189.json'),crib='Full first12 of each of9 bodies, matching1186 C12-gated settings.1179 consumer-specific shorter OPEN projections are not used.',engine=pin(G/'mg1189_solver'),pilot='First8real +8decoy full engine calls at30s, real/decoy interleaved, even if the necessary prefilter rejects, to time and cross-check the pipeline.',remaining='Same30s full-call cap both halves. Largest ranked paired prefix estimated from observed rates; never start a pair without room for both worst-case caps. Sound rejects are completed UNSAT; uncalled survivors UNRUN. No cap shortened.',sizing='new1967 measured-rate sizing: paired cost=mean measured real seconds + mean measured decoy seconds +0.75s overhead, floor with2s minimum; reserve90s for stage checkpoint. Dynamic worst-case pair admission preserves equal exposure.',order='Inherited1024forms then1240LEGACY; within each bank inherited ranked order. Pair real i then decoy i; equal-count decoys include inherited1024 plus1240fresh tree-conditioned unigram draws seed1189603000.',menu_excess='1179 rule: MENU_EXCESS iff realSAT>=decoySAT+4 and equal-count full banks complete with no CAPPED/UNRUN; otherwise NO_MENU_EXCESS if complete, UNRESOLVED if incomplete.',SAT='EverySAT returns a complete key; exact independent reencryption and unchanged A27v3 plus equal-count unigram-shuffle text decoy; readable Eye SAT stops verification.',packet_sha=SHA,science_boundary_awake_seconds=10500))
 clock('fallback_menu_prepare_complete');checkpoint('FREEZE1189M sound prefilter and paired form menu before Eye bytes')

def crib(e):return [[ABC.index(c)for c in s[:12]]for s in e['prefixes']]

def same_cell3_only(ct,e):
 c=crib(e)
 old_killed=any(c[i][3]==c[j][3] and ct[i][3]!=ct[j][3]for i,j in itertools.combinations(range(9),2))
 new_still_killed=any(c[i][2]==c[j][2]and c[i][3]==c[j][3]and ct[i][3]!=ct[j][3]for i,j in itertools.combinations(range(9),2))
 return old_killed,not new_still_killed

def summarize(rows,filters,counts):
 out={}
 for bank,total in counts.items():
  got={r['index']:r for r in rows if r['bank']==bank};cc=collections.Counter()
  for i,f in enumerate(filters[bank]):cc[got[i]['status']if i in got else'UNSAT'if f['status']=='UNSAT'else'UNRUN']+=1
  out[bank]={s:cc[s]for s in ('SAT','UNSAT','CAPPED','UNRUN')}
 complete=all(not c['CAPPED']and not c['UNRUN']for c in out.values())
 label=('MENU_EXCESS'if out['real']['SAT']>=out['decoy']['SAT']+4 else'NO_MENU_EXCESS')if complete else'UNRESOLVED'
 write(R/'MENU1189.json',dict(counts=out,filter_counts={b:dict(collections.Counter(x['status']for x in fs))for b,fs in filters.items()},MENU_EXCESS=label,complete=complete,paired_calls=len(rows)//2,rows=pin(G/'outputs/menu_rows.json'),equal_count_banks=True,full_engine_cap=30))

def run():
 clock('fallback_menu_before');assert read(R/'FREEZE1189M.json')['engine']==pin(G/'mg1189_solver')
 ct=packet();banks={b:read(G/f'menu/{b}.json')for b in ('real','decoy')};filters={};revival={}
 for b,entries in banks.items():
  start=time.monotonic();filters[b]=[prefilter(ct,crib(e))for e in entries]
  q=[same_cell3_only(ct,e)for e in entries]
  revival[b]=dict(total=len(q),old_cell3_killed=sum(a for a,z in q),cell3_revived=sum(a and z for a,z in q),whole_prefilter_survived=sum(f['status']=='SURVIVES'for f in filters[b]),seconds=time.monotonic()-start)
  revival[b]['parts']={name:dict(total=end-st,old_cell3_killed=sum(a for a,z in q[st:end]),cell3_revived=sum(a and z for a,z in q[st:end]),whole_prefilter_survived=sum(f['status']=='SURVIVES'for f in filters[b][st:end]))for name,st,end in [('forms',0,1024),('legacy',1024,len(q))]}
 write(G/'outputs/menu_filters.json',filters);write(R/'PREFILTER_COUNTS1189.json',dict(banks=revival,proof=pin(R/'PREFILTER_VALIDATION1189.json'),note='Cell3revival only means previous letters may receive different tau. Other necessary phase constraints can still reject the form.'))
 rows=[];start=time.monotonic();pilot_times={b:[]for b in banks}
 def do_pair(i,force=False):
  if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+75>10500:return False
  if not force and all(filters[b][i]['status']=='UNSAT'for b in banks):return True
  for b in ('real','decoy'):
   e=banks[b][i];f=filters[b][i];tick=time.monotonic()
   row=dict(bank=b,index=i,id=e['id'],kind=e['kind'],filter=f)
   if f['status']=='UNSAT'and not force:row.update(status='UNSAT',source='sound_prefilter',seconds=0.)
   else:
    fullcrib=[[v if t<12 else -1 for t,v in enumerate(c)]for c in [[*p,*([-1]*(n-12))]for p,n in zip(crib(e),L)]]
    o=call(dict(config=config(6),ct=ct,crib=fullcrib),30,f'menu_{b}_{i:04d}')
    check(o,config(6),ct)
    if f['status']=='UNSAT':assert o['status']!='SAT','Sound prefilter contradicted a full key'
    row.update(status='UNSAT'if f['status']=='UNSAT'else o['status'],engine_status=o['status'],source='sound_prefilter_and_timing_probe'if f['status']=='UNSAT'else'full_engine',seconds=o.get('seconds'),output=o.get('output'))
    if o['status']=='SAT':row['review']=review_sat(o,ct,config(6),'Eye_menu_'+b+'_'+str(i),1189604000+2*i+int(b=='decoy'))
   row['wall_seconds']=time.monotonic()-tick;rows.append(row)
   if force:pilot_times[b].append(row['wall_seconds'])
  write(G/'outputs/menu_rows.json',rows);summarize(rows,filters,{b:len(v)for b,v in banks.items()})
  return True
 for i in range(8):
  if not do_pair(i,True):break
 remaining=10500-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-90
 rate=max(2.,sum(statistics.mean(pilot_times[b])for b in banks)+.75)if all(pilot_times.values())else 70.
 target=min(len(banks['real']),8+max(0,int(remaining/rate)))
 write(R/'MENU_RATE1189.json',dict(pilot_per_half=len(pilot_times['real']),times=pilot_times,estimated_pair_seconds=rate,remaining_science_seconds=remaining,target_paired_prefix=target,equal_caps=30,never_shorten_cap=True))
 for i in range(8,target):
  if not do_pair(i):break
 write(G/'outputs/menu_rows.json',rows);summarize(rows,filters,{b:len(v)for b,v in banks.items()})
 clock('fallback_menu_complete',pairs=len(rows)//2,seconds=time.monotonic()-start);checkpoint('stage2F paired C12 form menu rates and exact results')

def continue_run():
 clock('scaling_menu_before');ct=packet();banks={b:read(G/f'menu/{b}.json')for b in ('real','decoy')}
 filters=read(G/'outputs/menu_filters.json');rows=read(G/'outputs/menu_rows.json');done={r['index']for r in rows}
 for i in range(len(banks['real'])):
  if i in done or all(filters[b][i]['status']=='UNSAT'for b in banks):continue
  if(dt.datetime.now(dt.timezone.utc)-START).total_seconds()+75>12000:break
  for b in ('real','decoy'):
   f=filters[b][i];e=banks[b][i];row=dict(bank=b,index=i,id=e['id'],kind=e['kind'],filter=f)
   if f['status']=='UNSAT':row.update(status='UNSAT',source='sound_prefilter',seconds=0.)
   else:
    c=[p+[-1]*(n-12)for p,n in zip(crib(e),L)]
    o=call(dict(config=config(6),ct=ct,crib=c),30,f'menu_{b}_{i:04d}');check(o,config(6),ct)
    row.update(status=o['status'],source='full_engine',seconds=o.get('seconds'),output=o.get('output'))
    if o['status']=='SAT':row['review']=review_sat(o,ct,config(6),'Eye_menu_'+b+'_'+str(i),1189604000+2*i+int(b=='decoy'))
   rows.append(row)
  write(G/'outputs/menu_rows.json',rows);summarize(rows,filters,{b:len(v)for b,v in banks.items()})
 write(G/'outputs/menu_rows.json',rows);summarize(rows,filters,{b:len(v)for b,v in banks.items()})
 clock('scaling_menu_complete');checkpoint('scaling further paired C12 menu entries')

if __name__=='__main__':
 if sys.argv[1]=='prepare':prepare()
 elif sys.argv[1]=='run':run()
 elif sys.argv[1]=='continue':continue_run()
 else:raise ValueError(sys.argv[1])
