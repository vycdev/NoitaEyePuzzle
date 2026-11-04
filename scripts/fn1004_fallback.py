"""Predeclared A1/A30 fallback in an isolated owned receipt scope.

The pinned counter, consumer, D1, source-window, null and grading functions are
reused unchanged. Only IO paths, fresh seeds and source exclusions differ.
"""
from fn1004_common import *
MAIN_R=R;MAIN_G=G
import shutil
import fn1004_common as common
import fn1004_campaign as campaign
import fn1004_search as search
import fn1004_sourceplant as sourceplant
import fn1004_freshness as freshness
import fn1004_freeze as freezer
import fn1004_close as closer

PARENT=sys.argv[2]if len(sys.argv)>2 else'KANTELETAR_R2_A30'
J=next(i for i,a in enumerate(read(MAIN_R/'MENU1004.json')['arms'])if a['arm']==PARENT)
ARM=next(a for a in read(MAIN_R/'MENU1004.json')['fallbacks']if a['arm']==PARENT+'_A1')
SCOPE=MAIN_R/('fallback_'+PARENT)

def configure():
 global R,G
 R=SCOPE;G=R/'generated'
 for n in ['tmp','cache','inputs','outputs','answers','books','tables']:(G/n).mkdir(parents=True,exist_ok=True)
 for mod in list(sys.modules.values()):
  if getattr(mod,'__name__','').startswith('fn1004_'):mod.R=R;mod.G=G
 campaign.SAVED=campaign.loadcalls();sourceplant.CACHE={}
 original=freshness.inventory
 def inventory():
  ids,hashes,rows=original();f=read(MAIN_R/'FRESHNESS1004.json')
  for b in f['chosen']:
   ids.add(b['book']);hashes.update(b[k]for k in ['raw_sha256','normalized_sha256','collapsed_sha256','plant_text_sha256'])
  rows.append(dict(path=str((MAIN_R/'FRESHNESS1004.json').relative_to(ROOT)),sha256=sha(MAIN_R/'FRESHNESS1004.json'),ids=[b['book']for b in f['chosen']],hashes=sorted({b[k]for b in f['chosen']for k in ['raw_sha256','normalized_sha256','collapsed_sha256','plant_text_sha256']})))
  return ids,hashes,rows
 freshness.inventory=inventory

def prepare():
 clock('fallback_prepare_before',parent=PARENT)
 for name in ['engine27','engine30','null1004.dylib','source_specs.json']:
  shutil.copyfile(MAIN_G/name,G/name)
 for p in (MAIN_G/'tables').glob('*.actions'):shutil.copyfile(p,G/'tables'/p.name)
 for name in [f'menu_{ARM["arm"]}.json',f'reserved_{ARM["arm"]}.json',f'windows_{ARM["source"]}_{ARM["representation"]}_{ARM["A"]}.json']:
  shutil.copyfile(MAIN_G/name,G/name)
 for name in ['PINS1004.json','CAPS1004.json','MENU_PUSHED1004.json']:shutil.copyfile(MAIN_R/name,R/name)
 build=read(MAIN_R/'BUILD1004.json');build.update({str(p.relative_to(ROOT)):sha(p)for p in list((G/'tables').glob('*.actions'))+[G/'engine27',G/'engine30',G/'null1004.dylib']});write(R/'BUILD1004.json',build)
 write(R/'MENU1004.json',dict(arms=[ARM],fallbacks=[],parent_menu_sha256=sha(MAIN_R/'MENU1004.json'),same_frozen_menu=True,short_pool_rule=read(MAIN_R/'MENU1004.json')['short_pool_rule']))
 power=campaign.power_arm(ARM,J+4);write(R/'POWER1004.json',dict(arms=[power],owner_gate_credit=False));write(G/'active_arms.json',[ARM]);clock('fallback_power_checkpoint',result=power)
 if not power['eligible']:
  write(R/'FALLBACK_BLOCK1004.json',dict(stage='power',reason='Fresh fallback power did not pass; no fallback gate orEye allowed'));return
 freshness.main();freshness.main(True);assert read(R/'FRESHNESS_CLOSE1004.json')['credited'];freezer.main()
 f=read(R/'FREEZE1004.json');f.update(parent_arm=PARENT,scope='Predeclared fallback after unresolved A30wrongreal call; root A4freeze andreceipts stayunchanged',source_exclusion='958-1003 actualusedbooks/allhashes plusall16root1004gatebooks',parent_menu_sha256=sha(MAIN_R/'MENU1004.json'))
 f['seeds'].update(power=f'1004200000+10000*{J+4}+i; keyseed+10000',gate=f'1004800000+10000*{J}+i; keyseed+10000',gate_menu=f'1004840000+10000*{J}+i',gate_null=f'1004860000+10000*{J}+i',eye_parent_null=f'1004900000+4*{J}+i',eye_menu='1004700000+i; scopedarmindex0')
 write(R/'FREEZE1004.json',f)
 for name in ['GATE1004.md','EYE_RUN1004.md']:(R/name).write_text('# Frozen predeclared Finnish A1/A30 fallback\n\n```json\n'+json.dumps(f,indent=2,ensure_ascii=False)+'\n```\n')
 clock('fallback_freeze_checkpoint',arm=ARM['arm'],books=[b['book']for b in f['source_books']])

