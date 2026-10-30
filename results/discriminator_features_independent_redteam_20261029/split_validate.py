"""Physically verify validator stream, export separate ciphertext-only inputs."""
import json,sys,hashlib
from pathlib import Path
from physical_independent import verify
src,dst=sys.argv[1:3];seed_base=int(sys.argv[3]);n=chars=0
with open(src) as f,open(dst,'x') as g:
 for line in f:
  q=json.loads(line);chars+=verify(q);n+=1
  g.write(json.dumps({'id':str(n-1),'S':q['S'],'seed':seed_base+n-1},separators=(',',':'))+'\n')
print(json.dumps({'packets':n,'characters':chars,'ciphertext_sha256':hashlib.sha256(Path(dst).read_bytes()).hexdigest()}))
