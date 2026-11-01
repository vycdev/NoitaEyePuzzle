import faulthandler
faulthandler.enable()
print('ENTRY step806 postseal AST inspection',flush=True)
import ast,hashlib,json,time
from pathlib import Path
D=Path(__file__).resolve().parent; H=D.parent/'delayed_rung_reissue_20261101'
assert (D/'INDEPENDENT_SEAL.json').exists()
pins=json.loads((H/'INPUT_PINS.json').read_text()); rel=json.loads((H/'RELOCATION.json').read_text())
out=[]
for name in ('source_probability.py','source_bounds.py','encoder_template795.py'):
    ent=next(x for x in rel if x['destination']==name); pin=next(x for x in pins if x['path']==ent['source'])
    data=(H/name).read_bytes(); digest=hashlib.sha256(data).hexdigest()
    assert digest==ent['copy_sha256']==ent['source_sha256']==pin['sha256'] and len(data)==pin['bytes']
    tree=ast.parse(data); selected=[]
    if name.startswith('encoder'):
        for node in ast.walk(tree):
            if isinstance(node,ast.FunctionDef) and node.name=='source': selected.append(node)
    else:
        selected=[node for node in tree.body if isinstance(node,ast.FunctionDef)]
    assert selected
    text='\n\n'.join(ast.get_source_segment(data.decode(),node) for node in selected)
    (D/'generated'/('extract_'+name)).write_text(text+'\n')
    out.append({'path':str(H/name),'sha256':digest,'bytes':len(data),'definitions':[node.name for node in selected],'extracted_sha256':hashlib.sha256((text+'\n').encode()).hexdigest()})
    print('\nFILE',name,'PIN',digest,'\n'+text)
(D/'COMPARISON_INPUTS.json').write_text(json.dumps({'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'files':out,'historical_top_level_executed':False},indent=2)+'\n')
