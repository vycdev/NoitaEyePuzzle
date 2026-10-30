from common import *
import sys,math,itertools,statistics
sys.set_int_max_str_digits(0)
from fractions import Fraction as F
from ideal716 import Ideal,key_mass,split,rational_bracket
from stats716 import compact_calibration,sign_test
from finalize547 import minimum_power

def score(record):
    root=REPO/record['root'];stem=record['stem'];p=json.loads((root/f'generated/solver/{stem}.input.json').read_text())['params']
    out=json.loads((root/f'generated/solver/{stem}.output.json').read_text());model=json.loads((root/'generated/language_model.json').read_text());scorer=Ideal(model);rows=out['rows']
    before=time.monotonic();weights={};sources={}
    for i,r in enumerate(rows):
        if F(r['A_weight'])==0:continue
        source=scorer.likelihood(p,split(r['plaintext'],p['lengths']));assert source>0
        sources[i]=source;weights[i]=source*key_mass(p,r)
    eligible=record['eligible_indices'];z=sum((weights[i] for i in eligible),F(0));fullz=sum(weights.values(),F(0))
    ipost={i:weights[i]/z for i in eligible};fullpost={i:w/fullz for i,w in weights.items()}
    iw=min(eligible,key=lambda i:(-ipost[i],rows[i]['plaintext']));b2=record['B2_index'];ti=record['truth_index']
    oldlogs={i:rows[i]['B2_log2'] for i in eligible};m=max(oldlogs.values());raw={i:2**(v-m) for i,v in oldlogs.items()};bz=math.fsum(raw.values());bpost={i:raw[i]/bz for i in eligible}
    bw=min(eligible,key=lambda i:(-bpost[i],rows[i]['plaintext']));maxb=max(bpost.values())
    floats={i:float(q) for i,q in ipost.items()};maxdiff=max(abs(floats[i]-bpost[i]) for i in eligible)
    result=dict(stem=stem,n=record['n'],classes=len(rows),positive=len(weights),eligible=eligible,truth=ti,I_index=iw,B2_global_index=b2,B2_conditional_index=bw,I_win=iw==ti,B2_win=b2==ti,B2_conditional_win=bw==ti,I_C=float(ipost[iw]),I_C_bracket=rational_bracket(ipost[iw]),B2_C=maxb,B2_full_C=out['arms']['B2']['max_posterior'],I_p_B2_global=float(ipost.get(b2,F(0))),I_full_C=float(max(fullpost.values())),max_abs_B2_I_posterior_difference=maxdiff,conditional_posteriors={str(i):dict(I=float(ipost[i]),I_bracket=rational_bracket(ipost[i]),B2=bpost[i]) for i in eligible},seconds=time.monotonic()-before)
    save(f'generated/exact/{stem}.json',dict(record=record,weights={str(i):str(w) for i,w in weights.items()},source_likelihoods={str(i):str(w) for i,w in sources.items()},posteriors={str(i):str(w) for i,w in ipost.items()},full_posteriors={str(i):str(w) for i,w in fullpost.items()},result=result))
    return result

def cached(record):
    f=ROOT/f"generated/exact/{record['stem']}.json"
    return json.loads(f.read_text())['result'] if f.exists() else score(record)

def timing():
    clock('stage2_before_eight_tie_timing');assert read('CONTROLS.json')['status']=='PASS';p=read('PROTOCOL.json');records={r['stem']:r for r in read('AUTHENTICATION.json')['records']};rows=[]
    for stem in p['timing_ids']:
        row=cached(records[stem]);rows.append(row);print(stem,row['seconds'],row['I_C'],flush=True)
    seconds=statistics.mean(r['seconds'] for r in rows);width=max(float(F(r['I_C_bracket'][1])-F(r['I_C_bracket'][0])) for r in rows)
    save('TIMING.json',dict(status='PASS',ids=p['timing_ids'],rows=rows,mean_seconds_per_tie=seconds,max_bracket_width=width,projected100_seconds=100*seconds,available_stage3_seconds=2400,power_check=read('POWER_CHECK.json'),checkpoint=clock('stage2_complete_checkpoint')))

def census():
    clock('stage3_before_census');assert read('TIMING.json')['status']=='PASS';records=read('AUTHENTICATION.json')['records'];results=[]
    for record in records:
        row=cached(record);results.append(row);print(row['stem'],row['I_win'],row['I_C'],flush=True)
    save('CENSUS_ROWS.json',dict(status='PASS',rows=results,checkpoint=clock('stage3_census_scored_checkpoint')))
    summaries={}
    for n in (9,7):
        rows=[r for r in results if r['n']==n];exact=[read(f'generated/exact/{r["stem"]}.json') for r in rows]
        probs=[F(x['posteriors'][str(r['I_index'])]) for x,r in zip(exact,rows)];bprobs=[F(x['posteriors'].get(str(r['B2_global_index']),'0')) for x,r in zip(exact,rows)]
        c=sum(probs,F(0))/len(probs);b=sum(F.from_float(r['B2_C']) for r in rows)/len(rows)
        powerref=json.loads((FAST/'POWER.json').read_text())['pooled'];widths=[len(r['eligible']) for r in rows];seconds=powerref['seconds_per_tie']
        cb=rational_bracket(c);bcb=rational_bracket(b)
        power={label:minimum_power(widths,F(q),seconds) for label,q in zip(('lower','upper'),cb)}
        summaries[str(n)]=dict(n=len(rows),I_C=float(c),I_C_bracket=cb,B2_C=float(b),B2_C_rounding_bracket=bcb,C_gap=float(c-b),I_full_C_mean=statistics.mean(r['I_full_C'] for r in rows),B2_full_C_mean=statistics.mean(r['B2_full_C'] for r in rows),I_realised=sum(r['I_win'] for r in rows),B2_realised=sum(r['B2_win'] for r in rows),I_predicted_wins=float(sum(probs,F(0))),I_calibration=compact_calibration(probs,sum(r['I_win'] for r in rows)),B2_calibration_under_I=compact_calibration(bprobs,sum(r['B2_win'] for r in rows)),B2_own_calibration=compact_calibration([F.from_float(r['B2_C']) for r in rows],sum(r['B2_conditional_win'] for r in rows)),paired_sign_test=sign_test(sum(r['I_win'] and not r['B2_win'] for r in rows),sum(r['B2_win'] and not r['I_win'] for r in rows)),disagreement_ids=[r['stem'] for r in rows if r['I_index']!=r['B2_global_index']],max_abs_posterior_difference=max(r['max_abs_B2_I_posterior_difference'] for r in rows),power=power,seconds_per_tie_from613=seconds,conditioning='eligible A tie; same full top set on all100',B2_mean_full_minus_conditional=statistics.mean(r['B2_full_C']-r['B2_C'] for r in rows))
        save(f'generated/exact/C_N{n}.json',dict(C=str(c),B2_C_float_mean=str(b),I_probabilities=list(map(str,probs)),B2_decision_probabilities=list(map(str,bprobs))))
    save('CEILING.json',dict(status='PASS',summaries=summaries,checkpoint=clock('stage3_complete_checkpoint')))
    print({n:{k:v for k,v in x.items() if k in ('I_C','I_C_bracket','I_realised','I_predicted_wins','max_abs_posterior_difference','paired_sign_test','disagreement_ids')} for n,x in summaries.items()},flush=True)
if __name__=='__main__':
    {'timing':timing,'census':census}[sys.argv[1]]()
