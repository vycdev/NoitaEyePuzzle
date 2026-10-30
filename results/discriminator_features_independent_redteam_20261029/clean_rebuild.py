"""Rebuild every sealed feature row from the fresh seed-replayed ciphertext stream."""
import hashlib,json,sys,time
from pathlib import Path
from pipeline import build,verify_rows
from aggregate_independent import aggregate

cipher,reference,dest,aggregate_path,deadline=sys.argv[1:]
count=0
with open(cipher) as src,open(reference) as ref,open(dest,'x') as out:
    for a,b in zip(src,ref,strict=True):
        if time.time()>=float(deadline):raise TimeoutError('clean regeneration deadline')
        packet=json.loads(a);saved=json.loads(b)
        row=build(packet['id'],packet['S'],packet['seed'])
        failure=verify_rows([row],[saved],[packet['id']])
        if failure:raise ValueError(f'row {packet["id"]}: {failure}')
        out.write(json.dumps(row,sort_keys=True,separators=(',',':'))+'\n');count+=1
        if count%8==0:print('clean rebuild',count,file=sys.stderr,flush=True)
assert count==512
assert Path(dest).read_bytes()==Path(reference).read_bytes()
assert aggregate(dest)==json.loads(Path(aggregate_path).read_text())
print(json.dumps({'packets':count,'vectors':count*10,'renamed_vectors':count*10,'byte_identical_rows':True,'aggregate_identical':True,'sha256':hashlib.sha256(Path(dest).read_bytes()).hexdigest()}))
