"""Resume only unfinished Stage2 panels; retain the original35minute budget."""
from m110_1228_stage2 import *
from m110_1228_fast import root,keyroot,checks
def main():
    setup();pushed('NATIVE_AMENDMENT1228');checks();clock('stage2_native_resume')
    start=min(x['charged_awake_seconds'] for x in (json.loads(s) for s in (R/'CLOCK1228.jsonl').read_text().splitlines()) if x['stage']=='stage2_start')
    ads=read(R/'ADMISSION_PROGRESS1228.json')['rows'];roots=read(R/'ROOT_PROGRESS1228.json')['rows'];packets=load_packets();ds=designs()
    for i,d in enumerate(ds):
        if i<len(roots):continue
        assert clock('resume:'+d['name'])-start<2100
        if i>=len(ads):
            rec=dict(name=d['name'],languages={})
            for li,lang in enumerate(('EN','FI')):
                vv=[];mm=[]
                for j in range(200):
                    seed=1228000000+i*1000+li*200+j;pt,_=source_packet(lang,seed,book=book(lang,'panel',j));checksums(d,pt);k,ss=draw(seed+500000,d);ct=encode(d,k,ss,pt);assert ct==replay(d,k,ss,pt);vv.append(feats(ct));mm.append(mask(ct))
                a=np.asarray(vv);lo,hi=np.quantile(a,[.025,.975],axis=0,method='inverted_cdf');ok=bool(np.all((lo<=TARGET)&(TARGET<=hi)));inside=np.all((lo<=a)&(a<=hi),axis=1);p=G/f'outputs/admission_{d["name"]}_{lang}.json';write(p,dict(features=vv,masks=mm))
                rec['languages'][lang]=dict(n=200,joint_pass=int(np.sum(inside&mm)) if ok else 0,mask_pass=sum(mm),target_misses=[ORDER[z] for z in range(13) if not lo[z]<=TARGET[z]<=hi[z]],bands=list(map(list,zip(lo.tolist(),hi.tolist()))),bulk=pin(p))
            rec['unary']=unary_witness(d);rec['counting']=True
            if all(x['joint_pass']>=10 for x in rec['languages'].values()):rec['physical']=physical_witness(d,60)
            else:rec['physical']=dict(status='NOT_REQUIRED_PRIOR_ADMISSION_FAILURE',seconds=0,reason='Same logical conjunction short-circuits after a failed percentile gate; no physical impossibility claim.')
            rec['admitted']=rec['physical']['status']=='WITNESS' and rec['unary']['status']=='WITNESS' and all(x['joint_pass']>=10 for x in rec['languages'].values());ads.append(rec);dump('ADMISSION_PROGRESS1228',dict(rows=ads))
        rec=ads[i];ctrl=[]
        for j in range(200):
            if j%20==0:assert clock('resume_positive:'+d['name'])-start<2100;disk('resume_positive')
            lang=('EN','FI')[j%2];pt,_=legal_source(d,lang,1228100000+i*1000+j,iid=True);k,ss=draw(1228190000+i*1000+j,d);ct=encode(d,k,ss,pt);a,dom=keyroot(d,k,ct);inv={g:z for z,g in enumerate(ss)};assert a['status']=='SURVIVES' and all((dom[g]>>inv[g])&1 for g in dom);z=root(d,ct);assert z['status']=='SURVIVES';ctrl.append(dict(case=j,key=k,unknown=z['status'],true_inverse_preserved=True))
        p=G/f'outputs/root_controls_{d["name"]}.json';write(p,ctrl);rs=[]
        for name,ct in packets:
            assert clock('resume_root:'+d['name']+':'+name)-start<2100;rr=root(d,ct,all_keys=True);p1=G/f'outputs/root_{d["name"]}_{name}.json';write(p1,rr);rs.append(dict(packet=name,status=rr['status'],seconds=rr['seconds'],keys=rr['keys_tested'],first_death=next((x for x in rr['rows'] if x.get('constraint')),None),artifact=pin(p1)))
        eye=rs[0]['status'];pc=collections.Counter(x['status'] for x in rs[1:]);co=(eye=='SURVIVES' and pc['REJECTS']>=6) or (eye=='REJECTS' and pc['SURVIVES']>=6);roots.append(dict(name=d['name'],admitted=rec['admitted'],route=d['route'],Eye=eye,parents=dict(pc),EYE_CONTRAST1228=co,controls=200,control_artifact=pin(p),packets=rs));dump('ROOT_PROGRESS1228',dict(rows=roots));print('RESUMED',d['name'],rec['admitted'],eye,dict(pc),flush=True)
    eligible=[x for x in roots if x['admitted'] and x['route']!='c'];retained=[] if not eligible or all(x['Eye']=='REJECTS' for x in eligible) else [x['name'] for x in sorted(eligible,key=lambda x:x['Eye']!='SURVIVES')[:3]]
    dump('ADMISSION1228',dict(utc=utc(),rows=ads,admitted=[x['name'] for x in ads if x['admitted']]))
    dump('EYE_CONTRAST1228',dict(utc=utc(),rows=roots,retained=retained,EYE_CONTRAST1228=any(x['EYE_CONTRAST1228'] for x in roots),disclosed_calibration=True))
    dump('DEATH_CERTIFICATES1228',dict(rows=[dict(name=x['name'],death=x['packets'][0]['first_death'],one_line=x['name']+': '+str(x['packets'][0]['first_death'])) for x in roots if x['Eye']=='REJECTS']))
    dump('STAGE2_1228',dict(utc=utc(),seconds=clock('stage2_complete')-start,proposed=12,admitted=len(eligible),retained=retained,positive_controls=2400))
    checkpoint('stage2 complete unchanged admissions and native equivalence-checked roots')
if __name__=='__main__':main()
