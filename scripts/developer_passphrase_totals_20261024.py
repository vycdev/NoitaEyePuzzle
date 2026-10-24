"""Metadata-only closeout counts, family/key matrix and preserved-source pins."""
import collections,csv,json,time
import developer_passphrases_20261024 as t
np,base=t.setup()
import dictionary_extra_families as ex,dictionary_legacy_families as leg,dictionary_purho_families as pur
import magician_procedures_20261024 as mag,elmsley_and_classic_20261024 as elm
t.END=time.monotonic()+600;t.guard();keys=t.load('KEYS.json')['keys'];rows=base.load('generated/CONFIGS.json');rows+=[dict(c,frame='full',id=c['id']+'F') for c in rows if c['frame']=='c0_metadata'];menu=set(base.load('RUN_MENU.json')['ids']);ledger=collections.defaultdict(collections.Counter)
def count(f,k,skip,supported):
 r=ledger[(f,k['id'],k['group'])];r['declared_settings']+=1
 if skip:r['historical_dictionary_skips']+=1
 else:
  r['executed_settings']+=1
  r['source_supported_settings' if supported else 'source_unsupported_settings']+=1
for k in keys:
 t.guard();ko=np.array(list(map(ord,k['key'])),np.int64)
 for c in rows:
  skip=k['in_prior_dictionary'] and c['id'] in menu;supported=False if skip else bool(base.core.initialize(ko,np.array(c['vector'],np.int64),137)[-1]);count(c['family'],k,skip,supported)
 for c in base.load('EXTRA_PROTOCOL.json')['records']:
  supported=bool(ex.extinit(ko,c['op'],c['m'],137,c['variant'])[-1])
  for frame in c['frames']:count(c['family'],k,k['in_prior_dictionary'],supported)
 for c in base.load('LEGACY_PROTOCOL.json')['records']:
  for frame in c['frames']:count(c['family'],k,k['in_prior_dictionary'],True)
 for op in range(10):
  supported=not(op in (8,9) and any(c not in pur.old.KEY_ALPHABET for c in k['key']))
  for _ in range(8):count('purho_'+pur.FAMILIES[op],k,k['in_prior_dictionary'],supported)
 for op in (8,9):
  for _ in range(6):count(leg.NAMES[op],k,k['in_prior_dictionary'],True)
 for _ in range(6):count('spritz',k,k['in_prior_dictionary'],True)
 count('h6_syllables',k,False,True)
fields=['family','key_id','group','declared_settings','historical_dictionary_skips','executed_settings','source_supported_settings','source_unsupported_settings']
with (t.OUT/'FAMILY_KEYS.csv').open('w',encoding='utf8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
 for (family,ki,group),r in sorted(ledger.items()):w.writerow(dict(family=family,key_id=ki,group=group,**{k:r[k] for k in fields[3:]}))
summary={}
for group in ['core','flagged']:
 rows2=[(f,ki,r) for (f,ki,g),r in ledger.items() if g==group];tot=collections.Counter()
 for f,ki,r in rows2:tot.update(r)
 summary[group]=dict(**dict(tot),families=len({f for f,_,_ in rows2}),declared_family_key_pairs=len(rows2),source_supported_family_key_pairs=sum(r['source_supported_settings']>0 for _,_,r in rows2),only_historical_family_key_pairs=sum(r['executed_settings']==0 for _,_,r in rows2))
 # Compare metadata counts to actual execution receipts, with only stated correction.
 observed=collections.Counter()
 for stage in ['MAIN','EXTRA']:
  for family,r in t.load(stage+'_'+group+'.json')['by_family'].items():observed['supported']+=r['supported'];observed['executed']+=r['executed'];observed['skips']+=r['historical_skips']
 correction=0 if t.load('EXTRA_'+group+'.json').get('source_domain_guard_applied',False) else t.load('SOLITAIRE_DOMAIN_CORRECTION.json')['groups'][group]['unsupported_executions'];assert summary[group]['source_supported_settings']==observed['supported']-correction+sum(k['group']==group for k in keys),(group,summary[group],observed)
 assert summary[group]['executed_settings']==observed['executed']+sum(k['group']==group for k in keys)
 assert summary[group].get('historical_dictionary_skips',0)==observed['skips']
mag.DEADLINE=elm.DEADLINE=t.DEADLINE
mb,ma,olddecks,_=mag.material();eb,ea,_,_=elm.material();supported_recipes={('magician',r['recipe']) for r in ma}|{('classic',r['recipe']) for r in ea}|{('classic',r['recipe']) for r in elm.material.audit['historical_exact_bank_skips']}
protocol=t.load('PROCEDURE_PROTOCOL_all.json');native=t.load('PROCEDURE_NATIVE_all.json');assert native['configurations']==protocol['unique_feasibility_configurations'] and native['complete_E1']==native['complete_all_nine']==native['capped_decodes']==0
import pickle
banks,decks,decls=pickle.loads((t.GEN/'PROCEDURE_MATERIAL_all.pkl').read_bytes());oldset={d for _,d in olddecks};overlap=[d['id'] for d in decks if d['deck'] in oldset]
procedure={}
for group in ['core','flagged']:
 n=sum(k['group']==group for k in keys);keyids={k['id'] for k in keys if k['group']==group};deckids={d['id'] for d in decks if any(o['key_id'] in keyids for o in d['origins'])}
 procedure[group]=dict(keys=n,declared_recipe_key_pairs=(len(mag.RECIPES)+len(elm.RECIPES))*n,supported_recipe_key_pairs=len(supported_recipes)*n,distinct_initial_decks_referenced=len(deckids),raw_key_deck_declarations=2*n,nominal_settings_with_deck_and_alphabet_aliases=len(banks)*n*2*83*4*2,unique_feasibility_settings_referenced=len(banks)*len(deckids)*83*4)
t.save('TOTALS.json',dict(status='COMPLETE_SCOPED_TIER1',utc=t.utc(),single_key_groups=summary,procedure=procedure,procedure_recipe_names=dict(magician=len(mag.RECIPES),classic=len(elm.RECIPES),supported=len(supported_recipes)),new_decks_identical_to_historical_unkeyed_menu=overlap,procedure_actual=native,paired=t.load('PAIRS.json'),aes=t.load('AES_EYE.json'),h6=t.load('H6.json'),counter_definitions='A single-key family/key pair is one literal spelling plus one named implementation group (CRC variants merged into their seed family; H6 counted separately). A procedure recipe/key pair is one recipe name plus spelling with at least one supported numeric map, even when exactly aliased to a bank already tested. Settings include alphabet, palette, usage, reset/frame and read/deck options. The native necessary-condition test only decrypts E1 unless it completes; no E1 completed. Group-referenced native settings may overlap because decks alias across core/flagged groups.',gate_credit=0))
print(json.dumps(dict(single=summary,procedure=procedure,supported_recipes=len(supported_recipes),prior_deck_overlap=overlap),indent=2),flush=True)
