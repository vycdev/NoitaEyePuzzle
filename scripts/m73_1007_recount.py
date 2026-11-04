"""Separate-code saved-artifact recount; never launch another Eye decode."""
from m73_1007_common import *
import m73_1007_reference as V
from m73_1007_nullcert import certificate,independent_blocks
DOMAIN=11118887334
def lcp(a,b):return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
def kernel(xs):return [[i for i,x in enumerate(xs)if x==y]for y in xs]
def facts(ct,src):
    hist=[sum(row.count(x)for row in ct)for x in range(83)]
    numerator=sum((83*z-1027)**2 for z in hist)//83
    cp=[kernel(ct[i][s:s+n])==kernel(ct[j][t:t+n])for i,s,j,t,n in src['pairs']]
    forks=sum(lcp(ct[i],ct[j])==n for i,j,n in TREE);dou=sum(row[t]==row[t-1]for row in ct for t in range(1,len(row)))
    return dict(copies=sum(cp),forks=forks,doubles=dou,labels=sum(z>0 for z in hist),flatness_numerator=numerator,histogram=hist)
def rejected_encode(j,key,text):
    u,v,w,m,reset,bias=V.params(key);out=[]
    sizes={a:4 if a in (0,1) else 3 for a in range(27)}
    start={a:sum(sizes[c]for c in range(a))for a in range(27)}
    for row in text:
        position=reset;velocity=0;hist=[26]*3;counts={a:0 for a in range(27)};phase=reset%3;spaces=0;body=[]
        for a in row:
            p,pp,ppp=hist;rank=(a+sum(x*y for x,y in zip((u,v,w),hist)))%27
            if j==6:
                position=(position+m*(1+(rank+position)%82))%83;raw=position
            elif j==7:
                slot=(reset+u*a+v+w+counts[a])%sizes[a];counts[a]+=1
                raw=m*(start[a]+slot)%83
            elif j==8:
                position=(position+m*(1+(velocity+rank)%82))%83;velocity=(velocity+rank)%83;raw=position
            elif j==9:
                rank=(a+27*p+u*pp+v*ppp+w)%82
                choices=[x for x in range(83)if x!=position];position=choices[rank];raw=m*position%83
            elif j==11:
                letter=(a+u)%27;raw=3*letter+phase
                if letter==26:
                    if phase<2 and (spaces+w)%2:raw=81+phase
                    spaces+=1
                phase=(phase+1)%3;raw=m*raw%83
            else:raise ValueError(j)
            body.append((raw*raw*raw+bias)%83);hist=[a]+hist[:2]
        out.append(body)
    return out
def check_null(parent,null,cert,extra=()):
    # The independent detector is the959code, distinct from the native builder.
    z=certificate(parent,null,cert['permutation'],extra_pairs=extra)
    assert z==cert and z['label']=='NULL_CERTIFIED'
    return dict(changed=z['changed_positions'],free_changed=z['changed_free'],blocks=z['protected_spans'])
