print('797_FRAMES_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
# Allowlisted saved-frame reconstruction. No packets or source tails opened.
import json
from collections import Counter
from common797 import *
H=ROOT/'results/arc_parity_20261101'
def projected_key(path):
    # Consume tokens only through the end of keys.K0, then close the file.
    # No scanning of later source fields or nearby files.
    with Path(path).open() as f:
        def char():
            c=f.read(1)
            if not c:raise ValueError('TRUNCATED_PREFIX')
            return c
        def string():
            a='"';escaped=False
            while True:
                c=char();a+=c
                if c=='"' and not escaped:return json.loads(a)
                escaped=c=='\\' and not escaped
        found=False
        while not found:
            if char()=='"':found=string()=='keys'
        while char()!='{':pass
        while char()!='"':pass
        assert string()=='K0'
        while char()!='{':pass
        level=1;buf='{';quoted=False;escaped=False
        while level:
            c=char();buf+=c
            if quoted:
                if c=='"' and not escaped:quoted=False
                escaped=c=='\\' and not escaped
            elif c=='"':quoted=True;escaped=False
            elif c=='{':level+=1
            elif c=='}':level-=1
        k=json.loads(buf)
    return {name:k[name] for name in ('S','read','regionF','regionN')}
def orbit(s,start):
    visited=[False]*len(s);order=[];cycles=[]
    for root in [start,*range(len(s))]:
        if visited[root]:continue
        current=root;c=[]
        while not visited[current]:
            visited[current]=True;order.append(current);c.append(current);current=s[current]
        assert current==root
        cycles.append(c)
    return order,cycles
def pins():
    old=read(ROOT/'results/k0_support_criterion_20261101/INPUT_PINS.json')
    seen=[]
    for group in ('constructors','historical_receipts'):
        for e in old[group]:
            p=ROOT/e['path'];assert p.stat().st_size==e['bytes'] and sha(p)==e['sha256'];seen.append(e)
    for key in ('census_input','generated_manifest','constructor_require_manifest'):
        e=old[key];p=ROOT/e['path'];assert p.stat().st_size==e['bytes'] and sha(p)==e['sha256'];seen.append(e)
    manifest={}
    with (ROOT/old['generated_manifest']['path']).open() as f:
        for line in f:
            v=json.loads(line);manifest[v['path']]=v
    return old,manifest,seen
def run(outdir):
    entry('saved_frames');require_controls();outdir=Path(outdir);outdir.mkdir(parents=True,exist_ok=True)
    old,manifest,seen=pins();counts=Counter();strata=Counter();missing=[];cyclescount=Counter();inputfiles=[];indices=set()
    with (ROOT/old['census_input']['path']).open() as f,(outdir/'projections.jsonl').open('w') as dest:
      for line in f:
        saved=json.loads(line);i=saved['index'];assert i not in indices and saved['trial']==788200000+i
        indices.add(i)
        p=H/'generated/main'/f'part{i%2}'/f'keys{i//2+1}'/'keys.jsonl';rel=str(p.relative_to(ROOT));e=manifest.get(rel)
        if e is None or not p.exists():missing.append(dict(index=i,path=rel));continue
        assert sha(p)==e['sha256'] and p.stat().st_size==e['bytes']
        inputfiles.append(e);k=projected_key(p);s=k['S'];r=k['read'];rf=k['regionF'];rn=k['regionN']
        assert sorted(s)==list(range(83)) and len(rf)==41 and len(rn)==42
        assert len(set(r))==len(r) and set(r)<=set(rf) and set(rf).isdisjoint(rn) and set(rf+rn)==set(range(83))
        assert len(r)==(27 if saved['language']=='en' else 30)
        order,cs=orbit(s,r[0]);ct=sorted(map(len,cs));assert ct==saved['S_cycle_types']
        cyclescount[canonical(ct)]+=1
        fo=[v for v in order if v in rf];no=[v for v in order if v in rn]
        mandatory=[v for v in r if s[v] in r];obstructions=[]
        for target in saved['frames']:
            nf,nn=target['sizes'];wf=fo[:nf];wn=no[:nn]
            assert wf==target['WF'] and wn==target['WN'] and sorted(mandatory)==sorted(target['mandatory_read_preimages'])
            blocked=sorted(set(mandatory)-set(wf+wn));assert blocked==sorted(target['unmovable_read_preimages']) and blocked
            # Every supported transposition fixes each listed site; eight do too.
            for t in blocked:assert t in r and s[t] in r and t not in wf+wn
            counts[f'zero_{nf}/{nn}']+=1;counts['obstruction_certificates']+=len(blocked)
            obstructions.append(dict(sizes=[nf,nn],blocked=blocked))
        minimum=max([2]+[fo.index(t)+1 for t in mandatory]);wf=fo[:minimum];wn=no[:2]
        assert set(mandatory)<=set(wf) and len(wf)>=2 and len(wn)==2
        rec=dict(index=i,trial=saved['trial'],language=saved['language'],S=s,read=r,regionF=rf,regionN=rn,
          S_cycle_types=ct,WF=wf,WN=wn,W=wf+wn,prefix_WF=minimum,obstructions=obstructions,key_input=e)
        dest.write(canonical(rec)+'\n');counts['frames']+=1;counts['letters']+=len(r)
        strata[saved['language']]+=1
        if i%512==0:heartbeat()
    meta=read(H/'K0_FRAME_CENSUS.json')
    assert dict(cyclescount)=={canonical(json.loads(k)):v for k,v in meta['cycle_types'].items()} if not missing else True
    assert indices==set(range(4096))
    complete=counts['frames']==4096 and not missing
    result=dict(complete=complete,counts=dict(counts),language_counts=dict(strata),cycle_type_strata=len(cyclescount),
       missing=missing,missing_zero_mass_bounds={k:[counts[k]/4096,(counts[k]+len(missing))/4096] for k in ('zero_14/13','zero_21/20')},
       input_pins=seen,all_key_hashes_verified=len(inputfiles),projections_sha256=sha(outdir/'projections.jsonl'),
       projection_bytes=(outdir/'projections.jsonl').stat().st_size,new_frames=0,packets_opened=0,sources_opened=0,
       native_support_scope='posthoc per-frame orbit-prefix minimum WF and WN=2; descriptive reference only')
    write(outdir/'inputs.json',inputfiles);write(outdir/'summary.json',result)
    checkpoint('saved_frames_complete',complete=complete,counts=dict(counts));return result
if __name__=='__main__':write(D/'INPUTS.json',run(G/'frames'))
