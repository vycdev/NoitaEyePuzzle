from common import *
import subprocess
clock('stage0 complete / before Stage1 component projection')
cs=[]
for i in range(4):
 c=components(i);cs.append(c);save(f'generated/components_{i}.json',c)
rows=[];levels=[]
for level in ('L2','L1s','L1r'):
 if level!='L2' and sum(x['fit'] for x in rows if x['level']=='L2')<2:break
 levels.append(level)
 for i in range(4):
  clock(f'before Stage1 {level} pilot_{i}');p=json.loads((G/f'pilot_{i}.packet.json').read_text());c=cs[i]
  rr=c['r'] if level in ('L2','L1r') else [];ss=c['S'] if level in ('L2','L1s') else []
  inp=G/f'{level}_{i}.txt';inp.write_text(packet_text(p,240));cp=G/f'{level}_{i}.components.txt'
  cp.write_text(f'{len(rr)} {len(ss)}\n'+' '.join(map(str,rr))+'\n'+' '.join(map(str,ss))+'\n')
  op=G/f'{level}_{i}.out.json';t=time.monotonic()
  z=subprocess.run([str(G/'ablation'),str(inp),str(cp),str(op),str(G/f'{level}_{i}.progress.json')],env=ENV,timeout=245,capture_output=True,text=True)
  assert z.returncode==0,z.stderr;o=json.loads(op.read_text());seal=dict(path=str(op.relative_to(O)),sha256=sha(op))
  with (O/'ABLATION_SEALS.jsonl').open('a') as f:f.write(json.dumps(seal)+'\n')
  fit='key' in o;ds=legal(o['key'],p) if fit else None
  rows.append(dict(level=level,case=i,fit=fit,distances=ds,process_seconds=time.monotonic()-t,seal=seal,search={k:v for k,v in o.items() if k!='key'}))
  save('ABLATION.json',dict(rows=rows,complete=False));clock(f'checkpoint Stage1 {level} pilot_{i} {o["status"]}')
# Controls for every level, including conditionally skipped levels, are cheap root contradictions.
controls=[]
for level in ('L2','L1s','L1r'):
 p=json.loads((G/'pilot_0.packet.json').read_text());c=cs[0];rr=c['r'][:] if level!='L1s' else [];ss=c['S'][:] if level!='L1r' else []
 if ss:ss=list(range(p['N'])) # not one N-cycle
 else:rr[1]=rr[0] # noninjective bank
 inp=G/f'{level}_corrupt.txt';inp.write_text(packet_text(p,10));cp=G/f'{level}_corrupt.components.txt';cp.write_text(f'{len(rr)} {len(ss)}\n'+' '.join(map(str,rr))+'\n'+' '.join(map(str,ss))+'\n')
 op=G/f'{level}_corrupt.out.json';subprocess.run([str(G/'ablation'),str(inp),str(cp),str(op),str(G/f'{level}_corrupt.progress.json')],env=ENV,check=True,timeout=12)
 o=json.loads(op.read_text());assert o['status']=='UNSAT';controls.append(dict(level=level,corruption='identity S' if ss else 'duplicate readers',result=o))
label='ACTIONS-HARD' if sum(x['fit'] for x in rows if x['level']=='L2')<2 else ('S/READER-HARD' if any(sum(x['fit'] for x in rows if x['level']==l)<2 for l in ('L1s','L1r')) else 'NO-ISOLATED-COMPONENT-BOTTLENECK')
save('ABLATION.json',dict(rows=rows,complete=True,levels_run=levels,controls=controls,outcome=label));clock('Stage1 complete')
