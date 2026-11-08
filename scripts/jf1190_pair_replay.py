"""Fair final-cache R replay for the second selected design; exposed only."""
from jf1190_stage2 import *
def main():
 clock('second_cached_R_start');checkpoint('stage2 cached controls and exposed pilot checkpoint');name=read(R/'SELECTION1190.json')['selected'][1];pp=read(R/'DEV_INPUT_SEAL1190.json')['packets'][name];aa=[read(ROOT/p['answer']['path'])for p in pp];outs=batch([(spec(a,'R'),300,f'cached_dev_{name}_R_{i}')for i,a in enumerate(aa)],f'CACHED_SEAL_{name}_R1190.json');gs=[grade(o,a)for o,a in zip(outs,aa)];row=dict(name=name,rung='R',version='cached exposed replay',grades=gs,powered=any(g['gate_success']for g in gs));dev=read(R/'DEVELOPMENT1190.json');dev['rows'].append(row);write(R/'DEVELOPMENT1190.json',dev);st=read(R/'STAGE2_STATUS1190.json');st['development']=dev['rows'];write(R/'STAGE2_STATUS1190.json',st);write(R/'SECOND_CACHE_REPLAY1190.json',row);clock('second_cached_R_complete')
if __name__=='__main__':main()
