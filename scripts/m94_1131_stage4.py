"""One frozen Eye packet import, legality census and strict parent nulls."""
from m94_1131_language import *
def main():
 clock('stage4_before');assert read(R/'POWER1131.json')['status']=='POWERED';assert read(R/'PRICE1131.json')['status']=='PRICED';assert read(R/'ADMISSION_REQUALIFICATION1131.json')['status']=='PASS';model='SINGLETON_CLOCK'
 banks=G/'inputs/frozen_site_banks.json';write(banks,dict(model=model,site_tables=[site_banks(model,k,L) for k in range(4)]))
 files=['scripts/m94_1131_models.py','scripts/m94_1131_round2_models.py','scripts/m94_1131_static.cpp','scripts/m94_1131_static.py','scripts/m94_1131_literal.py','scripts/m94_1131_round2.py','scripts/m94_1131_stage4.py','scripts/m94_1131_source.py','scripts/m94_1131_language.py']
 freeze=dict(status='FROZEN_BEFORE_EYE_IMPORT',designs=[model],models=pin(R/'PROPOSALS1131.json'),caps=dict(Eye_seconds=30,null_seconds=30,owner_gate_seconds_per_case=30,Eye_decode_seconds=30,hard_watchdog_extra=10),workers=1,threads=1,null_seeds=list(range(1131300000,1131300004)),framed_packet_sha256=PACKET_SHA,framing='933/959 original c1onward, c0removed; nine common reset bodies and A27fixedsourceorder',keys=dict(mechanical_k=4,affine_namings=6806,total=27224),group_sizes=list(sizes(model)),sites=pin(banks),files=[pin(p) for p in files],null_law='Unchanged strict1084; original detected spans and borders literal, first49E1/W1and forks literal, per-body histograms, no doubles, nonrename, >=30changedcells; fixed seeds, max10000draws, no infeasible redraw.',verdicts=dict(DEAD='Complete finite key census empty; independent deletion-minimal physical-cell core required.',OPEN='Complete finite key census nonempty. No selected plaintext before fresh owner gate.',CAPPED='Incomplete/cap; no exclusion, no language selection.'),owner_gate='Only EyeOPEN, POWERED, all4Eye-parent nulls DEAD: freeze4freshplants and4strictnulls, >=3/4at98%plus proven equivalence and exact reencryption; model-uniqueplaintext requires exact. Passing authorizes one same-settings Eye decode.',selector='SELECTOR1076 SHA'+TABLE_SHA,A27_v3=V3_SHA,powered=pin(R/'POWER1131.json'),admission_requalification=pin(R/'ADMISSION_REQUALIFICATION1131.json'),prediction='Whether this finite periodic-homophone/affine-naming domain is empty on the frozen eyes. All prior all-nine opening/isomorph/core facts are already exposed calibration, not held-out evidence.',packet_imports_so_far=0)
 write(R/'FREEZE1131.json',freeze);checkpoint('stage4 push FREEZE1131 before sole Eye packet import')
 # Check the freeze really reached origin/main before the single raw read.
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();remote=subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],cwd=ROOT,text=True).split()[0]
 subprocess.run(['git','merge-base','--is-ancestor',head,'origin/main'],cwd=ROOT,check=True)
 assert subprocess.check_output(['git','show',head+':'+str((R/'FREEZE1131.json').relative_to(ROOT))],cwd=ROOT)==(R/'FREEZE1131.json').read_bytes()
 assert not (R/'EYE_READ_STARTED1131.json').exists(),'NO_SECOND_EYE_IMPORT'
 write(R/'EYE_READ_STARTED1131.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze_commit=head,observed_remote_head=remote,raw_read_allowance=1,freeze=pin(R/'FREEZE1131.json')))
 raw=(ROOT/'data/derived/messages.json').read_bytes();rawsha=hashlib.sha256(raw).hexdigest();assert rawsha=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
 source=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];packet=[source[name]['values'][1:] for name in names]
 ip=G/'inputs/EYE_INPUT1131.json';write(ip,dict(ciphertext=packet));assert sha(ip)==PACKET_SHA
 facts=structural(packet);assert facts['lengths'] and facts['forks']==36 and facts['mask49'] and facts['doubles']==0 and facts['labels']==83
 write(R/'EYE_INPUT_RECEIPT1131.json',dict(raw_reads=1,source_sha256=rawsha,framed_packet=pin(ip),names=names,framing='Drop c0; all nine reset bodies; 933/959',facts=facts,freeze_commit=head))
 nulls=[]
 for i,seed in enumerate(freeze['null_seeds']):
  clock('stage4_null_build_before',case=i);ct,cert=strict_null(packet,seed);p=G/f'inputs/EYE_NULL_{i}.json';write(p,dict(ciphertext=ct));write(R/f'EYE_NULL_{i}_CERT1131.json',cert);nulls.append(dict(case=i,seed=seed,input=pin(p),certificate=pin(R/f'EYE_NULL_{i}_CERT1131.json')))
 write(R/'EYE_NULL_INPUTS1131.json',dict(before_calls=True,rows=nulls));checkpoint('stage4 sole framed Eye import and four strict null inputs')
 rec,sol=static_call(model,packet,'EYE_CENSUS',cap=30);verdict='CAPPED' if rec['status']!='COMPLETE' else 'OPEN' if rec['keys'] else 'DEAD';core=None
 if verdict=='DEAD':
  proof,remaining=forward_certificate(model,packet,'EYE_MINIMAL_CORE');assert proof['status']=='UNSAT';core=pin(R/'EYE_MINIMAL_CORE_CERT1131.json')
 null_results=[]
 for row in nulls:
  clock('stage4_null_call_before',case=row['case']);ct=read(ROOT/row['input']['path'])['ciphertext'];rc,ss=static_call(model,ct,f'EYE_NULL_CENSUS_{row["case"]}',cap=30);vv='CAPPED' if rc['status']!='COMPLETE' else 'OPEN' if rc['keys'] else 'DEAD';proof,_=forward_certificate(model,ct,f'EYE_NULL_{row["case"]}_FINITE');assert (proof['status']=='UNSAT')==(vv=='DEAD');null_results.append(dict(case=row['case'],seed=row['seed'],verdict=vv,call=rc,independent=proof['status']))
 open_count=sum(r['verdict']=='OPEN' for r in null_results);capped=sum(r['verdict']=='CAPPED' for r in null_results);draft=False
 if verdict=='CAPPED' and rec.get('tested'):
  forecast=27224/rec['tested']*rec['seconds'];draft=forecast<40*3600
  if draft:write(R/'REQUEST_DRAFT_1131_READY.json',dict(submitted=False,model=model,forecast_seconds=forecast,basis='Finite fixed-loop tested-key rate; diagnostic only, no new authorization.'))
 write(R/'EYE_CENSUS1131.json',dict(model=model,verdict=verdict,Eye=rec,core=core,nulls=null_results,null_OPEN_rate=dict(OPEN=open_count,total=4,capped=capped),raw_imports=1,plaintext_shown=False,REQUEST_DRAFT_1131_READY=draft,scope='Only these27224mechanical/affine-naming tuples, fixed periodic source-letter groups and post49publiccharts. Not a broad homophony, source-law or TC exclusion.'))
 clock('stage4_complete',Eye_verdict=verdict,null_OPEN=open_count,null_total=4);checkpoint('stage4 complete frozen Eye census minimal core and four null counts')
if __name__=='__main__':main()
