"""Price an unsubmitted one-opening menu request; never runs a menu or Eye."""
from fnob979_common import *
def main():
 tab=read(R/'CELL_TABLE.json');cells=tab['one_x_draft_cells'];assert not tab['gate_cells'],'0x eligible gates need their authorized full protocol first'
 if not cells:
  write(R/'STAGE_ELIGIBILITY.json',dict(owner_gate='NOT_ELIGIBLE',eye='NOT_ELIGIBLE',one_x_request='NOT_NEEDED',reason='No BEAM_0X or BEAM_1X-only cell; all-weak stop if all cells weak. No Eye packet or parent-null builder accessed.'));return
 menu=read(OG/'MENU.json')['alphabets'];out=[]
 for c in cells:
  A=c['A'];entries=len(menu[str(A)]);cap=c['caps']['1x'];out.append(dict(rule=c['rule'],A=A,B=c['widths']['1x'],cap_seconds=cap,menu_entries=entries,four_plant_menu_plus_four_null_cap_machine_minutes=(4*entries+4)*cap/60,eye_parent_plus_four_null_menu_cap_machine_minutes=5*entries*cap/60))
 write(R/'REQUEST_DRAFT_979.json',dict(status='DRAFT_UNSUBMITTED_DO_NOT_EXECUTE',recipient='lane3 after joint job;976 owns944-menu1x route this cycle',cells=out,decoder_freeze_sha256=sha(R/'PILOT_FREEZE.json'),decoder_binary_sha256=sha(G/'ordered.dylib'),models_sha256=sha(B977/'MODELS.json'),menu_sha256=sha(OG/'MENU.json'),protocol='Fresh public books checked by ID and normalized hash against958-978source registries and972/977books; conditioned18-copy construction with18/18and36/36checks; entire frozen944menu includes hidden true entry, no supplied entry ID;4fresh plants and4matched structural nulls, all selected outputs sealed before answer reveal. Same98%plus proven-equivalence owner gate and exact re-encryption. This is a price, not execution or approval. Eye access requires passed fresh gate and pushed Eye freeze first.'))
 write(R/'STAGE_ELIGIBILITY.json',dict(owner_gate='NO_0X_CELL',eye='NOT_ELIGIBLE',one_x_request='DRAFT_UNSUBMITTED',cells=len(cells)))
if __name__=='__main__':main()
