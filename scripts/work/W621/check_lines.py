import link as c
import json,subprocess,time
start=time.monotonic()
rows=c.base.eyes()
s='\n'.join([str(len(rows))]+[' '.join(map(str,[len(row)]+row)) for row in rows])
packet='\n'.join(' '.join(w)+'\n'+s+'\n'+s for w in c.source())
counts=list(map(int,subprocess.check_output(['generated/work_W621/cross'],input=packet.encode()).split()))
g=json.loads((c.OUT/'lines.json').read_text())['0']
z=json.loads((c.OUT/'tile.json').read_text())
assert counts==g['local']+[g['pairs'],g['joint'][0].get('shared',0),z['joint'][0]['pairs'],z['joint'][0].get('joint',0)]
print(counts,time.monotonic()-start)
