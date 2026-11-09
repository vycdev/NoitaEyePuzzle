"""Separate prospective FI replacement cohort; never regrades the old freeze."""
from m110_1228_stage2 import *
from m110_1228_repair_sources import source_packet,book
def freeze():
    clock('FI_recheck_freeze');dump('FI_RECHECK_FREEZE1228',dict(utc=utc(),source=pin(R/'SOURCES_REPAIR1228.json'),models=pin(ROOT/'scripts/m110_1228_models.py'),adapter=pin(ROOT/'scripts/m110_1228_repair_sources.py'),runner=pin(Path(__file__)),
        source_seed_base=1228800000,key_seeds='1228FIrecheck:{designindex}:{case}',n_per_design=200,designs=[x['name'] for x in designs()],
        rule='Identical1216numeric13targets/invertedCDFbands/joint49mask. A separate Stage5source-prior repair, not an extension/regrade of the capped35minuteStage2. Original EN/cohort/root results preserved. No additional Eye calls.',
        freshness='New direct-selected public FIworks versus accessible1204-1225and1227metadata;1226is unauditable at task boundary. No all-history-independent corpus claim.'))
    checkpoint('stage5 freeze replacement Finnish admission cohort before plants')
def main():
    pushed('FI_RECHECK_FREEZE1228');start=clock('FI_recheck_start');rows=[]
    for i,d in enumerate(designs()):
        vals=[];mm=[]
        for j in range(200):
            if j%50==0:clock('FI_recheck:'+d['name']);disk('FI_recheck')
            seed=1228800000+1000*i+j;pt,_=source_packet('FI',seed,book=book('FI','panel',j));checksums(d,pt);k,ss=draw(f'1228FIrecheck:{i}:{j}',d);ct=encode(d,k,ss,pt);assert ct==replay(d,k,ss,pt);vals.append(feats(ct));mm.append(mask(ct))
        a=np.asarray(vals);lo,hi=np.quantile(a,[.025,.975],axis=0,method='inverted_cdf');ok=bool(np.all((lo<=TARGET)&(TARGET<=hi)));inside=np.all((lo<=a)&(a<=hi),axis=1);p=G/f'outputs/FI_recheck_{d["name"]}.json';write(p,dict(features=vals,masks=mm))
        row=dict(name=d['name'],n=200,joint_pass=int(np.sum(inside&mm)) if ok else 0,mask_pass=sum(mm),target_misses=[ORDER[z] for z in range(13) if not lo[z]<=TARGET[z]<=hi[z]],bands=list(map(list,zip(lo.tolist(),hi.tolist()))),bulk=pin(p));rows.append(row);dump('FI_RECHECK_PROGRESS1228',dict(rows=rows));print('FI_RECHECK',d['name'],row['joint_pass'],row['target_misses'],flush=True)
    dump('FI_RECHECK1228',dict(utc=utc(),rows=rows,plants=2400,seconds=clock('FI_recheck_complete')-start,Eye_calls=0,original_outputs_preserved=True,source=pin(R/'SOURCES_REPAIR1228.json')))
    checkpoint('stage5 complete separate2400plant replacement Finnish source check')
if __name__=='__main__':globals()[sys.argv[1]]()
