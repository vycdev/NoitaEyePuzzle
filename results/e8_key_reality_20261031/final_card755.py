import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common755 import *
get=lambda n:json.loads((D/n).read_text())
if __name__=='__main__':
 z=get('HELD.json');rect=get('RECTANGLE.json');det=get('HELD_DETAILS.json');out={'final':get('FINAL.json')['label'],'E8_rectangle':rect['pooled_E8'],'tail_key_share':{l:rect['languages'][l]['bin33_64']['shares']['key'] for l in LANGS},'held':z,'tail':get('TAIL.json'),'corner':get('CORNER.json'),'power':get('POWER.json'),'selected_control':{}}
 for f in ['S2','E8','J',*FLOORS,'joint','C5']:
  v=det[f];out['selected_control'][f]={'selected':sum(v['languages'][l]['selected_mean'] for l in LANGS)/2,'control':sum(v['languages'][l]['control_mean'] for l in LANGS)/2,'control_minus_selected95':v['shift95']}
 out.update(joint=get('DIRECT_JOINT.json')['rates'],dispersion=get('DISPERSION.json')['groups']['all']['all'],anatomy=get('REALIZED_ANATOMY.json')['groups']['all'],stage6_bits={arm:{k:{'count':v['count'],'bits':v['bits']} for k,v in get('STAGE6_BITS.json')['rates'][arm]['all'].items()} for arm in ['K0','K0_LOW','R_6_3']},eye=get('STAGE6_GROUPS.json')['eye']);save('FINAL_CARD.json',out);print(canon(out),flush=True)
