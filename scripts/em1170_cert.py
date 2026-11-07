"""Exact1167 chronological consumer with soft proposal branch ordering only."""
from em1170_common import *
def invoke(spec,tag):
 ip=G/f'inputs/{tag}.native.txt';op=G/f'outputs/{tag}.raw.json';tp=G/f'outputs/{tag}.trace.jsonl';serialize(spec,ip)
 proposal=spec.get('proposal');n=spec.get('n',83);A=spec.get('A',27)
 if proposal:
  key=proposal['key'];co=[0]*n
  for x,g in enumerate(key['reset']):co[g]=x
  ee=[(key['shifts'][a]-key['bank'][a])%n for a in range(A)]
  with ip.open('a') as f:
   for row in [co,ee,*proposal['plaintext']]:f.write(' '.join(map(str,row))+'\n')
 os.execv(str(G/'certifier'),[str(G/'certifier'),str(ip),str(op),str(tp)])
def exact_call(spec,cap,tag,control=False):
 ip=G/f'inputs/{tag}.cert.json';spec=spec|dict(seconds=max(.02,cap-2));write(ip,spec);mon=child('scripts/em1170_cert.py',[ip,tag],cap,tag)
 op=G/f'outputs/{tag}.raw.json'
 if mon['reason']=='EXIT' and op.exists():raw=read(op);o=decode(raw,spec)
 elif mon['reason'] in ('TIME','MEMORY'):raw={};o=dict(status='CAPPED',reason=mon['reason'])
 else:raise RuntimeError(('certifier implementation error',tag,mon))
 if control and o['status']=='CAPPED' and cap==120:return exact_call(spec,600,tag+'_rerun')
 write(G/f'outputs/{tag}.certified.json',o)
 return o,raw,mon
if __name__=='__main__':invoke(read(sys.argv[1]),sys.argv[2])