def generate():
 assert read(R/'GATE_PUSHED1004.json')['pushed'];clock('fallback_generate_before');seals=[];plans=[]
 for i,b in enumerate(read(R/'FREEZE1004.json')['source_books']):
  seed=1004800000+10000*J+i;src=sourceplant.packet('A30',b['book'],seed);sourceplant.provenance(src);ans,ct=campaign.keyed(src['plaintext'],30,seed+10000,ARM['model']);e=dict(id=f'GATE_TRUE_{ARM["arm"]}_{i}',kind='real',prefixes=[''.join(ALPH[30][c]for c in row[:n])for row,n in zip(ans['text'],ARM['shape'])]);m,hidden=campaign.submenu(ARM,e,1004840000+10000*J+i);ans.update(hidden=hidden,source=src,book=b['book']);ip=G/'inputs'/f'GATE_{ARM["arm"]}_{i}.json';ap=G/'answers'/f'GATE_{ARM["arm"]}_{i}.json';mp=G/f'GATE_menu_{ARM["arm"]}_{i}.json';write(ip,dict(ct=ct));write(ap,ans);write(mp,m)
  assert campaign.independent_blocks(ct)==campaign.native_blocks(ct,'938_943');null,cert=campaign.generate(ct,1004860000+10000*J+i,extra_pairs=campaign.PAIRS);assert cert['label']=='NULL_CERTIFIED';np=G/'inputs'/f'GATE_NULL_{ARM["arm"]}_{i}.json';write(np,dict(ct=null,certificate=cert));seals.append(dict(arm=ARM['arm'],plant=i,seed=seed,book=b['book'],input_sha256=sha(ip),answer_sha256=sha(ap),menu_sha256=sha(mp),null_sha256=sha(np),forks=36,copied_passages=18));plans.append(dict(arm=ARM['arm'],plant=i,hidden=hidden))
 write(R/'GATE_INPUT_SEAL1004.json',dict(plants=seals,before_solver=True));write(G/'gate_plans.json',plans);clock('fallback_generate_checkpoint',plants=4)

def eye():
 assert not(MAIN_R/'EYE_HIT1004.json').exists(),'Stop allruns afteranylegalEye key'
 freshness.main(True);assert read(R/'FRESHNESS_CLOSE1004.json')['credited']
 original=campaign.generate
 def seeded(parent,seed,*args,**kw):
  if 1004900000<=seed<1004900004:seed+=4*J
  return original(parent,seed,*args,**kw)
 campaign.generate=seeded;campaign.eye()

if __name__=='__main__':
 configure();{'prepare':prepare,'generate':generate,'gate':campaign.gate,'eye':eye,'close':closer.main}[sys.argv[1]]()