def check_call(z):
    hlo,hhi,mlo,mhi,blo,bhi=z['domain'];nom=(hhi-hlo)*(mhi-mlo)*(bhi-blo)*83
    assert nom==z['nominal_keys']
    assert 0<=z['nominal_accounted']<=nom
    assert z['nominal_accounted']==z['blocks_completed']*(hhi-hlo)*83
    assert z['rejected_blocks']<=z['blocks_completed']<=(mhi-mlo)*(bhi-blo)
    if z['complete']:
        assert not z['capped'] and z['nominal_accounted']==nom
        assert z['continuations']==((mhi-mlo)*(bhi-blo)-z['rejected_blocks'])*(hhi-hlo)*27
    assert z['legal_keys']>=len(z['top'])
    assert z['top']==sorted(z['top'],key=lambda h:(-h['score'],h['key']))
    assert all(hlo<=h['key']//(82*83**2)<hhi and mlo<=1+h['key']//83**2%82<mhi and blo<=h['key']%83<bhi for h in z['top'])
    return nom
def main():
    screen=[];source_chars=0;witnesses=0;faults=0;controls=read(R/'CONTROLS1007.json')
    for r in read(R/'SCREEN1007.json')['rows']:
        j=r['index']
        for p in r['plants']:
            name=f'screen_{j:02d}_{p["index"]}';a=read(G/'answers'/f'{name}.json');ct=read(G/'inputs'/f'{name}.json')['ciphertext'];source_chars+=V.source_replay(a['source'])
            replay=V.encode(j,a['key'],a['source']['plaintext'])if j in (0,1,2,3,4,5,10)else rejected_encode(j,a['key'],a['source']['plaintext'])
            assert replay==ct
            f=facts(ct,a['source'])
            assert all(f[k]==p['facts'][k]for k in f)
            expected=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13;mask=[x==y for x,y in zip(ct[0][:49],ct[1][:49])]
            assert (mask==expected)==p['facts']['e1_w1_full49']
            assert sum(x==y for x,y in zip(expected,mask))==p['facts']['e1_w1_matches']
            screen.append(dict(name=name,**f))
    for c in controls['contiguous_key_sets']:
        j=c['proposal'];inp=read(G/'inputs'/f'control_v2_{j:02d}_{c["index"]}.json');ct=inp['ciphertext'];pt=inp['plaintext'];key=inp['key']
        assert V.encode(j,key,pt)==ct and digest(ct)==c['cipher_sha256']
        lo,hi=c['range'];found=[k for k in range(lo,hi)if V.decode(j,k,ct)is not None];assert found==c['keys'];witnesses+=1
        if c['index']==3:
            mutant=[b[:]for b in ct]
            for value in range(83):
                mutant[-1][-1]=value
                if V.decode(j,key,mutant)is None:break
            assert V.decode(j,key,mutant)is None
            badtext=[b[:]for b in pt];badtext[-1][-1]=(badtext[-1][-1]+1)%27;assert V.encode(j,key,badtext)!=ct
            alt=key+83 if key//83%83<82 else key-83;assert V.encode(j,alt,pt)[1]!=ct[1];faults+=3
    assert faults==21
    recorded=[json.loads(s)for s in (R/'CALLS1007.jsonl').read_text().splitlines()];calls=[]
    for c in recorded:
        op=G/'outputs'/f'{c["name"]}.json';assert sha(op)==c['output_sha256'];z=read(op);nom=check_call(z)
        if c['name']=='set_00':
            # This prepilot control is retained as a failed old-implementation
            # call; no corrected-engine/exact-set success is assigned to it.
            assert read(R/'REPAIRS1007.json')['rows'][0]['failed_call']=='set_00'
            calls.append(dict(name=c['name'],kind='failed_control',nominal_keys=nom,accounted=z['nominal_accounted'],legal=z['legal_keys'],complete=z['complete']));continue
        ip=G/'inputs'/f'{c["name"]}.json'
        if c['name'].startswith('set_v2_'):
            j=z['proposal'];inp=read(G/'inputs'/f'control_v2_{j:02d}_3.json');ct=inp['ciphertext']
            kind='cartesian_control'
        else:
            inp=read(ip);ct=inp['ciphertext'];kind='eye_null'if c['name'].startswith('eye_')and'null'in c['name']else'eye'if c['name'].startswith('eye_')else'pilot_null'if c['name'].startswith('pilot_')and'null'in c['name']else'pilot_plant'if c['name'].startswith('pilot_')else'gate_null'if'null'in c['name']else'gate_plant'
        assert digest(ct)==z['input_sha256']
        for h in z['top']:
            assert V.encode(z['proposal'],h['key'],h['plaintext'])==ct and V.score(h['plaintext'])==h['score'];witnesses+=1
        calls.append(dict(name=c['name'],kind=kind,nominal_keys=nom,accounted=z['nominal_accounted'],legal=z['legal_keys'],complete=z['complete'],seconds=z['seconds']))
    grades=[];nulls=[]
    for kind in ['pilot','gate']:
        gen=read(R/f'{kind.upper()}_GENERATED1007.json');seal=read(R/f'{kind.upper()}_OUTPUT_SEAL1007.json');result=read(R/f'{kind.upper()}1007.json')
        assert len(seal['rows'])==len(gen['plan'])and all(sha(ROOT/s['path'])==s['sha256']for s in seal['rows'])
        byname={g['name']:g for r in result['rows']for g in r['grades']}
        for p in gen['plan']:
            assert sha(G/'inputs'/f'{p["name"]}.json')==p['input_sha256']
            if p['kind']=='null':continue
            a=read(G/'answers'/f'{p["name"]}.json');assert sha(G/'answers'/f'{p["name"]}.json')==p['answer_sha256'];source_chars+=V.source_replay(a['source'])
            z=read(G/'outputs'/f'{p["name"]}.json');g=byname[p['name']];ct=read(G/'inputs'/f'{p["name"]}.json')['ciphertext'];assert V.encode(p['proposal'],a['key'],a['source']['plaintext'])==ct
            correct=sum(x==y for x,y in zip(flatten(a['source']['plaintext']),flatten(z['top'][0]['plaintext'])))if z['top'] else 0
            assert correct==g['correct'] and g['qualifies']==bool(z['complete']and z['top']and correct>=1007)
            grades.append(dict(name=p['name'],correct=correct,legal_keys=z['legal_keys']))
        for c in read(R/f'{kind.upper()}_NULL_CERTIFICATES1007.json')['rows']:
            parent=read(G/'inputs'/f'{c["parent"]}.json')['ciphertext'];nul=read(G/'inputs'/f'{c["name"]}.json')['ciphertext'];src=read(G/'answers'/f'{c["parent"]}.json')['source']
            nulls.append(dict(name=c['name'],**check_null(parent,nul,c['independent'],src['pairs'])))
        for r in result['rows']:
            passcount=sum(g['qualifies']for g in r['grades']);clean=all(n['complete']and n['legal_keys']==0 for n in r['nulls'])
            assert r['passed']==(passcount>=(2 if kind=='pilot' else 3)and clean)
    assert sha(G/'EYE_INPUT.json')==PACKET_SHA
    # Owned saved packets are read for certificates only. No key is tested,
    # no new Eye score/statistic is selected, and no Eye decoder is launched.
    parent=read(G/'EYE_INPUT.json')['ciphertext'];eye=read(R/'EYE_RESULTS1007.json')
    for row in eye['rows']:
        if row['eye_calls']!=1:continue
        j=row['proposal'];certs=read(R/f'EYE_NULL_CERTIFICATES_{j:02d}_1007.json')['rows'];assert len(certs)==4
        for c in certs:
            assert c['seed']==1007900000+4*j+c['index']
            nul=read(G/'inputs'/f'eye_{j:02d}_null_{c["index"]}.json')['ciphertext'];nulls.append(dict(name=f'eye_{j:02d}_null_{c["index"]}',**check_null(parent,nul,c['independent'])))
        for suffix in [f'EYE_NULL_OUTPUT_SEAL_{j:02d}_1007.json',f'EYE_OUTPUT_SEAL_{j:02d}_1007.json']:
            seal=read(R/suffix);ss=seal['rows']if'rows'in seal else[seal];assert all(sha(G/'outputs'/f'{x["name"]}.json')==x['sha256']for x in ss)
    f=read(R/'GATE_FREEZE1007.json')
    assert all(sha(ROOT/p)==h for p,h in f['files'].items())
    assert all(sha(ROOT/z['path'])==z['sha256']for z in f['binaries']['rows'])
    plan=read(R/'GATE_SOURCE_PLAN1007.json');ids=set(plan['excluded_ids']);hashes=set(plan['excluded_hashes'])
    for b in read(R/'GATE_SOURCES1007.json')['rows']:
        if'rejected'in b:continue
        assert b['book']not in ids and not hashes.intersection(b[k]for k in ['raw_sha256','normalized_sha256','collapsed_sha256'])
        assert sha(G/'books'/f'A27_{b["book"]}.txt')==b['normalized_sha256']
    clockrows=[json.loads(s)for s in(R/'CLOCK1007.jsonl').read_text().splitlines()];last={c['stage']:c['awake_seconds']for c in clockrows}
    for kind in ['pilot','gate']:assert last[f'stage3_solve_{kind}_checkpoint']<last[f'stage3_grade_{kind}_before']
    assert last['stage3_grade_gate_checkpoint']<last['stage4_earned_eye_runs_before']
    summary={kind:dict(calls=sum(c['kind']==kind for c in calls),nominal_keys=sum(c['nominal_keys']for c in calls if c['kind']==kind),accounted=sum(c['accounted']for c in calls if c['kind']==kind),legal=sum(c['legal']for c in calls if c['kind']==kind))for kind in sorted({c['kind']for c in calls})}
    write(R/'RECOUNT1007.json',dict(label='PASS',census_calls=len(calls),contiguous_brute_calls=len(controls['contiguous_key_sets']),fixed_key_mutant_brute_calls=7,historical_replay_search_calls=2,all_search_calls=len(calls)+len(controls['contiguous_key_sets'])+7+2,by_kind=summary,calls=calls,screen_replays=screen,source_characters_replayed=source_chars,physical_witnesses_reencrypted=witnesses,injected_faults_rebuilt=faults,null_certificates=len(nulls),synthetic_grades=grades,gate_count=len(read(R/'GATE1007.json')['rows']),eye_calls=eye['actual_calls'],eye_keys=eye['actual_keys'],caps=sum(not c['complete']for c in calls),scope='Separate literal encoders, source-window replay, saved full-domain block accounting, exact finite-domain oracle sets, seal order and null certificates. No additional Eye key search, decode, source scan or scoring. Same author, no independent human audit. Failed prepilot set retained and not credited.'))
    print('RECOUNT PASS',len(calls),'census calls',witnesses,'reencrypted witnesses',flush=True)
if __name__=='__main__':stage('stage5_separate_code_recount',main)
