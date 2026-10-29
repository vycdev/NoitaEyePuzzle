import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
from common import *
from onset import recount, CLUSTERS

NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']

def authenticated(root, filename):
    manifest=obj(root/'GENERATED_MANIFEST.json')
    row=next(x for x in manifest['files'] if x['path'].endswith('/'+filename))
    path=root/'generated'/filename
    try:b=read(path)
    except FileNotFoundError:return None, dict(status='SKIP missing',path=str(path))
    actual=hashlib.sha256(b).hexdigest()
    if actual!=row['sha256'] or len(b)!=row['bytes']:
        return None,dict(status='SKIP hash/size failure',path=str(path),actual_sha256=actual,expected=row)
    return [json.loads(line) for line in b.splitlines()],dict(status='PASS',path=str(path),sha256=actual,bytes=len(b))

def source_cohorts():
    result={};auth=[]
    for step,folder,filename,laws in [
       (92,'finite_m_card_s2_20261029','main_packets.jsonl',[8,16]),
       (94,'finite_m_refine_20261029','main_packets.jsonl',[12,16,20]),
       (98,'finite_m_redteam_20261029',None,[8,12,16,20])]:
        root=LANE2/'results'/folder
        if filename:
            rows,a=authenticated(root,filename);auth.append(a)
            if rows is not None:
                for m in laws:result[f'{step}_A_m{m}']=[r for r in rows if r['law']==f'm{m}' and r.get('arm','A')=='A']
        else:
            for m in laws:
                rows,a=authenticated(root,f'main_m{m}.jsonl');auth.append(a)
                if rows is not None:result[f'{step}_A_m{m}']=rows
    rows,a=authenticated(ROOT/'results/c6_cause_20261029','main_m8_packets.jsonl');auth.append(a)
    if rows is not None:
        for arm in ['A0','A2']:result['96_'+arm]=[r for r in rows if r['arm']==arm]
    return result,auth

def fresh():
    clock('Stage0a before fresh independent recount')
    assert hashlib.sha256((OUT/'PROTOCOL.json').read_bytes()).hexdigest()==(OUT/'PROTOCOL.sha256').read_text().strip()
    raw=obj(GEN/'sole_eye_input.json')['messages']
    eye=[raw[n]['values'][1:] for n in NAMES]
    assert list(map(len,eye))==[98,102,117,101,136,123,118,119,113]
    e=recount(eye);ecuts=[recount(eye,c) for c in CLUSTERS]
    save('EYE_ONSET.json',dict(profile=e,cluster_cuts=ecuts,sole_raw_read='data/derived/messages.json',framing='values[1:]'))
    cohorts,auth=source_cohorts();profiles={};summaries={};cuts={}
    with (GEN/'fresh_profiles.jsonl').open('w') as f:
        for name,rows in cohorts.items():
            profiles[name]=[];cuts[name]=[[] for _ in CLUSTERS]
            for r in rows:
                z=dict(cohort=name,trial=r['trial'],profile=recount(r['S']),cuts=[recount(r['S'],c) for c in CLUSTERS])
                profiles[name].append(z)
                f.write(json.dumps(z,separators=(',',':'))+'\n')
            summaries[name]={k:dist([z['profile'][k] for z in profiles[name]],e[k]) for k in ['E8','P8','median_onset','S2']}
            subset=[z for z in profiles[name] if z['profile']['S2']<=100]
            summaries[name]['S2_matched_E8']=dist([z['profile']['E8'] for z in subset],e['E8']) if len(subset)>=20 else dict(n=len(subset),status='unavailable')
            cuts[name]=[{k:dist([z['cuts'][i][k] for z in profiles[name]],ecuts[i][k]) for k in ['E8','P8','median_onset','S2']} for i in range(4)]
    save('SAVED_ONSET.json',dict(cohorts=summaries,authentication=auth))
    save('ROBUSTNESS.json',dict(clusters=CLUSTERS,eye=ecuts,cohorts=cuts))
    # Seal ALL fresh counts and ranks before accessing any reference implementation/output.
    seal={n:pin(OUT/n) for n in ['generated/fresh_profiles.jsonl','EYE_ONSET.json','SAVED_ONSET.json','ROBUSTNESS.json','onset.py','stage0.py']}
    save('FRESH_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=seal,reference_outputs_not_yet_read=True))
    clock('Stage0a independent outputs sealed checkpoint')
    print(json.dumps(dict(Eye={k:e[k] for k in ['S2','bins','E8','P8','median_onset','pairs_with_returns']},cohorts={k:len(v) for k,v in profiles.items()})))

if __name__=='__main__':fresh()
