from pathlib import Path
import json,subprocess
from physical import Machine
out=Path(__file__).resolve().parent
key={'deck':[2,4,0,1,3],'read':[0,2], 'F':[0,1,2], 'N':[3,4], 'actions':[[1,0,3,2,4],[3,1,0,4,2]]}
other=dict(key,deck=[(x+10)%83 for x in key['deck']])
# Five ciphertext labels must be a complete site permutation, so use a five-label relabel.
other['deck']=[(x+1)%5 for x in key['deck']]
a=Machine('TB3',key,268000002,[0,1]);b=Machine('TB3',other,268000002,[0,1]);w=[(i*i+i//3)%2 for i in range(40)]
x=a.run(w);y=b.run(w);changed=w[:];changed[25]^=1;z=b.run(changed)
assert a.run(x,True)==w and b.run(y,True)==w and b.run(z,True)==changed
path=out/'generated'/'physical_detector_fixture.json';path.write_text(json.dumps({'preserved':[x,y],'broken':[x,z]})+'\n')
subprocess.run(['node',str(out/'detector_fixture.cjs'),str(path)],check=True)
