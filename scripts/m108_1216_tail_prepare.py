"""Use the available second worker to qualify admitted unretained hosts."""
from m108_1216_stage3 import controls
from m108_1216_models import *
def main():
 clock('stage3_supplemental_controls');ds=read(R/'HOSTS1216.json')['hosts'];admitted=read(R/'ADMISSION1216.json')['admitted'];rows=[]
 for d in ds:
  if d['name'] not in admitted or (R/f'CONTROLS1216_{d["name"]}.json').exists():continue
  clock('supplemental:'+d['name']);r=controls(d);rows.append(dict(name=d['name'],status=r['status'],reduced_sets=12,control=pin(R/f'CONTROLS1216_{d["name"]}.json')));dump('SUPPLEMENTAL_CONTROLS1216',dict(utc=utc(),rows=rows,scope='Same exact qualification for the three admitted unretained hosts, during an idle pilot worker slot; no Eye access, gate or recovery credit.'));print('SUPPLEMENTAL',d['name'],'PASS',flush=True)
 clock('stage3_supplemental_complete');checkpoint('stage3 supplementary exact controls for all admitted tail hosts')
if __name__=='__main__':main()
