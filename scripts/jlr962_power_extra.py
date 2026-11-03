from jlr962_run import *
import jlr962_independent as I
clock('power_extra_before')
p=read(G/'inputs/plant0.json');t=read(G/'answers/plant0.json');k=t['key'];p['crib']=t['source']['pt'];p['fixed']=dict(D=k['D'],actions_partial={str(a):maps(k)[a*83:(a+1)*83]for a in range(27)},relative_read=[(x-k['read'][0])%83 for x in k['read']]);p['forecast']=dict(seed=962610003,cube_cap=1,calibration=True)
r=call('power_plant0_knowntext',p,120);charge(r['tag'],r['seconds']);z=read(r['output']['path']);assert z['finished'];r.update(factor_error=z['factor_error'],sampled_work_fraction=z['sampled_measured_work_fraction'],calibrated=z['calibrated'],measured_full_seconds=z['measured_full_seconds'],forecast=z['forecast'],supply='fullplaintext+labels+actions+relative readers, absolute origin free')
for op in (G/'native_calibration').glob('plant0_full_*.json'):
 out=read(op)
 if out['status']!='SAT':continue
 origin=int(op.stem.rsplit('_',1)[1]);key=dict(k,D=out['D'],read=[(origin+x)%83 for x in p['fixed']['relative_read']]);assert I.physical(key,out['plaintext'])==p['cipher'];assert out['plaintext']==p['crib']
cal=read(D/'CALIBRATION.json');cal['rows'].append(r);cal['easy_instances_completed']=4;cal['valid_sample_work_instances']=sum(x['sampled_work_fraction']<=.1 for x in cal['rows']);assert cal['valid_sample_work_instances']>=3;cal['reason']+=' The original null sample consumed98.6% of work and is explicitly invalid under the10% rule; a fourth easier supply instance is included without regrading the failed original.';write(D/'CALIBRATION.json',cal);clock('power_extra_complete',factor=r['factor_error'],work_fraction=r['sampled_work_fraction']);print(canon(r))
