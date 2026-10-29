"""Execution/receipt driver; independent scoring lives in card_redteam_20261029."""
import csv, hashlib, json, math, os, subprocess, sys, time
from pathlib import Path
import card_redteam_20261029 as C
ROOT,OUT,GEN=C.ROOT,C.OUT,C.GEN
HISTORY=[('step79','t01_tracker_followup_20261029','PACKET_STATISTICS.tsv'),('step80','tracker_cyclic_embedding_20261029','CONFIRMATION_VALUES.tsv')]
def lines(p):
    with Path(p).open() as f:
        for line in f:yield json.loads(line)
def filehash(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run_node(mode,jobs,label):
    src=GEN/(label+'_jobs.json');dst=GEN/(label+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n')
    if not dst.exists():
        with (GEN/(label+'_worker.log')).open('w') as log:
            subprocess.run(['node','--single-threaded','--v8-pool-size=1','scripts/card_redteam_20261029.cjs',mode,str(src),str(dst)],cwd=ROOT,env=C.env(),stdout=log,stderr=log,check=True,timeout=3000)
    return dst

def stage2():
    C.checkpoint('stage2_before');summaries={};diffs=[];verifications=[];allrows=[]
    for stage,directory,tsv in HISTORY:
        with (ROOT/'results'/directory/tsv).open() as f:historical=list(csv.DictReader(f,delimiter='\t'))
        if stage=='step79':historical=[x for x in historical if x['stage']=='confirmation']
        assert len(historical)==(1600 if stage=='step79' else 1200)
        jobs=[{'id':x['id'],'trial':int(x['trial'])} for x in historical]
        old_path=Path('/Users/vycdev/code/NoitaEyePuzzle/results')/directory/'generated/confirmation_packets.jsonl'
        if old_path.exists():path=old_path;source='saved'
        else:path=run_node('historical',jobs,stage);source='regenerated'
        manifest=json.loads((ROOT/'results'/directory/'GENERATED_MANIFEST.json').read_text())
        expected=next(x for x in manifest['files'] if x['path'].endswith('/confirmation_packets.jsonl'))
        actual=filehash(path);same=actual==expected['sha256']
        verifications.append({'stage':stage,'input':source,'roundtrip_packets':len(historical),'bytes':path.stat().st_size,'sha256':actual,'historical_sha256':expected['sha256'],'byte_identical_to_historical':same})
        if not same:raise RuntimeError('historical packet bytes do not reproduce')
        cert=json.loads((ROOT/'results'/directory/'CLOSURE_CERTIFICATES.json').read_text())
        certified={(x['id'],int(x['trial'])):x['certified_lower_bound'] for x in cert['rows']}
        groups={};begin=time.monotonic()
        with (GEN/(stage+'_scored.jsonl')).open('w') as out:
            for index,(old,packet) in enumerate(zip(historical,lines(path),strict=True)):
                assert packet['id']==old['id'] and packet['trial']==int(old['trial'])
                assert packet['key_hash']==old['key_hash'] and packet['source_sha']==old['source_sha']
                new,details=C.score(packet);new.update(id=old['id'],trial=int(old['trial']),stage=stage)
                delta=[];unknown=[]
                for k in C.SCALARS:
                    if abs(new[k]-float(old[k]))>1e-9:delta.append({'item':k,'historical':old[k],'independent':new[k]})
                for k in C.THRESHOLDS:
                    raw=old.get(k,'NA')
                    if k=='closures' and raw in ['NA','None','null','']:
                        bound=certified.get((old['id'],int(old['trial'])),0)
                        if bound>=69:before=True
                        else:before=None;unknown.append({'item':k,'independent':new['hits'][k],'independent_count_or_bound':new[k],'status':new['closure_status']})
                    else:before=float(raw)>=C.THRESHOLDS[k]
                    if k=='triangle_agreements':before=before and float(old['triangle_failures'])==0
                    if before is not None and before!=new['hits'][k]:delta.append({'item':k,'historical_pass':before,'independent_pass':new['hits'][k]})
                    if k not in ['closures'] and abs(new[k]-float(raw))>1e-9:delta.append({'item':k+'_numeric','historical':raw,'independent':new[k]})
                if new['doubles']!=int(old['doubles']):delta.append({'item':'doubles'})
                if delta or unknown:diffs.append({'stage':stage,'id':old['id'],'trial':int(old['trial']),'disagreements':delta,'previously_unknown':unknown})
                groups.setdefault(old['id'],[]).append(new);out.write(json.dumps(new)+'\n')
                allrows.append(new)
                if index%100==0:print(json.dumps({'stage':stage,'scored':index,'of':len(historical),'seconds':time.monotonic()-begin}),flush=True)
        summaries[stage]={law:C.summarize(rows) for law,rows in groups.items()}
        C.save('STAGE2_CHECKPOINT.json',{'completed_stage':stage,'summaries':summaries,'disagreements_and_unknowns':diffs,'packet_verifications':verifications})
        C.checkpoint('stage2_'+stage+'_checkpoint')
    genuine=[d for d in diffs if d['disagreements']]
    C.save('STAGE2.json',{'verdict':'REPLICATED' if not genuine else 'DISCREPANCY','summaries':summaries,'disagreements':genuine,'previously_unknown':[d for d in diffs if d['previously_unknown']],'packet_verifications':verifications,'scalar_comparisons':len(allrows)*6,'known_per_packet_item_disagreements':sum(len(x['disagreements']) for x in genuine)})
    # Freeze pilot reference quartiles before any pilot draw, as specified.
    ref={'m8':summaries['step79']['m8'],'T_v2':summaries['step80']['T_v2']}
    from scipy.stats import beta
    intervals={}
    for law,k,n in [('m8',595,800),('T_v2',150,400)]:intervals[law]=[float(beta.ppf(.005,k,n-k+1)),float(beta.ppf(.995,k+1,n-k))]
    C.save('PILOT_REFERENCE.json',{'rule':'lower inverse empirical CDF quartiles and medians; frozen before independent pilot','central50':{law:{k:ref[law]['scalars'][k]['central50'] for k in ['flatness','T_bc']} for law in ref},'historical_joint_99percent_CP':intervals,'source':'m8 step79 303/400 and step80 292/400 pooled; tracker step80 150/400'})
    C.checkpoint('stage2_after')

def balanced(base,n):
    en=[];fi=[];trial=base
    while len(en)<n//2 or len(fi)<n//2:
        a=en if trial%9<3 else fi
        if len(a)<n//2:a.append(trial)
        trial+=1
    return [x for pair in zip(en,fi) for x in pair]

def fresh_jobs(base,n,laws):return [{'id':law,'trial':t,'key_trial':t} for t in balanced(base,n) for law in laws]

def score_fresh(path,label):
    groups={};rows=[];pairing={};keys=set();checks=[]
    with (GEN/(label+'_scored.jsonl')).open('w') as out:
        for i,p in enumerate(lines(path)):
            assert p['roundtrip_characters']==1027
            assert len(p['pt'])==9
            assert p['key_hash'] not in keys;keys.add(p['key_hash'])
            pairing.setdefault(p['trial'],set()).add(p['source_sha'])
            s,detail=C.score(p);s.update(id=p['id'],trial=p['trial'],language=p['language'],key_hash=p['key_hash'],source_sha=p['source_sha'])
            groups.setdefault(p['id'],[]).append(s);rows.append(s);out.write(json.dumps(s)+'\n')
    assert all(len(x)==1 for x in pairing.values())
    summary={law:C.summarize(r) for law,r in groups.items()}
    return rows,summary

def stage3():
    C.checkpoint('stage3_before');ref=json.loads((OUT/'PILOT_REFERENCE.json').read_text());laws=['m8','T_v2']
    path=run_node('fresh',fresh_jobs(41000000,32,laws),'pilot');rows,summary=score_fresh(path,'pilot');passes={}
    for law in laws:
        checks={k:ref['central50'][law][k][0]<=summary[law]['scalars'][k]['median']<=ref['central50'][law][k][1] for k in ['flatness','T_bc']}
        checks['zero_doubles']=summary[law]['doubles']==0;checks['all_roundtrips']=True
        passes[law]={'pass':all(checks.values()),'checks':checks,'medians':{k:summary[law]['scalars'][k]['median'] for k in ['flatness','T_bc']},'historical_central50':ref['central50'][law]}
    C.save('PILOT.json',{'verdict':'REPLICATED' if all(q['pass'] for q in passes.values()) else 'DISCREPANCY','laws':passes,'summary':summary,'packets':64,'roundtrip_characters':64*1027})
    C.checkpoint('stage3_pilot_checkpoint')
    if not all(q['pass'] for q in passes.values()):
        C.save('STAGE3.json',{'verdict':'DISCREPANCY','pilot':passes,'fresh_main':'NOT RUN: pilot gate failed; no repairs, replacement seeds or tuning'})
        C.checkpoint('stage3_after_pilot_stop');return
    path=run_node('fresh',fresh_jobs(41100000,128,['m8','T_v2','full']),'fresh');rows,summary=score_fresh(path,'fresh')
    rates={}
    for law in laws:
        k=summary[law]['joint'][0];band=ref['historical_joint_99percent_CP'][law]
        rates[law]={'hits':k,'n':128,'rate':k/128,'historical99percent_interval':band,'inside_historical_interval':band[0]<=k/128<=band[1]}
    passes={law:summary[law]['pass'] and rates[law]['inside_historical_interval'] for law in laws}
    full_expected=any(k in summary['full']['failed'] for k in ['b','T_b'])
    C.save('STAGE3.json',{'verdict':'REPLICATED' if all(passes.values()) and full_expected else 'DISCREPANCY','pilot':'PASS both laws','summaries':summary,'joint_rate_check':rates,'law_replication':passes,'full_expected_b_or_T_b_failure':full_expected,'roundtrip_packets':384,'roundtrip_characters':384*1027,'balanced':'64 EN/64 FI per law, source-paired'})
    C.checkpoint('stage3_after')

if __name__=='__main__':globals()[sys.argv[1]]()
