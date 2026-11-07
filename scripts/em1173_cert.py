"""Unchanged1170/1167consumer, scoped storage; hints are branch order only."""
from em1173_common import *
spec=read(sys.argv[1]);tag=sys.argv[2];ip=G/f'inputs/{tag}.native.txt';op=G/f'outputs/{tag}.raw.json';tp=G/f'outputs/{tag}.trace.jsonl';serialize(spec,ip)
proposal=spec.get('proposal');n=spec.get('n',83);A=spec.get('A',27)
if proposal:
 key=proposal['key'];co=[0]*n
 for x,g in enumerate(key['reset']):co[g]=x
 ee=[(key['shifts'][a]-key['bank'][a])%n for a in range(A)]
 with ip.open('a') as f:
  for row in [co,ee,*proposal['plaintext']]:f.write(' '.join(map(str,row))+'\n')
os.execv(str(G/'certifier'),[str(G/'certifier'),str(ip),str(op),str(tp)])
