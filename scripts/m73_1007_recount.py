"""Separate-code saved-artifact recount; never launch another Eye decode."""
from m73_1007_common import *
import m73_1007_reference as V
from m73_1007_nullcert import certificate,independent_blocks
DOMAIN=11118887334
def physical(j,key,text):
    if j!=12:return V.encode(j,key,text)
    c=27+key//(82*83**2);m=1+key//83**2%82;q=key//83%83;b=key%83;out=[]
    for row in text:
        padded=[26]*4+row;body=[]
        for t in range(len(row)):
            value=q+m*(c*(t+1)+sum(padded[t+1:t+5])-104)
            body.append(((value%83)**3+b)%83)
        out.append(body)
    return out
def decode(j,key,ct):
    if j!=12:return V.decode(j,key,ct)
    c=27+key//(82*83**2);m=1+key//83**2%82;q=key//83%83;b=key%83;out=[]
    for row in ct:
        x=q;history=[26]*4;body=[]
        for y in row:
            states=[(x+m*(c+a-history[0]))%83 for a in range(27)]
            labels=[(z**3+b)%83 for z in states]
            if y not in labels:return None
            a=labels.index(y);body.append(a);x=states[a];history=history[1:]+[a]
        out.append(body)
    return out
def lcp(a,b):return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
def kernel(xs):return [[i for i,x in enumerate(xs)if x==y]for y in xs]
def square996(key,cipher):
    m=1+key//6889;q=key//83%83;b=key%83;text=[]
    for row in cipher:
        x=q;body=[]
        for y in row:
            z=pow((y-b)%83,55,83);step=(z-x)*pow(m,-1,83)%83;admitted=[a for a in range(27)if(a+1)**2%83==step]
            assert len(admitted)==1;a=admitted[0];assert ((x+m*(a+1)**2)%83)**3%83==(y-b)%83
            body.append(a);x=z
        text.append(body)
    return text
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
        assert z['continuations']==((mhi-mlo)*(bhi-blo)-z['rejected_blocks'])*(hhi-hlo)*(83 if z['proposal']==12 else 27)
    assert z['legal_keys']>=len(z['top'])
    assert z['top']==sorted(z['top'],key=lambda h:(-h['score'],h['key']))
    assert all(hlo<=h['key']//(82*83**2)<hhi and mlo<=1+h['key']//83**2%82<mhi and blo<=h['key']%83<bhi for h in z['top'])
    return nom
def main():
    screen=[];source_chars=0;witnesses=0;faults=0;controls=read(R/'CONTROLS1007.json')
    screenrows=read(R/'SCREEN1007.json')['rows']+[dict(index=12,plants=read(R/'R4_SCREEN1007.json')['plants'])]
    for r in screenrows:
        j=r['index']
        for p in r['plants']:
            name=f'screen_{j:02d}_{p["index"]}';a=read(G/'answers'/f'{name}.json');ct=read(G/'inputs'/f'{name}.json')['ciphertext'];source_chars+=V.source_replay(a['source'])
            replay=physical(j,a['key'],a['source']['plaintext'])if j in (0,1,2,3,4,5,10,12)else rejected_encode(j,a['key'],a['source']['plaintext'])
            assert replay==ct
            f=facts(ct,a['source'])
            assert all(f[k]==p['facts'][k]for k in f)
            expected=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13;mask=[x==y for x,y in zip(ct[0][:49],ct[1][:49])]
            assert (mask==expected)==p['facts']['e1_w1_full49']
            assert sum(x==y for x,y in zip(expected,mask))==p['facts']['e1_w1_matches']
            screen.append(dict(name=name,**f))
    for c in controls['contiguous_key_sets']:
        j=c['proposal'];inp=read(G/'inputs'/f'control_v2_{j:02d}_{c["index"]}.json');ct=inp['ciphertext'];pt=inp['plaintext'];key=inp['key']
        assert physical(j,key,pt)==ct and digest(ct)==c['cipher_sha256']
        lo,hi=c['range'];found=[]
        for k in range(lo,hi):
            recovered=decode(j,k,ct)
            if recovered is not None:
                assert physical(j,k,recovered)==ct;found.append(k);witnesses+=1
        assert found==c['keys']
        if c['index']==3:
            mutant=[b[:]for b in ct]
            for value in range(83):
                mutant[-1][-1]=value
                if decode(j,key,mutant)is None:break
            assert decode(j,key,mutant)is None
            badtext=[b[:]for b in pt];badtext[-1][-1]=(badtext[-1][-1]+1)%27;assert physical(j,key,badtext)!=ct
            alt=key+83 if key//83%83<82 else key-83;assert physical(j,alt,pt)[1]!=ct[1];faults+=3
    assert faults==21
    # The first failed optimized-set rehearsal already performed these four
    # contiguous searches. They are retained duplicates, not new coverage.
    for i in range(4):
        a=read(G/'inputs'/f'control_00_{i}.json');b=read(G/'inputs'/f'control_v2_00_{i}.json')
        assert a==b
        assert read(G/'outputs'/f'control_00_{i}.json')==read(G/'outputs'/f'control_v2_00_{i}.json')
        for k in read(G/'outputs'/f'control_00_{i}.json')['keys']:
            recovered=decode(0,k,a['ciphertext']);assert physical(0,k,recovered)==a['ciphertext'];witnesses+=1
    r4controls=read(R/'R4_CONTROLS1007.json')
    for c in r4controls['finite_sets']:
        a=read(G/'inputs'/f'{c["name"]}.json');assert physical(12,a['key'],a['plaintext'])==a['ciphertext']
        lo,hi=c['range'];found=[]
        for k in range(lo,hi):
            recovered=decode(12,k,a['ciphertext'])
            if recovered is not None:assert physical(12,k,recovered)==a['ciphertext'];found.append(k);witnesses+=1
        assert found==c['keys']
    a=read(G/'inputs/r4control_3.json');pt=a['plaintext'];ct=a['ciphertext'];key=a['key'];mutant=[r[:]for r in ct]
    for value in range(83):
        mutant[-1][-1]=value
        if decode(12,key,mutant)is None:break
    assert decode(12,key,mutant)is None
    bad=[r[:]for r in pt];bad[-1][-1]=(bad[-1][-1]+1)%27;assert physical(12,key,bad)!=ct
    alt=key+83 if key//83%83<82 else key-83;assert physical(12,alt,pt)[1]!=ct[1];faults+=3
    recorded=[json.loads(s)for s in (R/'CALLS1007.jsonl').read_text().splitlines()];calls=[]
    for c in recorded:
        op=G/'outputs'/f'{c["name"]}.json';assert sha(op)==c['output_sha256'];z=read(op);nom=check_call(z)
        if c['name']=='set_00':
            # This prepilot control is retained as a failed old-implementation
            # call; no corrected-engine/exact-set success is assigned to it.
            assert read(R/'REPAIRS1007.json')['rows'][0]['failed_call']=='set_00'
            calls.append(dict(name=c['name'],kind='failed_control',nominal_keys=nom,accounted=z['nominal_accounted'],legal=z['legal_keys'],complete=z['complete']));continue
        ip=G/'inputs'/f'{c["name"]}.json'
        if c['name']=='set_r4':
            ct=read(G/'inputs/r4control_3.json')['ciphertext'];kind='cartesian_control'
        elif c['name'].startswith('set_v2_'):
            j=z['proposal'];inp=read(G/'inputs'/f'control_v2_{j:02d}_3.json');ct=inp['ciphertext']
            kind='cartesian_control'
        else:
            inp=read(ip);ct=inp['ciphertext'];kind='eye_null'if c['name'].startswith('eye_')and'null'in c['name']else'eye'if c['name'].startswith('eye_')else'pilot_null'if c['name'].startswith('pilot_')and'null'in c['name']else'pilot_plant'if c['name'].startswith('pilot_')else'gate_null'if'null'in c['name']else'gate_plant'
        assert digest(ct)==z['input_sha256']
        if kind=='cartesian_control':
            hlo,hhi,mlo,mhi,blo,bhi=z['domain'];expected=[]
            for hh,mm,bb,q in itertools.product(range(hlo,hhi),range(mlo,mhi),range(blo,bhi),range(83)):
                k=(((hh*82+mm-1)*83+q)*83+bb)
                if decode(z['proposal'],k,ct)is not None:expected.append(k)
            assert sorted(h['key']for h in z['top'])==sorted(expected)and z['legal_keys']==len(expected)
        for h in z['top']:
            assert physical(z['proposal'],h['key'],h['plaintext'])==ct and V.score(h['plaintext'])==h['score'];witnesses+=1
        calls.append(dict(name=c['name'],kind=kind,nominal_keys=nom,accounted=z['nominal_accounted'],legal=z['legal_keys'],complete=z['complete'],seconds=z['seconds']))
    grades=[];nulls=[]
    for kind in ['pilot','r4_pilot','gate']:
        gen=read(R/f'{kind.upper()}_GENERATED1007.json');seal=read(R/f'{kind.upper()}_OUTPUT_SEAL1007.json');result=read(R/f'{kind.upper()}1007.json')
        assert len(seal['rows'])==len(gen['plan'])and all(sha(ROOT/s['path'])==s['sha256']for s in seal['rows'])
        byname={g['name']:g for r in result['rows']for g in r['grades']}
        for p in gen['plan']:
            assert sha(G/'inputs'/f'{p["name"]}.json')==p['input_sha256']
            if p['kind']=='null':continue
            a=read(G/'answers'/f'{p["name"]}.json');assert sha(G/'answers'/f'{p["name"]}.json')==p['answer_sha256'];source_chars+=V.source_replay(a['source'])
            z=read(G/'outputs'/f'{p["name"]}.json');g=byname[p['name']];ct=read(G/'inputs'/f'{p["name"]}.json')['ciphertext'];assert physical(p['proposal'],a['key'],a['source']['plaintext'])==ct
            correct=sum(x==y for x,y in zip(flatten(a['source']['plaintext']),flatten(z['top'][0]['plaintext'])))if z['top'] else 0
            assert correct==g['correct'] and g['qualifies']==bool(z['complete']and z['top']and correct>=1007)
            grades.append(dict(name=p['name'],correct=correct,legal_keys=z['legal_keys']))
        for c in read(R/f'{kind.upper()}_NULL_CERTIFICATES1007.json')['rows']:
            parent=read(G/'inputs'/f'{c["parent"]}.json')['ciphertext'];nul=read(G/'inputs'/f'{c["name"]}.json')['ciphertext'];src=read(G/'answers'/f'{c["parent"]}.json')['source']
            nulls.append(dict(name=c['name'],**check_null(parent,nul,c['independent'],src['pairs'])))
        for r in result['rows']:
            passcount=sum(g['qualifies']for g in r['grades']);clean=all(n['complete']and n['legal_keys']==0 for n in r['nulls'])
            assert r['passed']==(passcount>=(3 if kind=='gate' else 2)and clean)
    assert sha(G/'EYE_INPUT.json')==PACKET_SHA
    # Owned saved packets are read for certificates only. No key is tested,
    # no new Eye score/statistic is selected, and no Eye decoder is launched.
    parent=read(G/'EYE_INPUT.json')['ciphertext'];eye=read(R/'EYE_RESULTS1007.json')
    authorized={r['proposal']for r in read(R/'GATE1007.json')['rows']if r['passed']}
    actual=[r['proposal']for r in eye['rows']if r['eye_calls']==1]
    assert len(actual)==len(set(actual))and set(actual)<=authorized
    for row in eye['rows']:
        if row['eye_calls']!=1:continue
        j=row['proposal'];certs=read(R/f'EYE_NULL_CERTIFICATES_{j:02d}_1007.json')['rows'];assert len(certs)==4
        marker=read(R/f'EYE_STARTED_{j:02d}_1007.json')
        assert marker['proposal']==j and marker['gate_pass']and marker['nulls_zero']and marker['cap']==1200 and marker['packet_sha256']==PACKET_SHA
        assert marker['whole_domain']==read(R/'EYE_FREEZE1007.json')['model_domains'][str(j)]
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
    assert last['stage3_solve_pilot_checkpoint']<last['R4_grade_before']and last['R4_solve_checkpoint']<last['R4_grade_before']
    assert last['stage3_grade_gate_checkpoint']<last['stage4_earned_eye_runs_before']
    starts={c['name']:c['awake_seconds']for c in clockrows if c['stage']=='census_before'}
    finishes={c['name']:c['awake_seconds']for c in clockrows if c['stage']=='census_checkpoint'}
    for j in actual:
        assert all(finishes[f'eye_{j:02d}_null_{i}']<starts[f'eye_{j:02d}']for i in range(4))
    generation=next(c for c in clockrows if c['stage']=='stage3_generate_gate_before')
    assert datetime.datetime.fromisoformat(read(R/'GATE_PUSHED1007.json')['utc'])<datetime.datetime.fromisoformat(generation['utc'])
    # The two required exposed historical search replays are also counted and
    # every returned control witness is physically re-encrypted.
    physical_pin=next(p for p in read(R/'PINS1007.json')['rows']if p['path']=='scripts/fpm991_physical.py')
    assert sha(ROOT/physical_pin['path'])==physical_pin['sha256']
    from fpm991_physical import replay as replay991
    h=json.loads((G/'outputs/replay991.jsonl').read_text().splitlines()[0])
    historical=ROOT/'results/free_prior_menu_991_20261104/generated/inputs/GATEV2_M61_A4_p0_m0246.in'
    args=list(map(int,historical.read_text().split()));at=9
    for _ in range(4):n=args[at];at+=1+n
    at+=83;ct=[]
    for _ in range(9):
        n,k=args[at:at+2];at+=2;ct.append(args[at:at+n]);at+=n+k
    assert at==len(args)and replay991('M61_A4',h['w'],h['q'],h['text'],ct)==1027;witnesses+=1
    ct=read(ROOT/'results/marathon71_996_20261104/generated/inputs/pilot_00_0.json')['ciphertext'];oldhits=read(R/'REPLAY1007.json')['pilot996']['keys']
    for key in oldhits:
        square996(key,ct);witnesses+=1
    supplement=read(R/'REPLAY996_COHORT_ADDENDUM1007.json');assert supplement['label']=='PASS'and supplement['additional_calls']==3
    for r in supplement['rows']:
        assert sha(ROOT/r['path'])==r['sha256'];z=read(ROOT/r['path']);assert z['complete']and sum(z['depth_histogram'].values())==82*83**2
        old=ROOT/'results/marathon71_996_20261104/generated';ct=read(old/'inputs'/f'{r["name"]}.json')['ciphertext'];hist=read(old/'outputs'/f'{r["name"]}.json')
        assert z['keys']==hist['hits']and sha(old/'outputs'/f'{r["name"]}.json')==z['historical_output_sha256']
        for h in z['witnesses']:
            text=square996(h['key'],ct);assert digest(text)==h['plaintext_sha256'];witnesses+=1
    summary={kind:dict(calls=sum(c['kind']==kind for c in calls),nominal_keys=sum(c['nominal_keys']for c in calls if c['kind']==kind),accounted=sum(c['accounted']for c in calls if c['kind']==kind),legal=sum(c['legal']for c in calls if c['kind']==kind))for kind in sorted({c['kind']for c in calls})}
    ncontig=len(controls['contiguous_key_sets'])+len(r4controls['finite_sets'])+4
    write(R/'RECOUNT1007.json',dict(label='PASS',census_calls=len(calls),contiguous_brute_calls=ncontig,fixed_key_mutant_brute_calls=8,historical_replay_search_calls=5,all_search_calls=len(calls)+ncontig+8+5,explicit_producer_codec_verifications=87+sum(c['returned_witnesses']for c in recorded),by_kind=summary,calls=calls,screen_replays=screen,source_characters_replayed=source_chars,physical_witnesses_reencrypted=witnesses,injected_faults_rebuilt=faults,null_certificates=len(nulls),synthetic_grades=grades,gate_count=len(read(R/'GATE1007.json')['rows']),eye_calls=eye['actual_calls'],eye_keys=eye['actual_keys'],caps=sum(not c['complete']for c in calls),scope='All production census/finite-control/historical-replay search calls; separate audit oracle computations add no coverage. Separate literal encoders, source-window replay, saved full-domain block accounting, exact finite-domain oracle sets, seal order and null certificates. No additional Eye key search, decode, source scan or scoring. Same author, no independent human audit. Failed prepilot set retained and not credited.'))
    print('RECOUNT PASS',len(calls),'census calls',witnesses,'reencrypted witnesses',flush=True)
if __name__=='__main__':stage('stage5_separate_code_recount',main)
