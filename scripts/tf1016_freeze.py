"""Freeze form-conditioned tolerant gates before generating any plants."""
from tf1016_common import *

def entries(A):
 es=[]
 freeze=read(ROOT/'results/marathon74_1012_20261104/MENU_FREEZE1012.json')
 for m in freeze['menus']:
  if m['A']!=A:continue
  p=G/f'menu_{m["family"]}_A{A}.json';assert sha(p)==m['sha256']
  menu=read(p)
  for kind in ['real','D1','D2']:
   for e in menu[kind]:es.append(dict(e,family=m['family']))
 assert len(es)==408
 return es

def main():
 clock('stage1_freeze_before');res=read(R/'RESERVATIONS1016.json');old=read(ROOT/'results/tolerant_gate98_1011_20261104/GATE1011.json');pins=read(R/'PINS1016.json')
 settings={k:old[k]for k in ['model','keyword_domain','initial_deck','alphabets','framing','lengths','shape','e','orthography','orthography_sha256','checker_sha256','certificate','cap_seconds','witness_limit','selection','positive_cap','gate_rule']}
 settings.update(books=res['books'],menu_freeze_sha256=sha(ROOT/'results/marathon74_1012_20261104/MENU_FREEZE1012.json'),engine_sha256=sha(G/'engine'),tables=pins['build1011']['tables'],null_sha256=sha(G/'null1016.dylib'),
  gate_plants=4,wrong_entries_per_plant=20,matched_nulls_per_plant=2,calls_per_alphabet=252,negative_calls_per_alphabet=248,
  construction='1012/1014 menu_plant union-find copier and fork constraints, fresh books, truecrib1011 errors before independent physical encryption; entry prefixes replaced by edited numeric crib converted to letters',
  family_mix='same1012 hidden uniform192real union, frozen new1016 seeds; not a family-stratified prior',
  wrong_guesses='20 seeded uniformly sampled other entries of entire408-entry frozen1012 union; sorted canonical rank with hidden truth; same21entries for plant and both structural nulls',
  seeds=dict(hidden='1016300000+100*A+i',source='1016310000+100*A+i',key='source+10000',errors='1016350000+100*A+i',nulls='1016400000+100*A+4*i+k',eye_nulls='1016900000+4*j+i;j0A27,j1A30'),
  error_law=old['error_law'],sealing='All outputs per alphabet sealed before answer-file read; procedural single-executor separation, not OS-enforced blindness',
  power_check='first plant block63calls forecasts252calls; stop alphabet if projected>1800s, evaluated after>=60s and>=3calls or afterfirstblock; firstblock truth failure stops aftersealing. No retries or regrading. All gate calls must fit1800elapsed s/alphabet',
  eye_menus={str(A):dict(entries=408,sha256=digest(entries(A)))for A in [27,30]},
  eye_rule='gated alphabet only; four904/759 certified Eye-parent nulls, each full408entry menu, all1632calls exhaustiveEMPTY first, then408entries once in frozen canonical order;40machine minutes/A including nulls; each newcall reserves60s',
  eye_packet_sha256=pins['packet_sha256'],eye_shape='933dropc0 nine resets, canonical east1 west1 east2 west2 east3 west3 east4 west4 east5',
  budget='one serial worker plus synchronous child; all elapsed conservatively charged;220machine minutes including20closeout; hard240awake minutes; stage2by95minutes/stage3by160minutes',
  relation_pilot='development only if>=60minutes remain in220minute allowance when Eye stage finishes by160minutes; no Eye freeze or gate credit',
  readability='unchanged A27v3 pinned1014 equations and thresholds; Finnish uses1014 pinned transliteration report-only counterpart, literal full text also reviewed',
  scripts={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('tf1016_*.py'))})
 assert not list((G/'answers').glob('GATE*'))
 write(R/'GATE_FREEZE1016.json',settings)
 text='# Frozen tolerant form gates — step1016\n\nFrozen before any1016plant. '+canon(settings)+'\n\nThe owner gate is >=3/4 at>=98%, every residual certified by the pinned leading-symbol checker and complete legal key re-encryption on all nine bodies; all248negative calls/alphabet must exhaust empty. No capped negative, unfinished range, wrong witness or reused old gate passes. A positive census cap with a complete selected valid text may count.\n\nNo Eye fitting, solver/menu updates, failed-gate retry or regrade. The frozen1012 skeleton forms are hypotheses, not decoded plaintext. All prior artifacts are read-only.\n'
 (R/'GATE1016.md').write_text(text);clock('stage1_frozen',books=[b['book']for b in res['books']])
if __name__=='__main__':main()
