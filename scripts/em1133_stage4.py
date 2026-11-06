"""Frozen one-import Eye census. No plaintext selection before owner gate."""
from em1133_core import *
from em1133_consumer import census
from em1133_partial import minimal_core,partial
import em1133_language as language

def main():
 clock('stage4_before');assert read(R/'POWER1133.json')['status']=='POWERED';assert read(R/'PARTIAL_CORE_CONTROLS1133.json')['disagreements']==0
 files=sorted((ROOT/'scripts').glob('em1133_*.py'))+sorted((ROOT/'scripts').glob('em1133_*.cpp'))
 freeze=dict(status='FROZEN_BEFORE_EYE_IMPORT',model='EDGE_ROTORS',files=[pin(p) for p in files],model_sizes=list(sizes('EDGE_ROTORS')),source_prior=pin(R/'PILOT_PROTOCOL1133.json'),power=pin(R/'POWER1133.json'),corescreen=pin(R/'CORE_FINAL1133.json'),masksat=pin(R/'MASKSAT1133.json'),caps=dict(Eye_seconds=30,null_seconds=30,core_query_seconds=60,gate_seconds_per_case=30,Eye_decode_seconds=30),workers=1,threads=1,keys=dict(mechanical=4,affine_namings=6806,tuples=27224),null_seeds=list(range(1133300000,1133300004)),gate_seeds=list(range(1133400000,1133400004)),gate_null_seeds=list(range(1133450000,1133450004)),framed_packet_sha256=PACKET_SHA,framing='933/959originalc1onward,c0removed,ninecommon-resetbodies; identity public chart before49, fixed public independent body charts after49.',null_law='Unchanged1084strict block law; all detected spans/borders,first49/forks,histograms,no doubles;>=30changes;10000deterministic draws. No fallback.',verdicts=dict(DEAD='Complete27224tuple census empty plus independently checked deletion-minimal physical-cell core.',OPEN='Complete finite census nonempty. Freeze fresh4plant/4null owner gate before any Eye plaintext ranking; at least3/4at98%plusprovenequivalence; then one frozen SELECTOR1076Eye decode.',CAPPED='No exclusion or language selection.'),selector_sha256=TABLE_SHA,A27_v3=V3_SHA,owner_rule=read(R/'PINS1133.json')['owner_rule'],Eye_reads_so_far=0,scope='This normalized finite design/naming/framing only. All committed core/mask facts are already exposed calibration; no independent new cipher SIGNAL.')
 write(R/'FREEZE1133.json',freeze);checkpoint('stage4 push FREEZE1133 before single Eye import')
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();remote=subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],cwd=ROOT,text=True).split()[0]
 assert subprocess.check_output(['git','show',head+':'+str((R/'FREEZE1133.json').relative_to(ROOT))],cwd=ROOT)==(R/'FREEZE1133.json').read_bytes();assert not (R/'EYE_READ_STARTED1133.json').exists(),'NO_SECOND_IMPORT'
 write(R/'EYE_READ_STARTED1133.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze_commit=head,observed_remote_head=remote,allowance=1))
 raw=(ROOT/'data/derived/messages.json').read_bytes();rawsha=hashlib.sha256(raw).hexdigest();assert rawsha=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08';source=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];packet=[source[name]['values'][1:] for name in names]
 ip=G/'inputs/EYE_INPUT1133.json';write(ip,dict(ciphertext=packet));assert sha(ip)==PACKET_SHA;assert list(map(len,packet))==L and all(lcp(packet[i],packet[j])==f for i,j,f in TREE) and [a==b for a,b in zip(packet[0][:49],packet[1][:49])]==MASK
 write(R/'EYE_INPUT_RECEIPT1133.json',dict(raw_reads=1,source_sha256=rawsha,framed=pin(ip),freeze_commit=head,names=names,characters=sum(map(len,packet))))
 defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},language.__dict__)
 nulls=[]
 for i,seed in enumerate(freeze['null_seeds']):
  child,cert=language.strict_null(packet,seed);p=G/f'inputs/EYE_NULL_{i}.json';cp_=R/f'EYE_NULL_{i}_CERT1133.json';write(p,dict(ciphertext=child));write(cp_,cert);nulls.append(dict(case=i,seed=seed,input=pin(p),certificate=pin(cp_)))
 write(R/'EYE_NULL_INPUTS1133.json',dict(before_calls=True,rows=nulls));checkpoint('stage4 sole Eye import and strict parent-null commitments')
 rec,sol=census('EDGE_ROTORS',packet,'EYE_CENSUS',cap=30);verdict='CAPPED' if rec['status']!='COMPLETE' else 'OPEN' if rec['keys'] else 'DEAD_PENDING_CORE';proof=None
 if verdict=='DEAD_PENDING_CORE':proof=minimal_core(packet);assert proof['status']=='UNSAT';verdict='DEAD'
 rows=[]
 for row in nulls:
  ct=read(ROOT/row['input']['path'])['ciphertext'];rc,ss=census('EDGE_ROTORS',ct,f'EYE_NULL_{row["case"]}',cap=30);vv='CAPPED' if rc['status']!='COMPLETE' else 'OPEN' if rc['keys'] else 'DEAD';same=False;independent=None
  if proof is not None:
   same=all(ct[f['body']][f['clock']]==f['glyph'] for f in proof['core'])
   if same:independent=dict(status='UNSAT_BY_IDENTICAL_CERTIFIED_CORE',independent_calibration=False)
   elif vv=='DEAD':independent=partial(ct[0]);assert independent['status']=='UNSAT'
  rows.append(dict(case=row['case'],seed=row['seed'],verdict=vv,call=rc,same_cells_as_Eye_core=same,independent=independent))
 write(R/'EYE_CENSUS1133.json',dict(model='EDGE_ROTORS',verdict=verdict,Eye=rec,core=None if proof is None else pin(R/'EYE_MINIMAL_CORE_CERT1133.json'),nulls=rows,raw_imports=1,plaintext_selected=False,owner_gate_required=verdict=='OPEN',scope='Only27224tuples under frozen933framing. Same-core null deaths are not independent calibration.'))
 clock('stage4_complete',Eye_verdict=verdict,null_OPEN=sum(r['verdict']=='OPEN' for r in rows));checkpoint('stage4 full Eye census independent minimal core and null calibration')
if __name__=='__main__':main()
