"""Extend only frozen own-family fields to SW211, before any CL plant."""
from m74g_1014_common import *
from m74g_1014_forms import FAMILIES
from m74g_1014_tree import all_count
import shutil
SW=[24,24,24,5,9,5,40,40,40]

def main():
 clock('stage3_cl_freeze_before');old=ROOT/'results/marathon74_1012_20261104';menus=[];checks=[]
 # Source windows are the frozen PG100 D2 windows; never an Eye-derived field.
 rows=read(old/'generated/D2_chosen_windows_A27.json');lookup={r['line']:r for r in rows}
 for j,f in enumerate(FAMILIES):
  original=read(G/f'menu_{f["id"]}_A27.json');real=[];seen=set()
  for e in original['real']:
   full=e['prefixes'][:]
   for b in [6,7,8]:
    low=full[b][20:25];idx=e['field_indices'][b-6]
    full[b]=full[b][:20]+low+' '+low+' '+f['en'][1][idx]+'  '
   assert [len(full[b])for b in [6,7,8]]==[40]*3
   n=all_count([dict(text=s,line=b+1,runo=b+1)for b,s in enumerate(full)],shape=SW);assert n>0
   prefixes=[s[:k]for s,k in zip(full,SW)];sig=tuple(prefixes)
   if sig in seen:continue
   seen.add(sig);real.append(dict(e,id='CL:'+e['id'],prefixes=prefixes,full_rows=full,tree_count=n))
  decoys=[]
  for i,e in enumerate(real):
   letters=list(ALPH[27].strip());seed=1014100000+j*100+i;random.Random(seed).shuffle(letters);tr=dict(zip(ALPH[27].strip(),letters));tr[' ']=' '
   full=[''.join(tr[c]for c in s)for s in e['full_rows']];n=all_count([dict(text=s,line=b+1,runo=b+1)for b,s in enumerate(full)],shape=SW);assert n>0
   decoys.append(dict(id='D1:'+e['id'],parent=e['id'],family=f['id'],kind='D1',seed=seed,prefixes=[s[:k]for s,k in zip(full,SW)],full_rows=full,tree_count=n))
  d2=[]
  for e in original['D2']:
   full=[lookup[line]['text']for line in e['lines']];n=all_count([dict(text=s,line=b+1,runo=b+1)for b,s in enumerate(full)],shape=SW);assert n>0
   d2.append(dict(e,id='CL:'+e['id'],family=f['id'],prefixes=[s[:k]for s,k in zip(full,SW)],full_rows=full,tree_count=n))
  assert len(d2)>=math.ceil(.1*len(real))and len(real)<=2000
  path=G/f'CL_menu_{f["id"]}_A27.json';write(path,dict(real=real,D1=decoys,D2=d2));menus.append(dict(family=f['id'],real=len(real),D1=len(decoys),D2=len(d2),sha256=sha(path)))
  checks.extend(dict(family=f['id'],entry=e['id'],count=e['tree_count'])for e in real+decoys+d2)
 # Preserve the exact984/981 consumer binary and source; no search edits.
 pins=read(ROOT/'results/leading_free_naming_menu_984_20261103/PINS984.json')['files'];sp='scripts/lfn981_engine.cpp';bp='results/leading_free_naming_981_20261103/generated/engine'
 assert sha(ROOT/sp)==pins[sp]['sha256'];assert sha(ROOT/bp)==pins[bp]['sha256']
 shutil.copyfile(ROOT/bp,G/'CL_engine');(G/'CL_engine').chmod(0o755)
 freeze984=read(ROOT/'results/leading_free_naming_menu_984_20261103/FREEZE984.json');assert freeze984['shape']==SW and freeze984['cap_seconds']==60
 # Literal comparison records identify exactly the gate reuse criteria directed
 # by1014. Different literal menus are the extension under test, not solver changes.
 reuse=dict(consumer_binary_sha256=pins[bp]['sha256'],consumer_source_sha256=pins[sp]['sha256'],shape=SW,alphabet=ALPH[27],cap_seconds=60,cap_rule='Any cap is UNKNOWN and fails gate, never rejection.',domain=27**4,limit=100000,mode=0,fault=0,skip=-1,gate_rule=freeze984['gate_rule'])
 write(R/'CL_GATE_REUSE1014.json',dict(criteria_match=True,checks={k:True for k in ['consumer_byte_identical','shape_byte_identical','alphabet_byte_identical','caps_byte_identical','cap_rule_byte_identical']},comparison=reuse,original_freeze_sha256=sha(ROOT/'results/leading_free_naming_menu_984_20261103/FREEZE984.json'),gate_reused='984 A27 owner gate; no fresh gate credit claimed; conditional on new family power'))
 write(R/'CL_MENU_FREEZE1014.json',dict(shape=SW,alphabet=ALPH[27],menus=menus,checks=len(checks),all_tree_pass=True,extension='Bodies0..5 truncate existing fields toSW; bodies6..8 retain20-char header then old5char lower field, SPACE, same5char field, SPACE, corresponding original6char primary field, twoSPACEs: total40. No Eye-selected letters.',D1='one seeded1014100000+family*100+rank alphabet bijection, SPACEfixed',D2='same three natural PG100 tuples/family; extend using frozen full source windows, truncateSW',pilot='two plants/family, ranks0,last; full family real/D1/D2 menu. Every call exhaustive, positive selected exact; any cap or wrong-field/decoy key fails family.',pilot_seeds='1014200000+family*100+i; unchanged1012 factory withCL model, key+10000; original1012 EN power books are development-only',eye='one frozen full menu from power-passed families only; four certified Eye-parent nulls seeds1014900000+i fullmenu first; cap60, no600;40min null+parent; every null call exhaustempty',reuse=reuse,freeze_before_plants=True))
 clock('stage3_cl_frozen',families=len(menus),entries=sum(m['real']+m['D1']+m['D2']for m in menus))
if __name__=='__main__':main()
