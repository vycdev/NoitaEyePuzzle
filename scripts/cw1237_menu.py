"""Frozen ranked C12 menus through the unchanged gated copy-free SWAP decoder."""
from cw1237_common import *
from cw1237_adapter import spec
from cw1237_runtime import call,grade

def banks():
 b=read(ROOT/'results/cribbank2_1236_20261109/BANK1236_SP.json')['entries'];d=read(ROOT/'results/cribbank2_1236_20261109/DECOYS1236_SP.json')['entries'];r=read(ROOT/'generated/m104_1193/ranked_real.json')[:317];z=read(ROOT/'generated/m104_1193/ranked_decoy.json')[:317]
 entries=[]
 for name,real,dec in [('BANK1236_SP',b,d),('BANK1193',r,z)]:
  assert len(real)==len(dec)
  for rank,(a,c)in enumerate(zip(real,dec)):
   assert c.get('paired_with',c.get('paired_real'))==a['id']
   entries.append(dict(index=len(entries),bank=name,rank=rank,real_id=a['id'],decoy_id=c['id'],real=a['letters'],decoy=c['letters']))
 return entries

def freeze():
 setup();clock('stage3_freeze');p=read(R/'PILOT1237.json');assert p['status']=='POWERED';inputs=read(R/'PINS1237.json');audit=read(R/'INPUT_ORDER_AUDIT1237.json')
 for e in audit['ranked']:assert pin(ROOT/e['path'])==e
 entries=banks();order=G/'inputs/menu_order.json';write(order,entries)
 f=dict(utc=utc(),status='FROZEN_BEFORE_EYE',cap_C=p['cap_C'],pilot=pin(R/'PILOT1237.json'),order=pin(order),real_entries=len(entries),bank_sizes={'BANK1236_SP':280,'BANK1193':317},sequence='BANK1236_SPfrozenrankthenfirst317BANK1193frozen1220rank; eachrealfollowedimmediatelybyitsownpaireddecoy. Four1226structuralparents onfirst4realentriesandonanySATrealentry.',targets=inputs['targets'],host=inputs['host'],menu_rule='MENU_EXCESS iff realSAT>=decoySAT+4 on a complete equal prefix with no CAPPED or UNRUN real/decoy. Every SAT must have legal key, independent1027cell physicalreencryption, C12 opening check and unchanged A27v3. An actual readable realSAT stops research for Tier2.',cutoff=(START+dt.timedelta(hours=3,minutes=15)).isoformat(),caps_are_UNKNOWN=True,workers=1,A27_v3_SHA=RULE,code=[pin(ROOT/f'scripts/cw1237_{n}.py')for n in('adapter','runtime','transport','transport_models','transport_root','transport_solver','verify','readability','menu')])
 dump('FREEZE_MENU1237',f);checkpoint('stage3 exact597entry SWAP cribmenu order frozen beforeEye')


def summary(state,entries):
 prefix=0;real=dec=0;bybank={};statuses={k:collections.Counter()for k in('real','decoy','parent')};exclusions=[]
 for j in entries:
  for kind in('real','decoy'):
   tag=f'menu_{kind}_{j["index"]:04}';o=state.get(tag)
   if o:statuses[kind][o['status']]+=1
   if kind=='real'and o and o['status']=='UNSAT':exclusions.append(dict(index=j['index'],bank=j['bank'],id=j['real_id']))
 for tag,o in state.items():
  if o['kind']=='parent':statuses['parent'][o['status']]+=1
 for j in entries:
  a=state.get(f'menu_real_{j["index"]:04}');b=state.get(f'menu_decoy_{j["index"]:04}')
  if not a or not b or a['status']=='CAPPED'or b['status']=='CAPPED':break
  prefix+=1;real+=a['status']=='SAT';dec+=b['status']=='SAT'
  bybank[j['bank']]=bybank.get(j['bank'],0)+1
 return dict(utc=utc(),complete_equal_prefix=prefix,prefix_by_bank=bybank,prefix_real_SAT=real,prefix_decoy_SAT=dec,MENU_EXCESS=real>=dec+4,counts={k:dict(v)for k,v in statuses.items()},scoped_opening_exclusions=len(exclusions),excluded_entries=exclusions,exclusion_scope='Only these exact frozen C12openings under the fixedSWAP_REGISTER83 V_FREE T1 model, public framing and arbitrarycommon83naming. CapsUNKNOWN; no broader cipher exclusion.',completed_calls=len(state),readable_Eye=any(o.get('readable_candidate')for o in state.values()),state=pin(G/'menu_state.json')if(G/'menu_state.json').exists()else None)

def run():
 setup();clock('stage3_start');pushed('FREEZE_MENU1237');f=read(R/'FREEZE_MENU1237.json');entries=read(ROOT/f['order']['path']);assert pin(ROOT/f['order']['path'])==f['order'];cap=f['cap_C'];end=dt.datetime.fromisoformat(f['cutoff']);state=read(G/'menu_state.json')if(G/'menu_state.json').exists()else{};targets=[]
 for e in f['targets']:
  p=Path(e['path']);assert pin(p)==e;packet=read(p);targets.append(packet['ct'])
 def save():write(G/'menu_state.json',state);dump('MENU1237',summary(state,entries))
 stop=False
 for j in entries:
  i=j['index'];sat=False
  for kind in('real','decoy'):
   tag=f'menu_{kind}_{i:04}'
   if tag in state:sat|=kind=='real'and state[tag]['status']=='SAT';continue
   if(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=cap+20))>=end:stop=True;break
   row=call(spec(targets[0],j[kind]),cap,tag,end);g=grade(row,dict(ct=targets[0],opening=j[kind]));g.update(kind=kind,index=i,bank=j['bank'],rank=j['rank'],id=j[kind+'_id']);state[tag]=g;save();sat|=kind=='real'and row['status']=='SAT'
   if row['status']=='SAT':
    o=read(ROOT/row['output']['path']);text=[''.join(ABC[a]for a in x)for x in o['plaintext']];write(G/f'outputs/{tag}_text.json',text);dump('SAT1237_'+tag,dict(utc=utc(),**g,text=pin(G/f'outputs/{tag}_text.json'),Tier2_required=bool(kind=='real'and g['qualifier'])))
    # A27 acceptance is sufficient to stop. All realSATs also pause for
    # executor Finnish/English inspection before further calls.
    if kind=='real':
     g['pending_text_review']=True;g['readable_candidate']=bool(g['qualifier']);save();checkpoint('stage3 realSAT independent replay andtextreview stop');return
  if stop:break
  if i<4 or sat:
   for parent in range(4):
    tag=f'menu_parent{parent}_{i:04}'
    if tag in state:continue
    if(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=cap+20))>=end:stop=True;break
    row=call(spec(targets[parent+1],j['real']),cap,tag,end);g=grade(row,dict(ct=targets[parent+1],opening=j['real']));g.update(kind='parent',parent=parent,index=i,bank=j['bank'],rank=j['rank'],id=j['real_id']);state[tag]=g;save()
   if stop:break
  if i%25==24:checkpoint('stage3 durable menuprefix '+str(i+1))
 save();checkpoint('stage3 frozenEye menu completed orfullcap timecutoff')
if __name__=='__main__':{'freeze':freeze,'run':run}[sys.argv[1]]()
