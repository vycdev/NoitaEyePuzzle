from lfn981_common import *
def main():
 clock('stage0_before')
 paths=['AGENTS.md','scripts/m66_968_models.py','results/marathon66_20261103/PROPOSALS.json','scripts/m67_974_models.py','results/marathon67_974_20261103/NAMING_RECIPES.md','scripts/c1k1_eye_frame933.py','scripts/c1k1_eye_common933.py','results/free_naming_crib_972_20261103/ENGINE_SPEC.md','results/fn_redteam_976_20261103/ENGINE_SPEC976.md','results/form_templates_20261102/MENU_RULE.md','results/form_templates_20261102/MENU_BUILD.json']
 pins={p:dict(sha256=sha(ROOT/p),bytes=(ROOT/p).stat().st_size)for p in paths}
 packet=None;menu=None
 rel='results/c1k1_eye_run_20261102/generated/EYE_INPUT.json'
 for clone in [ROOT,Path('/Users/vycdev/code/NoitaEyePuzzle')]+[Path(f'/Users/vycdev/code/NoitaEyePuzzle-lane{k}')for k in range(3,16)]:
  p=clone/rel
  if p.exists():
   h=hashlib.sha256()
   with p.open('rb')as f:
    for block in iter(lambda:f.read(65536),b''):h.update(block)
   assert h.hexdigest()=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
   packet=dict(path=str(p),sha256=h.hexdigest(),hash_only=True,parsed=False);break
 for clone in [ROOT,Path('/Users/vycdev/code/NoitaEyePuzzle')]:
  p=clone/'results/form_templates_20261102/generated/MENU.json'
  if p.exists():
   menu=dict(path=str(p),sha256=sha(p));assert menu['sha256']=='79de1e4985cd20f8658acb5a835e42b4a17ea812507145825088c2535f1331ff';break
 assert packet,'framed packet hash input not found'
 write(R/'PINS.json',dict(files=pins,packet=packet,menu=menu,source_allowlist='968/972/974/976/978 metadata, published public-domain source windows; synthetic only before Stage5 pushed freeze',owned=['scripts/lfn981_*','results/leading_free_naming_981_20261103/','notes/LEADING_FREE_NAMING_20261103.md','notes/pending/step981_IDEAS_ROWS.md']))
 write(R/'START.json',dict(start_utc=START.isoformat(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),awake_cap_seconds=14400,new_cell_cutoff_seconds=10800,machine_cap_seconds=12000,workers=1,external_stall_rule='Consecutive CLOCK gap>1200s with no owned task process: record TIMING_GAP.json; charge toward4h, not3h cutoff. No system/event/process audits.',stage_budgets_minutes=dict(controls=15,whole=30,ladder=70,gate=40,eye=45)))
 write(R/'STAGE0.json',dict(status='PASS',packet=packet,menu=menu));clock('stage0_checkpoint')
if __name__=='__main__':main()
