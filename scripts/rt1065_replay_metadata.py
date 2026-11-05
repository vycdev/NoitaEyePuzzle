"""Rebuild only the permitted reservation inventory from recorded Git blobs.
Writes a new ignored file. No current HEAD substitutions, protected aliases,
Eye decoder or plant generator are followed.
"""
from rt1065_common import *
import ast

def main():
    index=read(R/'RESERVATION_REPLAY_METADATA1065.json');records=index['records'];needed={r['blob'] for r in records};raws={}
    allowed={r['blob'] for r in records if r['path'].startswith('results/') and r['path'].count('/')==2 and '/generated/' not in r['path']}
    assert needed==allowed
    denied=['joint_long','jl964','tt1015','tolerant_windows_1015','longjob','long_job','1045','1047','1050','/raw/','/truth/','/answers/']
    for row in records:
        assert not any(s in row['path'].lower() for s in denied)
        if re.search('1063|1064',row['path']):assert 'RESERV' in pathlib.Path(row['path']).name.upper()
    clones=[ROOT]+[ROOT.with_name('NoitaEyePuzzle'+('' if i==1 else '-lane'+str(i))) for i in range(1,16) if i!=2]
    for clone in clones:
        if not needed or not(clone/'.git').exists():continue
        names=sorted(needed);out=subprocess.run(['git','cat-file','--batch'],cwd=clone,input=('\n'.join(names)+'\n').encode(),capture_output=True,check=True).stdout;pos=0
        for oid in names:
            end=out.index(b'\n',pos);header=out[pos:end].decode().split();pos=end+1
            if header[-1]=='missing':continue
            n=int(header[2]);data=out[pos:pos+n];pos+=n+1;assert header[0]==oid and header[1]=='blob';raws[oid]=data;needed.remove(oid)
    assert not needed,('recorded committed metadata unavailable',sorted(needed))
    ids=set();hashes=set()
    # Extract only the original owned scanner function, never stage0 top-level
    # code (which would audit current heads and overwrite historical receipts).
    source=ast.parse((ROOT/'scripts/rt1065_stage0.py').read_text());fn=next(x for x in source.body if isinstance(x,ast.FunctionDef) and x.name=='scan');scope=dict(ids=ids,hashes=hashes,re=re)
    exec(compile(ast.Module(body=[fn],type_ignores=[]),'rt1065_stage0.scan','exec'),scope)
    for oid,data in raws.items():
        entry=next(r for r in records if r['blob']==oid);assert len(data)==entry['bytes'] and hashlib.sha256(data).hexdigest()==entry['sha256'];scope['scan'](json.loads(data))
    result=dict(heads=index['heads'],records=records,used_or_reserved_ids=sorted(ids),hashes=sorted(hashes));out=G/'regenerated_metadata/reservation_inventory.json';write(out,result)
    expected=read(R/'RESERVATIONS1065.json')['inventory'];assert sha(out)==expected['sha256'];print(json.dumps(dict(status='PASS',objects=len(raws),output=pin(out),matches_original_inventory=True)))
if __name__=='__main__':main()
