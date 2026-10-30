#!/usr/bin/env python3
"""Replay only the original 64 groups into new task-owned storage."""
from anatomy_527 import *
from run_527 import verify_pins

def main():
 tag=sys.argv[1]
 assert tag.replace('_','').isalnum() and '/' not in tag,'new simple tag required'
 start=time.monotonic();root=G/tag;root.mkdir(exist_ok=False);verify_pins()
 auth=load(O/'AUTHENTICATION.json')['raw'];b=Path(auth['path']).read_bytes();assert len(b)==auth['bytes'] and hashlib.sha256(b).hexdigest()==auth['sha256']
 originals={q['trial']:q for q in map(json.loads,b.splitlines())};ids=select();assert ids==load(O/'FREEZE.json')['ids']
 plants=node({'mode':'factory','ids':ids});dest=root/'census';build(dest,plants,originals);assert time.monotonic()-start<9600
 validate_route(dest,plants);manifest=directory_manifest(dest);assert manifest==load(O/'CENSUS_SEAL.json')['files']
 # The exact 64 plants are frozen by the physical record; source/key identity is checked by validation.
 elapsed=time.monotonic()-start;assert elapsed<10800
 receipt={'status':'PASS','groups':64,'files_equal_to_original_census':True,'inverse_location_decode_and_ciphertext_counters':True,'all_state_reader_return_stratum_floor_table_and_numerical_prose_bytes_equal':True,'elapsed_seconds':elapsed,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'code':filepin(O/'reproduce_527.py'),'manifest':manifest}
 write(root/'RECEIPT.json',receipt);print(json.dumps({k:v for k,v in receipt.items() if k!='manifest'},indent=2))
if __name__=='__main__':main()
