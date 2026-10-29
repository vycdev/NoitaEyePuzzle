"""Recover exact Stage1 wrapper versions; verify against its original code seal."""
from common import *
def main():
 destination=GEN/'archives/confound';destination.mkdir(parents=True,exist_ok=True)
 initial_encoder="""'use strict';
const SP=require('../sparse_delay_chart_20261029/encoders.cjs');
function key(id,b,trial){return SP.key(id,b,trial);}
function engine(k){return SP.engine(k);}
module.exports={key,engine};
"""
 lines=(OUT/'worker.cjs').read_text().splitlines(keepends=True);original=[]
 for line in lines:
  if line.startswith(' if(q.make_null)'):continue
  if line.startswith(' if((i+1)%16'):
   original[-1]=original[-1].rstrip('\n')+line.lstrip();continue
  original.append(line)
 versions={'encoders.cjs':initial_encoder,'worker.cjs':''.join(original)};pins={Path(p['path']).name:p for p in read('CONFOUND_CODE_SEAL.json')['pins']};archived=[]
 for name,body in versions.items():
  path=destination/name;path.write_text(body);z=pin(path);assert z['sha256']==pins[name]['sha256'] and z['bytes']==pins[name]['bytes'],name;archived.append(z)
 for name,p in pins.items():
  if name not in versions:assert pin(p['path'])==p,name
 save('CONFOUND_SOURCE_ARCHIVE.json',dict(status='PASS',original_pins=read('CONFOUND_CODE_SEAL.json'),archived_versions=archived,regeneration='archive_baseline.py reconstructs the two small Stage1 wrappers and checks original SHA256/size. Other Stage1 pinned files are unchanged.',evolution='After Stage1 closed, encoders gained the frozen candidate branches and worker gained make_null-only output. Complete confound packet/score replay is byte-identical under the final wrappers. No prior283/271 source changed.'))
if __name__=='__main__':main()
