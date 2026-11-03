"""Fixed-origin cube pricing. Capped work is never a refutation."""
import time,random,math,json
import z3 as Z

def summarize(rows,build=0):
    from scipy.stats import t
    n=len(rows);pop=83;times=[r['seconds'] for r in rows];mean=sum(times)/n
    variance=sum((x-mean)**2 for x in times)/(n-1) if n>1 else 0
    sd=math.sqrt(variance);se=sd/math.sqrt(n)*math.sqrt((pop-n)/(pop-1))
    upper=build+pop*(mean+float(t.ppf(.8,n-1))*se) if n>1 else None
    capped=sum(r['status']=='UNKNOWN' for r in rows)
    return dict(sample_count=n,population=pop,mean_seconds=mean,sd_seconds=sd,build_seconds=build,estimate_seconds=build+pop*mean,upper80_seconds=upper,capped=capped,capped_fraction=capped/n,reliable_censoring=n==4 and capped/n<=.2,scope='one-level Knuth/HT exhaustive origin-cube sum; statistical80% upper, not worst-case guarantee')

def cubes(s,origin,p,build,cap):
    cfg=p['forecast'];seed=cfg['seed'];samples=random.Random(seed).sample(range(83),4)
    def run(ids,budget):
        ss=Z.Solver();ss.set(threads=1,random_seed=p['solver_seed']%2147483647);ss.add(s.assertions());rows=[];tic=time.monotonic()
        for v in ids:
            left=budget-(time.monotonic()-tic)
            if left<=0:break
            ss.push();ss.add(origin==v);ss.set(timeout=max(1,int(1000*min(cfg.get('cube_cap',8),left))));t0=time.monotonic();z=ss.check();elapsed=time.monotonic()-t0
            rows.append(dict(origin=v,status=str(z).upper().replace('SAT','SAT'),seconds=elapsed,reason=ss.reason_unknown() if z==Z.unknown else None));ss.pop()
        return rows,time.monotonic()-tic
    sample,st=run(samples,max(1,cap-build-1));forecast=summarize(sample,build)
    out=dict(status='FORECAST',sample=sample,sample_origins=samples,seed=seed,seconds=build+st,forecast=forecast)
    if cfg.get('calibration'):
        full,ft=run(range(83),max(1,cap-build-st-1));measured=build+ft
        ratio=max(forecast['estimate_seconds']/measured,measured/forecast['estimate_seconds'])
        work_fraction=st/ft if ft else None
        out.update(full=full,full_cube_seconds=ft,measured_full_seconds=measured,seconds=build+st+ft,factor_error=ratio,sampled_cube_fraction=4/83,sampled_measured_work_fraction=work_fraction,finished=len(full)==83 and all(x['status']!='UNKNOWN' for x in full),calibrated=len(full)==83 and all(x['status']!='UNKNOWN' for x in full) and ratio<=3 and work_fraction<=.10)
    return out
