from cg1027_common import *
# Exposed 1x benchmark, same independent992 binary, no gate or freshness credit.
p=historical(H981/'inputs/ladder2_3_plant.in');a=read(H981/'answers/ladder2_3.json');d=[83,27,9,300,100000,0]
for v in a['w']:d += [1,v]
d+=p['q']
for c,r in zip(p['ct'],p['cr']):d += [len(c),len(r),*c,*r]
ip=G/'inputs/exposed992_1x.in';op=G/'outputs/exposed992_1x.jsonl';ip.write_text(' '.join(map(str,d))+'\n');began=time.monotonic()
with ip.open()as fi,op.open('w')as fo:subprocess.run([str(H992/'engine')],stdin=fi,stdout=fo,check=True,timeout=330)
out=[json.loads(s)for s in op.read_text().splitlines()];assert out[-1]['nodes']==12470940 and out[-1]['status']=='EXHAUSTIVE';assert len(out)==2 and out[0]['q']==a['q']and out[0]['keyword']==a['w'];assert decode(p['ct'],a['w'],a['q'])==a['source']['plaintext']
wall=time.monotonic()-began
write(R/'EXPOSED_1X_REPLAY1027.json',dict(status='PASS',historical_nodes=12470940,observed=out[-1],exact=True,known_letters=sum(map(len,p['cr'])),correct=1027,credit=False,wall_seconds=wall,input=pin(ip),output=pin(op),timing='Runs beside one serial pilot solver, as allowed second numerical worker; this overlap is separately charged in ACCOUNTING1027'))
