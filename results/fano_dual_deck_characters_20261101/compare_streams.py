"""Only after both seals: whole bytes AND independently parsed semantics."""
import json
import sys
from runtime import ROOT,entry,write,digest,clock

def compare(left,right):
    clock('comparison:before:'+left+':'+right)
    a=ROOT/'generated'/left;b=ROOT/'generated'/right
    ma=json.loads((a/'SEAL.json').read_bytes());mb=json.loads((b/'SEAL.json').read_bytes())
    assert set(ma)==set(mb) and len(ma)==9
    rows=[]
    for stream in sorted(ma):
        x=(a/(stream+'.json')).read_bytes();y=(b/(stream+'.json')).read_bytes()
        assert digest(x)==ma[stream] and digest(y)==mb[stream]
        byte_equal=x==y;semantic_equal=json.loads(x)==json.loads(y)
        rows.append({'stream':stream,'bytes':len(x),'byte_equal':byte_equal,'semantic_equal':semantic_equal})
        assert byte_equal and semantic_equal,(stream,'required comparison')
    result={'left':left,'right':right,'status':'PASS','streams':rows,'bytes_per_side':sum(r['bytes'] for r in rows)}
    write(ROOT/('COMPARE_'+left.upper()+'_'+right.upper()+'.json'),result)
    clock('comparison:checkpoint:'+left+':'+right)
    print(json.dumps(result))

if __name__=='__main__':entry();compare(*sys.argv[1:])
