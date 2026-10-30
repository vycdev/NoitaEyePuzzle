from common726 import *
import analysis726 as A
def main():
    clock('stage3_forecast_before');chosen=load(D/'SELECTION.json')['chosen'];jobs=load(G/'physical_jobs.json');ts=list(dict.fromkeys(q['trial'] for q in jobs))[:8];wanted=['K0','P5_BASE',*chosen]
    jobs=[q for q in jobs if q['trial'] in ts and q['id'] in wanted];save('generated/profile_jobs.json',jobs)
    node('profile726.cjs',G/'profile_jobs.json',G/'profile_packets.jsonl',timeout=300)
    expected=[p for p in rows(G/'physical_packets.jsonl') if p['trial'] in ts and(p['id'] in wanted or p['id'].removesuffix('_NULL') in wanted)]
    packets=list(rows(G/'profile_packets.jsonl'));assert packets==expected
    profile=load(G/'profile_components.json');rates={};t=time.monotonic()
    for p in packets:
        t0=time.monotonic();A.score(p);v=rates.setdefault(p['id'],dict(calls=0,seconds=0));v['calls']+=1;v['seconds']+=time.monotonic()-t0
    score_seconds=time.monotonic()-t;comp=profile['components'];per_block=0;per_null=0;parts={}
    # All timing categories are disjoint, except residual covers serialization/split.
    for name,v in comp.items():
        if name in ('protected_null','coded_and_null_detector'):
            # Detector calls include 3 coded originals and 4 nulls per block.
            if name=='protected_null':parts[name]=dict(per_null=v['seconds']/v['calls'])
            else:parts[name]=dict(per_coded_or_null_packet=v['seconds']/v['calls'])
        else:parts[name]=dict(per_block=v['seconds']/8)
    timed=sum(v['seconds'] for v in comp.values());assert timed<=profile['wall_seconds']*1.01
    parts['residual']=dict(per_block=max(0,profile['wall_seconds']-timed)/8)
    forecasts={}
    for n in (2048,4096,8192):
        terms={}
        for name,v in parts.items():
            terms[name]=v.get('per_block',0)*n+v.get('per_null',0)*512*len(wanted)+v.get('per_coded_or_null_packet',0)*(n*(len(wanted)-1)+512*len(wanted))
        terms['scoring_originals']=sum(v['seconds']/v['calls']*n for a,v in rates.items() if not a.endswith('_NULL'))
        terms['scoring_nulls']=sum(v['seconds']/v['calls']*512 for a,v in rates.items() if a.endswith('_NULL'))
        # Stage4 includes scoring plus full validation and all summary rebuilding.
        terms['independent_validation_and_rebuild']=max(120,load(D/'PILOT_TIMING.json')['score_seconds']*2)
        seconds=2*sum(terms.values());forecasts[str(n)]=dict(components_seconds=terms,doubled_seconds=seconds,fits_stage4_40_minutes=seconds<=2400,fits_overall_research=seconds<=clock('forecast_'+str(n)))
    fitting=[n for n in (2048,4096,8192) if forecasts[str(n)]['fits_stage4_40_minutes'] and forecasts[str(n)]['fits_overall_research']]
    save('FORECAST.json',dict(status='PASS',profile_blocks=ts,profile_full_packet_identity=True,observed=profile,score_components=rates,per_unit=parts,forecasts=forecasts,largest_fitting_n=max(fitting) if fitting else None,coupling='Whole paired source blocks, half EN/half FI;512 matched nulls per arm/reference, no null allocation scaled down.',reserve_seconds=1500))
    clock('stage3_forecast_checkpoint')
if __name__=='__main__':main()
