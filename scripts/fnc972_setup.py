from fnc972_common import *
def main():
 clock('stage0_before')
 pins={};paths=['notes/INITIAL_DECK_VARIANTS_20261103.md','results/initial_deck_960_20261103/EQUIVALENCE.md','notes/NAMING_NONAFFINE_20261103.md','notes/FORM_TEMPLATES_20261102.md','notes/ALPHABET_SHORTRULE_20261103.md','results/form_templates_20261102/MENU_RULE.md','results/form_templates_20261102/MENU_BUILD.json','results/form_templates_20261102/EYE_DECOYS.json','scripts/alph969_source.py','scripts/alph969_shortref.py','scripts/naming951_free.cpp','scripts/naming951_independent.cpp','scripts/a30_speed942_engine.cpp','scripts/a27_speed946_engine.cpp']+[f'results/form_templates_20261102/SKELETON_{r}.md'for r in RULES]
 for rel in paths:p=ROOT/rel; pins[rel]=dict(sha256=sha(p),bytes=p.stat().st_size)
 # Stream the public framed packet solely to authenticate it; do not parse Eye values.
 candidates=[ROOT/'results/c1k1_eye_20261102/generated/EYE_INPUT.json',ROOT/'results/c1k1_eye_20261103/generated/EYE_INPUT.json',ROOT/'results/form_templates_20261102/generated/EYE_INPUT.json']
 frame=[]
 for p in candidates:
  if p.exists():
   h=hashlib.sha256()
   with p.open('rb')as f:
    for block in iter(lambda:f.read(65536),b''):h.update(block)
   assert h.hexdigest()=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f';frame.append(dict(path=str(p.relative_to(ROOT)),sha256=h.hexdigest(),hash_only=True));break
 # Authenticate menu if copied generated assets exist. Otherwise regeneration is owned.
 menu=ROOT/'results/form_templates_20261102/generated/MENU.json'
 assets=dict(menu_exists=menu.exists(),menu_sha256=sha(menu)if menu.exists()else None,frame=frame)
 slot=subprocess.check_output([str(Path.home()/'eyeloop/longjob_runner.sh'),'status'],text=True).strip()
 write(R/'START.json',dict(start_utc=START.isoformat(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),awake_cap=14400,machine_cap=12000,workers=1,slot=slot,owned=['scripts/fnc972_*','results/free_naming_crib_972_20261103/','notes/FREE_NAMING_CRIB_20261103.md','notes/IDEAS.md','data/research-map.json','research-map.html'],frame_commitment='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',input_policy='synthetic only before passed owner gates; frame hash-only allowed at pins; no forbidden step paths or private fixture'))
 write(R/'PINS.json',dict(files=pins,assets=assets));write(R/'FOLD_STAGE0.json',fold());clock('stage0_checkpoint',pending_folded=len(read(R/'FOLD_STAGE0.json')),**assets)
if __name__=='__main__':main()
