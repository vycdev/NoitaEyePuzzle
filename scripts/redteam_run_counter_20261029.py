"""JSON adapter for the independent bounded native counter."""
import json,pathlib,subprocess
from redteam_detector_20261029 import ROOT,OUT,checkpoint,save
BIN=OUT/'generated/counter'
AE={(6,7,67,101,70),(7,8,33,66,32),(7,8,67,100,65),(1,2,28,56,33),(6,8,67,97,68)}
def run(bodies,maps,seconds=600,nodes=2000000000,max_length=8):
    lines=[f'{len(bodies)} {len(maps)}']
    lines += [str(len(b))+' '+' '.join(map(str,b)) for b in bodies]
    for m in maps:
      flag=int((m['i'],m['j'],m['start'],m['end'],m['other_start']) in AE)
      lines.append(' '.join(map(str,[m['i'],m['j'],m['start'],m['end'],m['offset'],flag,len(m['arrows'])]+[v for p in m['arrows'] for v in p])))
    p=subprocess.run([str(BIN),str(seconds),str(nodes),str(max_length)],input='\n'.join(lines),text=True,capture_output=True,timeout=seconds+10)
    return json.loads(p.stdout)
if __name__=='__main__':
    if (OUT/'STAGE2_INITIAL.json').exists():raise RuntimeError('initial receipt already exists; never overwrite')
    checkpoint('stage2_start')
    b=json.load(open(OUT/'SAVED_BODIES.json'));m=json.load(open(OUT/'INDEPENDENT_MAPS.json'))
    # Use exact saved MAPS order only as an explicit canonical-order receipt.
    expected=json.load(open(ROOT/'results/passage_map_group_structure_20261029/MAPS.json'))
    result=run(b,expected)
    save('STAGE2_INITIAL.json',dict(original_source_consulted=False,result=result,independent_maps_result=run(b,m)))
    print(json.dumps(result,indent=2));checkpoint('stage2_initial_computed')
